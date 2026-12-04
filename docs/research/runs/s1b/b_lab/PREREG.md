# Candidate (b) on the lab R0: S1b.0's yardstick, pre-registered

3 Dec 2026, S1b - 1 for Manager Fred. ROADMAP 4.2's selection rule: "For (b), the searcher on
the lab R0 against the lab R0 at a lab budget", on the seven training tables and LBR6-wide-T. A
screen, never a promotion (2.3). $0, in the S4/S5 worker's container, where the files are.

**Closed, 4 Dec 2026 (Kevin's decision on P).** P is off S1b's default (`../AMENDMENT_P_OFF.md`),
so the lab R0 is now the unpurified 64M file with N. This file's runs on the purified file stop,
and (b) is pre-registered again on the new file in `PREREG_N.md`. What ran is recorded below and
stays as it is:
- the speed run and E against R, on f3421cc's binary;
- E against S's first shard (es-00, deals 0 to 599, 92c2147's binary), finished and never read;
- nothing of A or T.
No condition here was read. The two finished runs' figures were reported, as below, and they
describe the purified file only:
- **Speed** (300 deals on 1,301,513, alone on the machine): 835 decisions. Median 182.8 ms, mean
  1,403.9 ms, p95 7,585 ms, p99 16,984 ms, worst 23,774 ms. No fallback, and no deadline
  violation against the 60 s guard. Multiway decisions (88) had a median of 852 ms. Peak memory
  was 3.58 GB.
- **E against R** (12,000 deals on 1,301,511): all-in equity +321.1 ± 6.4 bb/100, actual
  +327.2 ± 7.2, A6 +324.6 ± 5.3. 72,000 hands, with no illegal action. The files, in the worker's
  container: `e_r.csv` (sha256 beginning 0795186b9a45f449) and `e_r.json` (8e84190f4c9fd271).

