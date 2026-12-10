# S_pf's unknown-cost trade-offs p1, p3 and p5: the lab measurement (pre-registered)

8 Dec 2026, a worker for Manager Fred. $0, in cloud containers: nothing paid, nothing rented.
bb/100 throughout, ± one standard error. **Fixed before anything below has run** (the pilot
included), and **amended before any run (Amendment 1, at the end: lab_t in place of
lab_n; Amendment 2, the build check's clock fields; Amendment 3, where the judged shards run)**; the commit that adds this file is pushed before the first command. Amendments, if
any, go at the end with their time, before the runs they change.

## Why

S_pf ((b)'s searcher with the preflop search of pots of two on, `../../PREREG_PF.md`) passed
option A (`../../results_pf/`, #221). Three of its trade-offs (safeguard 1) have an unknown
cost, so they go to Kevin before S_pf is adopted (`../NEXT.md`, "Pass", "Trade-offs"):

| | Trade-off (`../../PREREG_PF.md`, safeguard 1) | Today |
| --- | --- | --- |
| p1 | The preflop search's settings, set for heads-up, not tuned six-max: the trigger (1 big blind), the solve's target and iterations (0.01 of the pot, 400), the opponent alone picking the flop's continuation strategies, the solve's average played | unknown |
| p3 | The preflop leaf tables (`lab_n.bps.pfleaf`) built from 20,000 flop deals | unknown, small |
| p5 | The opponent's preflop range in the solve is the blueprint's reading of its actions, never widened | unknown |

This file measures each one's cost in bb/100 against an alternative setting, so that Kevin
decides with numbers. It adopts nothing and tunes nothing: an alternative that wins here is a
candidate for its own promotion test, not a change to S_pf.

## What is measured, and on which agent (the proxy)

Each trade-off lives entirely inside the preflop solve. The cheapest agent that plays exactly
S_pf's preflop solves is the preflop search on the same blueprint, `pfsearch:` on lab_n
(3(a)'s agent A, `../../../preflop/results/README.md`): #210's tests show that every preflop
decision of S_pf equals `pfsearch:`'s on the same blueprint, so **before the flop the arms below
play S_pf's preflop exactly**, with each setting changed. After the flop `pfsearch:` plays the
blueprint, where S_pf searches.

So the figures are **the cost of each setting for the preflop search with the blueprint's play
after the flop**, not S_pf's own figure. They are about 50 times cheaper than S_pf's (3(a)'s E
took 2.2 core-hours for 12,000 deals, (b)'s E against S about 100), so they can be measured at a
size that resolves about 2 bb/100 at the tables. What they leave open (the transfer to S_pf, whose
own range at the flop is read from the solve and whose flop is searched) is written under
"What this can't see"; a direct check on S_pf is a separate registration if Kevin wants one.

## The arms

Every arm is `pfsearch:lab_n.bps` read `never-all-in+near-all-in`, memory-mapped, with the k10
tables, as S_pf reads lab_n (`../../PREREG_N.md`). C is S_pf's preflop search as it stands; each
other arm changes one setting (two for P1s, the target and the iterations together) through the
name options built for this file (`pf-*`, below).

| Arm | Trade-off | Options after `pfsearch:lab_n.bps?read=never-all-in+near-all-in&map=1` | Preflop leaf tables |
| --- | --- | --- | --- |
| **C** | none: S_pf's settings (`TablePreflopSettings::default()`) | none | `lab_n.bps.pfleaf`: 20,000 deals, 7 lanes, seed 1,301,558 (S_pf's own, `c2a48c22...`, rebuilt and checked) |
| **P1t** | p1, the trigger | `&pf-trigger=0.25` | C's |
| **P1s** | p1, the solve's precision | `&pf-target=0.0025&pf-iters=1600` | C's |
| **P1l** | p1, who picks continuations | `&pf-leaf-choice=both&pf-leaf=lab_n.bps.pfleaf16` | 20,000 deals, **16 lanes**, seed 1,301,583 |
| **P1p** | p1, the strategy played | `&pf-play=final` | C's |
| **P3** | p3, the leaf tables' deals | `&pf-leaf=lab_n.bps.pfleaf80k` | **80,000 deals**, 7 lanes, seed 1,301,582 |
| **P5** | p5, the opponent's range | `&pf-floor=0.02` | C's |
| P3r, beside | none: another draw of C's tables, the leaf sample's own spread | `&pf-leaf=lab_n.bps.pfleaf20r` | 20,000 deals, 7 lanes, seed 1,301,584 |

Why these alternatives:
- **P1t, 0.25 big blinds.** With six-lean's one open (2.5 big blinds), a trigger of 1 big blind
  translates every open from 1.5 to 3.5 big blinds, the tables' 2 and 3 big blind opens among
  them; LBR6's 2 big blind open still won 9.0 over fcpa against S_pf (`../../results_pf/`, "Where
  the preflop fell"). At 0.25 those are searched in pots of two.
- **P1s, four times the precision**: a target of a quarter (0.0025 of the pot) and four times
  the iterations (1,600), so whichever of the two stops a solve today, the solve goes further.
- **P1l, both players pick** (Pluribus's choice, as S's own flop search does with 16-lane
  tables), against the opponent alone (Modicum's). It needs 16-lane tables, built for it.
- **P1p, the final iteration**, against the average.
- **P3, four times the deals** for the leaf values (80,000 a flop start, against 20,000); the
  tables' size doesn't change (cells, not deals).
- **P5, a range floor of 2%** (the middle of the three floors `../../../../phase8b/s1a/range_floors/`
  counted), the existing remedy for an opponent's real hand outside the blueprint's reading: 2%
  of every combo mixed back into the other seat's range at the solve's root.
- **P3r** measures how much a different draw of the same 20,000 deals moves the figures. P1l and
  P3 change the leaf tables' draw as well as their setting, so P3r is the yardstick for that part.
  (A 16-lane build on C's own seed would hold C's 7 lanes bit for bit and isolate P1l's choice,
  but 1,301,558 to 1,301,581 are reserved for S_pf's runs, the manager's instruction.)

## Conditions, sizes and seeds

| Condition | Measure | Size | Seed |
| --- | --- | --- | --- |
| **T**, every arm but C | `compare.py X --base C` at the seven training tables (never the held-out ones), "replayed 6 times", each deck one unit | **N_T = 120,000 hands a table** (20,000 decks), shards of 6,000 hands (`--first-hand`), `--jobs 4` | 1,301,588 + the table's place in `TUNING_TABLES` (mixed 0, stations 1, nits 2, tags 3, lags 4, maniacs 5, fish247 6): the same decks for every arm |
| **E**, every arm and C | `search lbr6 --settings wide-t` against the arm, deal rows; Δ_E = (against X) − (against C), paired by deal | **N_E = 48,000 deals** (288,000 hands), shards of 1,000 deals (`--first-deal`), `--threads 4` | 1,301,587, the same deals for every arm |
| Files | the four preflop leaf tables above | as above | 1,301,558 (C's, rebuilt), 1,301,582, 1,301,583, 1,301,584 |
| Build check, first | below | 20 deals; 120 hands | the pilot's |
| Pilot, never pooled | every arm: T at 600 hands a table, E at 100 deals; and C′ (below) | as written | tables 1,301,585, LBR6 1,301,586 |

**Seeds**: `s1b0-b-lab-n-pfsearch-tradeoffs`, 1,301,582 to 1,301,595, split from
`roadmap-s1b0-comparisons`'s rest (1,301,582 to 1,301,600; the rest, 1,301,596 to 1,301,600,
stays there): 1,301,582 to 1,301,584 the leaf tables, 1,301,585 and 1,301,586 the pilot, 1,301,587
E, 1,301,588 to 1,301,594 T, 1,301,595 held for a rerun. None of option B's (1,301,566 to
1,301,581) or option A's is played.

Shards: a shard is played again from its start if it is killed, and kept only whole; the shards
of a run together must hold every hand or deal once (`tools/shards.py`). Any container may play
any shard: the result depends only on its arm, seed and first hand or deal.

## The build, and the build check

The arms' settings are name options added by this branch (its own commit, with tests, before
any run): `pf-trigger=BB`, `pf-target=SHARE`, `pf-iters=N`, `pf-leaf-choice=opponent|both`,
`pf-play=average|final`, `pf-floor=SHARE`, `pf-leaf=FILE`, after a `pfsearch:` name's other
options and among a `search6:` name's with `preflop=two`. Without them a name plays as before.
Tests: no options gives `TablePreflopSettings::default()` and the same name as before; each sets
its field; bad values, a key twice and other options after them are refused; `search6:` takes
them only with `preflop=two` and writes the non-default ones in its label; `pf-leaf` opens the
file it names.

**Build check** (before the pilot; any difference stops): main's `search` and bindings (built
from main at af87857, whose engine is 41eec61's: their sha256s are compared with option A's
`f3c483a4...` and `cce5eba2...`) and this branch's play C, and C′ (C with every default written
out: `&pf-trigger=1&pf-target=0.01&pf-iters=400&pf-leaf-choice=opponent&pf-play=average`, this
branch only), the same:
1. LBR6-wide-T, 20 deals on 1,301,586, 4 threads: the deal rows equal byte for byte, and the
   reports equal except their clock fields (`seconds`, `hands_per_second*`, `preflop_solve_ms`)
   and the `against` name;
2. `compare.py C --base R` at tags, 120 hands on 1,301,585, `--jobs 1`, R the blueprint
   (`blueprint:lab_n.bps?read=never-all-in+near-all-in&map=1`): every per-hand list of the
   saves equal.

## The pilot (a check, never pooled)

Every arm's T at 600 hands a table and E at 100 deals, and C′ against C at the tables (600 hands
a table). It stops for the manager on:
- an illegal action (LBR6's or the arm's) or a command that fails twice;
- a preflop fallback (`pfsearch.fallback`) over 1% of an arm's searched decisions in E;
- C′ against C not exactly 0 on every hand at every table (the options would be changing play);
- an arm whose setting doesn't show: P1t's preflop decisions off the menu (`off_menu`) in E not
  above C's on the same deals.