**Status before closing.** Everything was fixed: the files, the binaries, the searcher's budgets
and N_E (the S4/S5 worker's go, 3 Dec 2026, 23:33 UTC), then N_T and N_A from the timing pilot by
the rule under "Sizes" (4 Dec 2026), before any judged hand. Amendment 1 (4 Dec 2026, under
"Sizes") split the long runs into shards that play the same hands. Te and the selection rule
itself (the family, the transfer factor, the cost model) are Kevin's (section 13, item 23; 2.2).
Until he fixes them, (b)'s figures are reported and rank nothing.

## Files (fixed)

| | |
| --- | --- |
| Spec | `../p_lab/spec.json`, sha256 `3c1c7ddbae81f549a9707dc1be5caba3fecf91fcda8b36f5d5298b3ce7dfb5b7`: `six-lean`, 100bb, k10, no pruning, dense layout with the full average, 4 threads, training seed 1 |
| Training | stages at 16M, 32M and 64M; 3,623 s, 22,224 iterations a second with nothing else running. With 4 threads it isn't bit-reproducible, so this copy is the lab R0 by its sha256 |
| 64M file | `f9d4ea259856353bc10b254fc781417da528253e4f5650e8f47ed2ff5f3dc97b` |
| **Lab R0**: the 64M file purified (`blueprint post-process --how purify`; 8.0M of the 11.9M visited information sets changed, mean move 0.23), played with `read=never-all-in` | `bafa2857598cf346826d237c7aefa4a036674a2c1cd26dfdd0a1ce99db4b8afc` |
| Leaf tables, `lab_r0.bps.leaf` (`search leaf --lanes 16 --deals 20000` from the purified file; 180 s, 295 MB) | `d6f783b08f1d4c451791b92caacb67a49027b968e7fb7c569a2c9813f260c27b` |
| `blueprint` binary | from d2afa1b (S5's head, merged as #170): `8390a4243999842b47f4d2bcc51f3b8b1946796b84222950a8f17f83f3aaaf42` |
| Bindings (`pokerscribe_engine`, for `compare.py`) | built from f3421cc (`pip install ./engine/crates/py`, Python 3.13) in the worker's container, the pilot's: `pokerscribe_engine.abi3.so` `0a1deb89e5ad4cfcf4ea72de1272caec213ce6f06a057ee051f14d706124c9cd` |
| `search` binary | from f3421cc (PR #177: main d99725d plus a fix to the `solves` count; rustc 1.97.0): `1b6b7ba1150da989a0e6859363a088a6b54e8c973b4dbd8b73959794d2b8c654`. Its play is main's: on LBR6 at seed 902, every result and every count but `solves` matches the earlier build to the last digit. A build from d99725d plays the same, but its LBR6 `solves` misses those LBR6's range questions run. The commit is the reference, since a build elsewhere can differ in hash |

## Arms

- **R**, the lab R0: `blueprint:LAB_R0?read=never-all-in&map=1`.
- **S**, the searcher on it:
  `search6:LAB_R0?read=never-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_r0.bps.leaf&map=1`.
  Reports label it `search6:lab_r0.bps?read=never-all-in&multi=average&miters=6976/33984/4096`,
  since `iters`, `min` and `mmin` are the defaults. The work caps aren't used. Every budget is a
  count, never the clock, so a match repeats exactly (ROADMAP 4.5, question 35).
  - **Pots of two**: the gate's settings (`iters` 400/300/1000 on the flop, turn and river,
    `min` 32, the targets 1%, 2% and 0.5% of the pot), not cut.
  - **Multiway pots**, played from the multiway search's average (`multi=average`):
    - the flop's 6,976 iterations are measured (1.04 s median over 33 solving decisions);
    - the turn's 33,984 are scaled from 0.12 s at 4,096 over 6 solving decisions;
    - the river's 4,096 is the minimum, unmeasured (no multiway river in 360 deals).
    `mmin` 4,096 is the minimum, a strategy setting, unchanged.

**The budgets' calibration** (the S4/S5 worker, $0). Its plan was fixed before it ran.
- Setup: `search table-latency` on sets recorded with six lab R0 seats, one thread, guard 60 s,
  clock guard off, the machine otherwise idle. A solving decision is one over 50 ms.
- On 300 deals (seed 901, 755 decisions), with `iters` 400/80/1000 and `miters`
  6976/4096/4096, the solving medians were:
  - pots of two: flop 0.30 s, turn 3.86 s, river 0.10 s;
  - multiway: flop 1.04 s, turn 0.12 s.
  The mean over every decision was 1.16 s. 709 decisions were searched (54 multiway), with no
  fallback, 4 `unmet` and no `past_leaf`. The chosen name differs in two counts:
  - the pot-of-two turn's cap is 300, not 80, which takes the same time (below);
  - the multiway turn's count is 33,984, not 4,096, which comes to about 1 s for 6 of the 755
    decisions.
- The plan aimed at about 1 s a solve, and two pot-of-two streets miss that band:
  - **The flop** is under it, and the plan never raises a count above the gate's.
  - **The turn** is over it. Its solves stop on the 2% target at about 55 to 60 iterations,
    so caps of 80 and 300 take the same time. Only a cap under that point cuts the time (20
    gives 1.3 s), and it does so by stopping solves short of the target, which changes the
    strategy.
- **Chosen here: not cut.** The turn keeps the gate's settings, so the screen measures search
  at its gate settings in pots of two (trade-off (a) below). The calibration's plan, results,
  scripts and logs are in `calibration/`.

LAB_R0 is the purified file above. Both arms play it on the same machine and binaries.

## Conditions and seeds

Seeds come from `s1b0-b-lab-search`, 1,301,501 to 1,301,520 (`docs/research/seeds.json`, split
from the reservation `roadmap-s1b0-comparisons`).

| Condition | Measure | Size | Seed |
| --- | --- | --- | --- |
| T | `tools/compare.py S --base R`, S and R in the app's seat. Each of the seven training tables (`TUNING_TABLES`) is played on its own decks and the tables are pooled, using the "replayed 6 times" figure with each deck of each table as one unit | N_T hands a table (Sizes) | 1,301,501 + the table's place in `TUNING_TABLES` |
| E | LBR6-wide-T against R and against S on one seed. De = (LBR6 against S) - (LBR6 against R), paired by deal, on all-in equity (A6 reported) | N_E deals | 1,301,511 |
| A, reported | the arena: S at one seat among five R (`search table-match`), plain figure (AIVAT reported) | N_A deals | 1,301,512 |
| Speed, reported | the latency harness (`search table-latency`, record then run; `engine/crates/arena/README.md`, "Latency") on S, one thread, guard 60 s, clock guard off: p50, p95, p99, worst, fallbacks and deadline violations against that guard | 300 deals | 1,301,513 |
| Timing pilot, never pooled | S and R at each table (120 hands, `compare.py`), the arena (50 deals) and LBR6-wide-T against S (20 deals): core-seconds a hand and a deal, solves a deal | as written | 1,301,516 the tables, 1,301,517 the arena, 1,301,518 LBR6 |

T's seeds count from 0 in `TUNING_TABLES`'s order, as the lab P check's do: mixed 1,301,501,
stations 1,301,502, nits 1,301,503, tags 1,301,504, lags 1,301,505, maniacs 1,301,506, fish247
1,301,507 (written out 4 Dec 2026, before any judged table hand).

The pilot's tables all use seed 1,301,516 (each table still gets its own decks, since the table
joins the hand seed in `compare.py`). Seeds 1,301,514, 1,301,515, 1,301,519 and 1,301,520 are
held for reruns of the pilot only.

## Reading (fixed)

1. **Two one-sided p values**: p_T = 1 - Φ(x_T / SE_T) and p_E = Φ(De / SE_E). A gain is
   x_T > 0 and De < 0. They join S1b.0's family, read by Benjamini-Hochberg at q = 0.10 together
   with the other candidates' p values (ROADMAP 4.2, 2.3), once Kevin has fixed the rule.
2. **Guards**, as in the S1a screen:
   - the tables, x_T + 1.96 SE_T ≥ 0 (no loss shown);
   - the exploiter, De + 1.96 SE_E < Te, with Te as Kevin fixes it (2.2; the pilot's
     proposal is in `../pilot/README.md`), else 20 bb/100 provisional, as in the S1a screen.
3. **The lab gain** the rule multiplies by its transfer factor is x_T, the tables' pooled figure
   in bb/100. This is proposed here for every candidate, and the rule is Kevin's.
4. **Beside it, never deciding**: the bank's EV loss of S and of R on the spot bank's strata,
   weighted by how often each stratum occurs (4.2). `bank check --agent` takes LBR6's names,
   and `search6:` isn't one of them (the lbr6 crate can't depend on search; `search lbr6` has
   its own hook). Seating the searcher in the bank is a small build. If it isn't built by the
   reading, that is stated and the yardstick stands without it.
5. **Reported, never judged**:
   - each table's figure and the arena's;
   - AIVAT and A6;
   - decision speed;
   - the searcher's counts (decisions searched, multiway, `unmet`, `past_leaf`, fallbacks by
     cause);
   - LBR6's questions and solves a deal.
6. **Nothing is measured again**: no more hands, deals or seeds after a miss. The screen's
   figure is never quoted as (b)'s gain (2.3).
7. **What this answers**: case A of `EVALUATION.md` for these files (a play-time component on
   one training, which the leave-one-out row marks "yes"). It doesn't answer whether search helps
   another training of the spec as much (LBR6-wide-T's σ_T between trainings is about 13,
   `EVALUATION.md` section 3). The transfer factor carries that and the step to Mark 3.

## Sizes (fixed: N_E before the pilot, N_T and N_A from it)

**N_E = 12,000 deals, fixed.** The worker's timing run of LBR6-wide-T against S (`search lbr6
--settings wide-t --players 6 --deals 30 --seed 902 --threads 1`, seed outside the range, never
pooled) gave:
- 4.8 s a deal on one thread (1.24 hands a second);
- 20.7 solves a deal, and 38.5 searcher decisions a deal, of which 4.47 were searched;
- 15 multiway decisions, `past_leaf` 0.61% of decisions, no fallback, unsolved, work-capped
  or clock-stopped decision.
At 12,000 deals the run against S projected to about 16 thread-hours, about 4.0 container-hours
on 4 threads, inside the 6 hours. The cap of 12,000 binds.

The rule for the other two, fixed before the pilot ran:

- **N_T**: the same at every table, a multiple of 600. It is the largest whose projected run
  (S and R, all seven tables, `--jobs 4`) takes at most 12 container-hours on 4 cores, and at
  most 60,000 (the lab P check's size).
- **N_A**: a multiple of 50, the largest within 3 container-hours, and at most 20,000.
- **Each condition's MDE** (3.34 SE) and its 2.5 SE are projected from the pilot's sd and
  written here with the sizes. The pilot's hands are never pooled into the result.

If the pilot shows a systematic problem (illegal actions, a fallback share over 1%, a table
where S loses by more than 3 SE at the pilot's size, LBR6's solves a deal outside 10 to 40 against the
worker's 20.7), it stops and goes to the manager before any judged hand.

### The timing pilot (the S4/S5 worker, 4 Dec 2026, $0, never pooled)

On its seeds (tables 1,301,516 at 120 hands each, the arena 1,301,517 at 50 deals, LBR6
1,301,518 at 20 deals), with the files and binaries above, on a 4-core container with nothing
else running. Its files stay in the worker's container unless committed under `timing_pilot/`.

| Table | core-s a hand (S and R) | hands that differ | S minus R, bb/100 | z | sd a hand (bb) |
| --- | --- | --- | --- | --- | --- |
| mixed | 2.45 | 13 | +16.1 ± 34.5 | +0.47 | 3.78 |
| stations | 2.71 | 19 | -26.7 ± 61.7 | -0.43 | 6.75 |
| nits | 2.93 | 7 | +7.7 ± 9.0 | +0.86 | 0.99 |
| tags | 2.53 | 9 | +11.0 ± 7.6 | +1.46 | 0.83 |
| lags | 0.95 | 9 | +23.1 ± 11.4 | +2.03 | 1.25 |
| maniacs | 0.40 | 7 | +4.4 ± 8.6 | +0.52 | 0.94 |
| fish247 | 3.58 | 20 | -7.1 ± 17.7 | -0.40 | 1.94 |

- **The tables**: "replayed 6 times", each deck one unit. 1,866.6 core-seconds in all, 15.56
  for one hand at each of the seven tables (5 s of loading a table included). The sd a hand is
  SE × sqrt(hands), deck-clustered. Pooled within tables it is 3.11 bb (3.07 as `compare.py`'s
  ALL line pools them, ALL +4.1 ± 10.6). Only 84 of the 840 hands differ, so the sd is uncertain
  by perhaps a quarter. Stations dominates it. The engine replayed every hand.
- **The arena** (S at one seat among five R, `--threads 4`): 3.33 core-seconds a deal after a
  4.9 s load. S +27.3 ± 16.8 bb/100 (all-in equity, which equals actual here), AIVAT
  +22.2 ± 16.3, so the sd a deal is 118.4 (AIVAT 115.6). Searcher: 8.4 decisions a deal, 2.06
  solves, `past_leaf` 0.24%, no fallback, `unmet`, unsolved, work-capped or clock-stopped
  decision. No illegal action.
- **LBR6-wide-T against S** (`--threads 4`, one thread busy at 20 deals): 7.81 core-seconds a
  deal, 22.75 solves a deal, 38.8 decisions a deal, `past_leaf` 1.03%, no fallback or `unmet`.
  No illegal action. Its bb/100 is a by-product, not a reading.

**Systematic problems: none.** No illegal action, no fallback, no table where S loses by more
than 3 SE (the lowest z is -0.43), and 22.75 solves a deal, inside 10 to 40. The judged runs go
ahead.

### The sizes

| | Size | Projected time | Projected SE | MDE (3.34 SE) | 2.5 SE |
| --- | --- | --- | --- | --- | --- |
| **T** | **N_T = 10,800 hands a table** (1,800 decks of 6), 75,600 in all | 46.7 core-hours, 11.7 container-hours at `--jobs 4` (11,400 would take 12.3) | 1.13 bb/100 (sd 3.11; 1.12 at 3.07) | 3.78 | 2.83 |
| **A**, reported | **N_A = 12,950 deals** | 3.00 container-hours (13,000 would take 3.01) | 1.04 bb/100 plain, AIVAT 1.02 | 3.47 | 2.60 |
| **E** | N_E = 12,000 deals (fixed) | against S, 5.0 to 6.5 container-hours (below); against R, about 20 minutes | 6.5 to 9.5 bb/100 (below) | 22 to 32 | 16 to 24 |

- **E's time**: the pilot's 7.81 core-seconds a deal is above the 4.8 the size was fixed on.
  Projected at 4 threads, the run against S takes 6.5 container-hours on the pilot alone and
  5.0 pooled with the worker's earlier timing runs, over the 6 hours of the first projection. N_E
  was fixed before the pilot and a size isn't changed for speed, so it stays 12,000.
- **E's SE**: the pilot has no paired E. Its spread against S alone, 711 bb/100 a deal, gives
  6.5 at 12,000 deals. The lab P check's LBR6-wide-T on the lab 64M file at 12,000 deals gives
  6.9 to 7.4 a file (all-in equity), and two of its arms paired by deal (B and N) correlate at
  0.53. So SE_E is about 6.5 if S and R correlate like that, and 9.5 if not at all. With SE_E 9,
  the guard De + 1.96 SE_E < 20 holds for De under about 2.
- **Wall time** isn't a size: each run plays to its size whatever it takes.

### How the judged runs execute

- **`compare.py --jobs N` hangs with `search6`** on main: it loads the strategy once and forks,
  and rayon's thread pool doesn't survive a fork, so a forked worker waits forever at its first
  search. The hands are the same at any `--jobs` (`run_paired` splits a table by whole decks and
  merges). So the tables run as the pilot did: one `--jobs 1` process a table, at most four at
  a time. That takes about 15 hours of wall time on 4 cores (fish247 alone is about 10.7 hours),
  not 11.7. Or they run with `--jobs 4` once the worker's fix merges. The fix may change only how
  `compare.py` starts its workers, and the bindings stay the file above.
- **Restarts**: each table, each LBR6 arm, the arena and the speed run writes its own file at
  the end. A run killed before then is rerun from the start on its own seed, which plays the same
  hands. A partial output is never read, and no condition is read until all its runs are done.
- Tools come from f3421cc, as in the pilot, until Amendment 1 below.

### Amendment 1 (4 Dec 2026, about 01:40 UTC): the long runs play in shards

Containers restarted about every 30 to 45 minutes on 3 and 4 Dec, and every restart kills every
process. E against S (5 to 6.5 hours), A (3 hours) and the tables (fish247 alone about 10.7
hours one process a table) could then never finish. So they play in shards: the same deals on
the same seeds, split into pieces that each write their own file. **No hand, size, seed,
budget or reading changes.** Only how the runs are cut and put back together does.

**When.** This is committed after the speed run and E against R finished (on f3421cc's binary,
as fixed above) and before E against S, A or T started; the worker's driver held them for it.
E against R's figure alone (all-in equity +321.1 ± 6.4 bb/100, 12,000 deals) was reported to
S1b - 1 first. That is one arm, not a reading: De, x_T and A were unread. Nothing here depends on
it.

**The tooling** (PR #186, the S4/S5 worker, branch `claude/shards` at 92c2147):
- `search lbr6 --first-deal K` and `search table-match --first-deal K` play deals K to
  K + N - 1 of the seed's run, each dealt as `arena::mix(seed, d)` exactly as the whole run.
- `compare.py --first-hand H` plays hands H to H + N - 1 of the seed's run at a table (whole
  decks, H a multiple of 6). `--save` keeps the decks' absolute numbers.
- `tools/shards.py` puts the shards back together, and refuses a gap, an overlap, another seed
  or other settings, naming the files:
  - `tables`: each table's "replayed 6 times" figure and the pooled one, each deck of each
    table one unit, as the ALL line pools them;
  - `lbr6 --rows S --minus R`: De by deal on all-in equity (A6 and actual beside it), as lbr6's
    own figures compute them;
  - `arena`: the plain (all-in equity) figure and AIVAT, one sample per deal as the arena's.
  It also sums the searcher's counts.

**Why the shards are the whole run.** Three tests, all passed, are the conditions for using it:
1. Shards put end to end equal one run, row for row, for each tool and any number of threads
   (the PR's tests, in CI).
2. The merge of an unsharded run gives that run's own printed figures: to 1e-9 relative for
   lbr6 and the arena, and to the printed decimal for `compare.py` (the PR's tests).
3. The new binary plays as f3421cc's on this file's own seeds and files (the worker's
   container, since CI has no lab files):
   - E against R, 6 deals on 1,301,511: the same deal rows as text. A shard from deal 3 holds
     rows 3 to 5, and they equal the first 6 rows of the judged E against R file.
   - E against S, 4 deals: the same rows as text. A shard from deal 2 holds rows 2 and 3.
   - A, 4 deals on 1,301,512: the same rows bit for bit, with the same results and searcher
     counts. A shard from deal 2 holds deals 2 and 3.
   - T, 12 hands at mixed on 1,301,501, with f3421cc's bindings: the same hands in every
     per-hand list. A shard from hand 6 holds hands 6 to 11.
   So E against S on the new binary pairs deal for deal with E against R on f3421cc's.

**What the judged runs use from here:**
- **The `search` binary** built from 92c2147 in the worker's container, sha256
  `7c2042ac9896822b932c889258cc0451eb7fa32185687ee7bc12d309f8043f89` (rebuilt from a clean
  checkout to the same file, and logged at the driver's start). Its play is f3421cc's (test 3).
- **`compare.py` and `tools/shards.py`** from 92c2147, and the bindings fixed above (0a1deb89...).
  92c2147's `compare.py` predates #180's spawn fix, so each table shard runs as one `--jobs 1`
  process, at most four at a time.
- **Shard sizes** (an execution choice, about 20 to 30 minutes a shard):
  - E against S: 600 deals a shard, 20 shards;
  - A: 1,295 deals a shard, 10 shards;
  - T: 300 hands a shard (50 decks), 36 shards a table, 252 in all.
  A shard killed by a restart is rerun from its own first deal or hand, and its partial file is
  deleted unread. If a size must change, it may change between shards, since the merge checks
  that every deal or hand is played once.
- **The reading** is computed by `tools/shards.py` from the shards' rows, and nothing else
  changes: T's x_T is the pooled "replayed 6 times" figure, De is `lbr6 --minus` on all-in
  equity, and A is the arena's plain figure. If #186 changes before it merges, the runs keep
  92c2147 as built and tested here.

## Safeguards (CLAUDE.md, 1 Dec 2026)

1. **Trade-offs.**
   - (a) The budgets: pots of two at the gate's settings (not cut, above). Multiway pots are
     at about 1 s a solve, against the 5 s of ROADMAP 4.5's proposed gate budget, which can
     understate a multiway gain. The cost is unknown and leans against (b). On this file
     multiway decisions are rare (the census: 0.039 a seat-hand after the flop). It is
     reported with the budgets.
   - (b) The multiway turn's count is scaled from 6 decisions, and the river's is the minimum,
     unmeasured. They are rare on this file (0.053 and 0.021 multiway decisions a hand).
   - (c) The sizes: each MDE is reported, and an effect under it can be missed. E's is the
     widest (about 22 to 32 bb/100 at N_E, under "Sizes"): the exploiter condition catches
     a large change only.
   - (d) One training: see Reading, item 7.
   - (e) k10 buckets: the leaf values come from a coarse blueprint. Search may fix more on it
     (a weaker blueprint) or less (worse leaves); the transfer factor carries it.
   None of these trains or changes an agent: the screen ranks a candidate.
2. **Free check.** The timing pilot is the small version, at $0. It covers every opponent kind
   the reading uses (the seven tables, LBR6-wide-T with its off-menu sizes, the arena), and
   reports S against R at its size, the share of decisions off the tree, and anything
   systematic.
3. **Coverage.** The training set only (ROADMAP 2.6):
   - the seven training tables, which bet off the lab menu;
   - LBR6-wide-T (pot and all in, plus 0.2, 0.5, 1.1 and 2 pots, min-raises, limps, and
     opens of 2x, 3.5x and 5x);
   - the arena among lab R0s, which shares S's menu.
   No development, held-out or sealed opponent is used.
4. **Independent review.** Not needed: $0.

## Outside this file

- **(b)'s cost** (4.2, 4.5): the census of Mark 3 against itself at blueprint speed (the share
  of hands reaching the flop, the share multiway, multiway decisions a hand by street).
  `search census` is built, and Mark 3's census is a brief for Kevin's Mac, minutes at $0
  (`CENSUS_MAC.md`). On the lab R0: f 0.166, m 0.118 (`census/lab_r0.json`).
- **The selection rule** and Te: Kevin's.