It also measures each arm's CPU a deal and a hand, which sets how the shards are spread over
containers (never the sizes, which are fixed above).

## Reading (fixed; read once, when every shard is in)

For arm X and each group g (the seven tables, the tables pooled, and E):
- **c_g**, the current setting's cost against g: at a table, Δ_t = x(X) − x(C) (compare.py's
  "replayed 6 times", each deck one unit; pooled, each deck of each table one unit); against
  LBR6, c_E = −Δ_E (LBR6-wide-T's win against C minus against X, paired by deal, all-in
  equity; actual chips and A6 beside). Positive c_g: the alternative does better against g.
- **"costs"** if c_g − 2.5 SE > 0; **"the current setting is better"** if c_g + 2.5 SE < 0;
  otherwise **"no difference seen"**, with **its bound**, c_g + 2.5 SE: at this size the
  current setting costs at most that against g.

For each trade-off (p1: P1t, P1s, P1l and P1p together; p3: P3; p5: P5):
1. **Under the line at the tables** if every arm's bound is at most 2 bb/100 at every table and
   pooled (safeguard 1's line).
2. **A measured cost** if any arm "costs" against any group: that c_g ± SE is the figure for
   Kevin (and the alternative is a candidate for its own test, not adopted).
3. **E, the exploiter**: c_E ± SE and its bound, and the direction if one is seen. At 48,000
   deals its SE is about 3 (3(a)'s 6.1 at 12,000, halved), so its bound resolves about 7, not
   2; that is stated beside the verdict, not hidden in it.
4. **P3r** (beside, not a trade-off): the same figures; if P3r moves a group as much as P3 or
   P1l does, that part of their difference is the leaf tables' draw, not their setting.

About 0.7 of the 56 readings (7 arms × 8 groups at the tables, two-sided at 2.5 SE) would flag
"costs" or "better" by chance if nothing differed; that is said beside any single flag.

Reported beside, never judged: each arm's LBR6 figure, the hands that differ at each table,
the preflop search's counts in E (decisions, off the menu, pots of two, searched, fallbacks,
solves) and its solve times (p50, p95, p99, worst), over fcpa by street, the engine's
unreplayable decisions and compare.py's flags, CPU by arm.

## What this can't see

- **The transfer to S_pf.** After the flop these arms play the blueprint; S_pf searches, from
  its own range read by the preflop solve (`own_by_solve`). A setting that changes which hands
  reach the flop is measured here with the blueprint's continuation. The direction of the
  difference is unknown. A direct check would play S_pf with each setting against S_pf at the
  tables; at about 6.5 core-seconds a hand for two searchers it costs about 40 core-hours an arm
  at 60,000 hands a table even when only the hands the preflop search touches are played (a
  harness that doesn't exist yet). It is offered, not registered.
- **One alternative a setting.** A cost measured here is the cost against this alternative, not
  against the best value; "no difference seen" says the current value is within the bound of this
  one, not of every other.
- **The lab's scale** (k10, 64M, six-lean), as for every lab figure.
- **Pots of three or more** (p2) are untouched: the preflop search doesn't run there.

## Compute and where it runs

From 3(a)'s rates (E 165 s a 1,000 deals on 4 threads; T 420,000 hands in 1,357 s on 4 jobs),
before the pilot replaces them: E about 8.8 core-hours an arm, 8 runs, about 70; T about 3.0 an
arm, 7 arms, about 21; files, build check and pilot about 3. **About 95 core-hours, about 24
hours of one 4-core container**, about 6 hours on four. $0.

## Safeguards

1. Trade-offs of this measurement: the proxy (above) and one alternative a setting; both are
   stated beside every figure. Nothing is adopted from it.
2. Free check: not required (no paid run follows from this file); the pilot plays every arm
   at every training table and at LBR6-wide-T before any judged shard.
3. Coverage: the seven training tables (their own sizes, off the menu: they trigger the preflop
   search) and LBR6-wide-T (sizes off the menu by design). The held-out tables are never played.
4. Independent review: not needed ($0).

## Amendment 1 (8 Dec 2026, before any run of this file's conditions): lab_t in place of lab_n

Made at 19:35 UTC on the manager's instruction (18:31 UTC): lab_n's files are on the encrypted branch, and its key waits on
Kevin; "check whether any of p1, p3, p5 can be bounded without lab_n (for example on a smaller
lab blueprint you train here at $0); if so, start that". Made before the files step, the build
check, the pilot or any judged shard: nothing registered above has run.

**The file.** lab_n can't be rebuilt: two 4-thread trainings of one spec differ
(`engine/crates/blueprint/README.md`, the dense layout's check against two index runs). So the
measurement runs on **lab_t**, a sibling training of lab_n's own spec, here:
`train_t.sh` (`../../../p_lab/spec.json`: six-lean, 100 big blinds, k10, the dense layout with the
full average, no pruning, training seed 1, 4 threads; 64M iterations in stages at 16M, 32M and
64M, as lab_n's), with this branch's `blueprint` binary (`454839cf...`). The k10 tables were
rebuilt here (`abstraction-build build --out /root/abstraction/k10 --buckets 10`) and are the
registered ones bit for bit (flop `222620ba...`, turn `3e4caf69...`, river `db7e6243...`, the
sha256s `run_tr.py` checks). lab_t's sha256 is written here before the files step:
**`e6e842e984b091d9b068f6ef92cfd7c1212d061c169f6cbd8a2c284ac1872ce2`** (320,796,945 bytes, lab_n's size; trained 18:50 to 19:33 UTC, 2,501 s of training, peak 3.41 GB; `train_t/`).

**What changes.**
- Every arm names `lab_t.bps` in lab_n's place (`PFT_FILE=lab_t.bps` for `run_tr.py` and
  `read_tr.py`), with its leaf tables `lab_t.bps.pfleaf*`.
- **C's leaf tables** are lab_t's own, built by 3(a)'s command on **1,301,595** (the block's
  held seed; 1,301,558 is S_pf's file's and reserved). P3's, P1l's and P3r's on their registered
  seeds (1,301,582 to 1,301,584). Their sha256s go into `files.json` before the pilot.
- **The build check** runs as registered, on lab_t (main's binary and bindings against this
  branch's, C and C′).
- Seeds, sizes, the pilot, the reading: unchanged.

**What it measures.** The trade-offs' costs for the preflop search on a training of S_pf's own
spec, not on S_pf's file. Two trainings of the lab blueprint differ by about 1 bb/100 at the
tables (E1b, #219); a trade-off is a difference between two settings on one file, so the
file's own draw enters only through how the settings interact with it. The figures are labelled
lab_t's throughout. If lab_n's key arrives, the registered run on lab_n is the manager's call
(it would be a second training, never pooled with lab_t's).

**Where.** lab_t exists only in this container, so every shard runs here (about 95
core-hours, about 24 hours).

## Amendment 2 (8 Dec 2026, after the build check, before the pilot): the build check's clock fields

The build check (19:48 UTC, on lab_t) found its deal rows equal byte for byte for main, this
branch and C′, and every per-hand list at tags equal, but stopped on the reports: they differ in
`stats.local_seconds` and `stats.local_ms_by_opponents`, and for C′ in the key of its preflop
search's counts. The first two are clock fields that the registered list (`seconds`,
`hands_per_second*`, `preflop_solve_ms`) left out: main's binary run a second time on the same
20 deals differs from its first run in exactly `seconds`, `hands_per_second*`,
`stats.local_seconds` and `stats.local_ms_by_opponents`, with its deal rows equal. The key is the
`against` name, which the rule already excepts; under it, C′'s counts equal C's (682 preflop
decisions, 53 searched, 195 solves, no fallback, 128 off the menu).

**The change.** Item 1's clock fields are `seconds`, `hands_per_second*`, `preflop_solve_ms`,
`stats.local_seconds` and `stats.local_ms_by_opponents`; the preflop search's counts are compared
by value, not by the name that keys them. `run_tr.py`'s check reads it so, and the check is read
again on the same runs (`results/check.json`, with the first reading beside it as
`results/check_first.json`). Nothing else changes.

## Amendment 3 (8 Dec 2026, during E, on the manager's instruction): where the judged shards run

Nothing in the measurement changes: the arms, seeds, sizes, shards and reading are as registered,
and "any container may play any shard" (above) already allows it. On the manager's instruction
(22:21 UTC, with Kevin's OK for the key), the shards not yet started are split over this
container and three runners, so the run ends in hours instead of a day.

- **The files.** lab_t.bps and the k10 tables are on the temporary branch
  `claude/s1b-pf-tradeoffs-files`, encrypted as `s1b-b-lab-n-files` is (AES-256-CBC, the key not
  on GitHub), checked on their sha256s after decrypting (`FILES` in `run_tr.py`, lab_t's added
  from Amendment 1). `setup_tr.sh` builds the binary and the bindings (checked against this
  container's sha256s, `0ddf2a6d...` and `cdcc00e4...`), decrypts the files and runs the files
  step.
- **The leaf tables** are rebuilt in each runner on their seeds. A leaf table file keeps its
  build's wall time in its header, so a rebuild never matches the whole file's sha256: the files
  step checks the content instead, the values and the header without `seconds` (option B's
  check; `LEAF_CONTENT` in `run_tr.py`, from this container's tables). The registered lab_n path
  compared C's rebuilt file whole and would have stopped on every rebuild; it now checks the
  content against the values option B records.
- **The parts.** At 22:28 UTC this container had finished 82 of E's 384 shards
  (`results/split_e.txt`) and was stopped (its two running shards were dropped and are played
  again from their start). `--skip` leaves those 82 out of E's list and `--part P/4` takes the
  places P modulo 4 of what is left: 76, 76, 75 and 75 shards; T's 980 split 245 each. The parts
  are cut before what is done in a container is left out, so every container cuts the same parts
  (before this change `--part` cut the list after it, which differs between containers; it had
  not been used). Part 0 is this container, parts 1 to 3 the runners (`part_tr.sh`), which push
  their finished shards to `claude/s1b-pf-tradeoffs-part<P>`.
- **Joining.** Before the reading, every runner's shards are copied here, each checked against
  the sha256s in its `.done.json`; the reader's own checks (every deal and hand once, each on its
  seed) then apply to the whole.
