# L1, the lab check: the cost of forgetting (pre-registered 15 Dec 2026)

Part 10c of design B (`../INTERFACES.md`, section 3 part 10 and section 8; DESIGN.md 7.1 on
PR #241). $0, this container (4 cores, 15 GB). **Written and committed before any reading and
before the arms' training starts.** Only the dry run below ran before it, to check the tools
accept a shared file; its numbers are never read.

## 1. The question

Design B shares every postflop decision point's storage by (players in, last preflop raiser,
stack-to-pot band of 13): after the flop the strategy forgets the preflop sizes. L1 asks, at
lab scale, whether that forgetting costs play, judged as a change that only saves memory under
Kevin's no-worse rule (CLAUDE.md, 29 Nov 2026). If L1 fails, B and C stop and the exact-state
share (E2) is the fallback (DESIGN.md 7.1); the result goes to Kevin either way.

## 2. The arms

Three trainings of one configuration, two exact and one shared, read on the same deals.

| Arm | What | Training seed |
| --- | --- | --- |
| **E1** | six-lean, exact (every decision point its own storage) | 1 (the configuration's own) |
| **E2** | E1's configuration again, the second exact run (the reference pair with E1) | 1,308,001 |
| **S** | six-lean with `"share": "spr13"` (part 2's rule, merged) | 1,308,002 |

- **The configuration** is S1b's lab configuration, `../../p_lab/spec.json` (sha256
  `3c1c7ddbae81f549a9707dc1be5caba3fecf91fcda8b36f5d5298b3ce7dfb5b7`):
  - six-lean, six players, 100bb, the k10 tables;
  - the cloud trainer's settings scaled by 1/16: integer regrets (`compact_scale` 100), the
    floor -3.1M, linear weighting every 437,500 iterations to 17.5M;
  - no pruning (Kevin, 3 Dec 2026, ROADMAP T29);
  - the dense layout with the full average (Kevin's four conditions, 2 Dec 2026), on 4 threads.

  `specs.py` writes the three specs from it, changing only the seed and, for S, `share`.
- **Layout**: dense for all three. Part 3 (the dense layout by group) is merged, so S's dense
  layout has one storage group a decision point group. The dry run counted S's game: 6,929,570
  decision points in 2,457,862 groups (preflop 38,836, flop 118,580, turn 604,556, river
  1,695,890), 30.75M information sets and 66.5M slots, against E1's 75.47M and 160.4M.
- **The tables**: k10, built here (`abstraction-build build --buckets 10`). Checksums river
  dcea9e9f1c2c1500, turn b472b71710cced64, flop 2e5a07f7749f10bd; the `.abs` files' sha256
  equal the E1b bank's (`runs/s0/evaluation/bank_np/results/k10_sha256.txt`).
- **Binaries**: `blueprint` and `lbr6` built in release from main at 3f1da82 (parts 1 to 5 and
  8 merged), the commit this file is written on. sha256 in `results/binaries_sha256.txt`; the
  Python bindings for `compare.py` built from the same tree (`pip install ./engine/crates/py`).
- **Training**: each arm in stages to 16M, 32M and 64M, then 128M, 192M and 256M iterations
  (`blueprint train --until`, a checkpoint every 20 minutes and at every stage), the three arms
  to 64M first, then the 64M readings, then the three to 256M, then the 256M readings. Equal
  iterations in every arm. Resident memory read every 30 s.
- **Two reads**: the files at 64M and at 256M (the cloud's 1,024M and 4,096M scaled by 1/16).

**Why two new exact runs.** INTERFACES section 8 asks for an existing pair if one matches the
arms' spec and layout, else a second exact arm on fresh seeds. None matches: I and A (free
check) are index runs with pruning at 64M; D (full average) is one dense run with pruning at
64M; the E1b bank (no pruning, dense) stops at 64M and its files were not kept. So E1 and E2
are trained here, on distinct seeds as EVALUATION.md section 8 asks of references.

## 3. Seeds

Allocation `s1b-bp2-l1`, 1,308,001 to 1,308,030 (`docs/research/seeds.json`, milestone S1b-2,
S1b's second part, Amendment 1;
`python tools/seeds.py check 1308001 1308030 --use s1b-bp2-l1`). The same seeds serve both
reads on purpose, so the 64M and 256M readings pair by deal.

| Seeds | Use |
| --- | --- |
| 1,308,001; 1,308,002 | training of E2; of S |
| 1,308,003 + k | the tables, main decks: table k of `TUNING_TABLES` (0 mixed, 1 stations, 2 nits, 3 tags, 4 lags, 5 maniacs, 6 fish247), S against E1 and S against E2 on the same decks |
| 1,308,010 + k | the tables' repeat on fresh decks, as above |
| 1,308,017; 1,308,018 | LBR6 fcpa6, main deals; fresh deals |
| 1,308,019; 1,308,020 | LBR6-wide-T, main deals; fresh deals |
| 1,308,021; 1,308,022 | BR6: the response's training; its valuation hands |
| 1,308,023 | the arena (S among five E1; E2 among five E1) |
| 1,308,024 | the off-tree audit |
| 1,308,025 | the dry run (section 9); never read |
| 1,308,026 to 1,308,030 | held: only to rerun a step whose run could not complete (a crash or a stop, never a result), and the PR says which |

## 4. The readings

Every reading at each read (64M and 256M), on the files of that read. Commands as `run.sh`
runs them; every step's result is written under a temporary name and renamed when complete,
so no partial reading is ever used.

| Reading | Command and size | Seeds |
| --- | --- | --- |
| **T**, the tables (judged) | `tools/compare.py blueprint:S?map=1 150000 --base blueprint:E?map=1 --tables T --seed .. --jobs 4`, E = E1 and E = E2, each of the seven tuning tables, "replayed 6 times" | main 1,308,003 + k, fresh 1,308,010 + k |
| **F**, LBR6 fcpa6 (judged) | `lbr6 --against blueprint:FILE --settings fcpa6 --deals 100000 --threads 4 --load map --deal-rows`, against E1, E2 and S | main 1,308,017, fresh 1,308,018 |
| **W**, LBR6-wide-T (judged) | as F with `--settings wide-t --deals 6000` | main 1,308,019, fresh 1,308,020 |
| BR6 (reported, with a tolerance) | `blueprint respond --iterations 256000000 --threads 4 --value-hands 1000000`, against E1, E2 and S (for S the exact responder of part 4) | 1,308,021, valuation 1,308,022 |
| Arena (reported) | `blueprint table-match --deals 400000 --threads 4 --map on`: S at one seat among five E1; E2 at one seat among five E1 (the control) | 1,308,023 |
| Off-tree audit (reported) | `offtree.py`: S against E1 at the seven tables, 1,200 hands a table, every decision of either file read with `Strategy.reading` | 1,308,024 |

LBR6-wide-T reads 6,000 deals a run (the manager's decision of 3 Dec 2026, EVALUATION.md 7.2);
fcpa6 100,000 deals, the size of the P check and of NO_WORSE.md's kept plan. The held-out
tables are never played (CLAUDE.md).

## 5. The judged conditions and the verdict

Figures are bb/100. The tables use `compare.py`'s "replayed 6 times" figure pooled over the
seven tables, each deck of each table one unit, with its cluster SE (as the P check's
`summarize.py`). LBR6 figures are paired by deal on **all-in equity**, which decides; A6 is
reported beside it (A6 is LBR6's variance-reduced score, and S is a configuration no
validation of it covered). For each deal set (main, fresh) and each read (64M, 256M):

- **T, the tables, read against the two exact runs.** x_1 = S minus E1 and x_2 = S minus E2
  on the same decks, 150,000 hands a table. T passes when
  **max(x_1 - 2.5 SE_1, x_2 - 2.5 SE_2) > -2.0**: S passes Kevin's no-worse bar against at
  least the weaker of the two exact runs.
- **F, LBR6 fcpa6, and W, LBR6-wide-T, read against the two exact runs.** Let H be the exact
  run LBR6 wins more against on that deal set (the larger of its figures against E1 and E2).
  The condition fails when **LBR6 against S minus LBR6 against H, paired by deal, is at least
  2.5 of its paired SE**: LBR6 wins more against S than against the more exploitable of two
  exact runs, beyond 2.5 SE. (This is the rule `full_average/RESULT.md` proposed, "no further
  from either than the two are from each other, plus 2.5 paired SE", which reduces to it.)

**Verdict.** L1 **passes** when all 12 judged readings pass: T, F and W, on the main and the
fresh deals, at 64M and at 256M. Otherwise it **fails**, and the report names every reading
that failed. There is no third outcome and no early stop: both reads always run in full, each
reading is read once at its fixed size, and nothing is measured again after a miss (no more
hands, deals or seeds). No group-sequential looks are used.

## 6. Reported beside the verdict (deciding nothing)

- **BR6, with its tolerance.** BR6 against each file (bb/100, ± the valuation's SE). The
  tolerance, as for the full-average check (±4.2 there): a **BR6 flag** is raised when BR6
  against S exceeds BR6 against the higher of E1 and E2 by more than 2.5 sqrt(SE_S² + SE_H²).
  A raised flag is written in the verdict line ("passes, BR6 flag raised") and goes to Kevin
  with it; the judged storage-rule BR6 check is part 10b's.
- **The plan's tables rule as written** (INTERFACES section 8, "T-plan"): S minus E1 on the
  first 60,000 hands a table of the same runs (decks 0 to 9,999 of the 150,000-hand run, which
  are the hands a 60,000-hand run plays), x - 2.5 SE > -2.0, on both deal sets and both reads.
  Section 8 says why it is not the judged form.
- **Every pairwise figure**: S minus E1, S minus E2 and E2 minus E1 for F and W (paired by
  deal, all-in equity and A6), each file's own LBR6 figures, the tables per table and pooled,
  the excess of S over the mean of E1 and E2.
- **The arena**: S among five E1 and E2 among five E1, the plain figure (all-in equity) with
  AIVAT beside, and x - 2.5 SE against -2.0 for each.
- **Off-tree shares by street** (safeguard 2): for E1 and S, the share of decisions off the
  abstract tree, preflop, flop, turn and river, over the seven tables and table by table.
- **Training**: iterations a second, peak resident memory, the strategy files' sha256 and
  sizes, information sets visited, S's groups by street.
- **Systematic signs** (safeguard 2), flagged if seen: a table where S loses to both exact
  runs below z -2.5 at either read; any illegal action or unreplayed decision; LBR6 or BR6
  winning more against S than against both exact runs at both reads, even under the bar.

## 7. What the rules can see

`oc.py` (its output is `oc.txt`, committed with this file) simulates the readings under
EVALUATION.md's case-B model with the evaluation SEs at these sizes (from the free check, the
P check and E1b) and E1b's training spread σ_T (no pruning, 64M). In short:

| | FAIL when sharing costs nothing | FAIL at a cost |
| --- | --- | --- |
| T (four readings) | 1.5% at σ_T 0; 28% at E1b's 1.0; 45% at its upper 5.5 | at -2 bb/100: 100% at σ_T 0, 86% at 1.0 |
| F (four readings) | 0.3% at σ_T 0; 1.5% at 0.7 | at +5: 95 to 100% |
| W (four readings) | 0.3% at σ_T 0; 3.7% at E1b's 6.5; 16% at 14 | at +20: 57 to 73%; at +33: 83 to 100% |
| L1 as a whole | 2% at σ_T 0 everywhere; 31% at E1b's point estimates | |

The tables carry most of the false-FAIL chance: at E1b's σ_T of 1.0 two exact runs differ at
the tables by about 1.4 bb/100 (sd), close to the no-worse margin of 2.0. A FAIL on T alone at
these levels is weaker evidence than a FAIL on F or W, and the report says so; the verdict
stands as defined.

## 8. Differences from INTERFACES.md section 8, raised once

1. **The spec.** Section 8 names `phase8b/s1a/lab_dense_spec.json` and describes it as "the
   cloud schedule scaled by 1/16". That file is not the scaled schedule: it holds the cloud's
   own (linear weighting every 7M to 280M, pruning from 140M), plus a snapshot-mean dense block,
   the layout Kevin replaced with the full average on 2 Dec 2026 (BR6 +38 to +43 at lab scale),
   and pruning, which S1b's training does not use (Kevin, 3 Dec 2026). L1 uses S1b's lab
   configuration, `p_lab/spec.json`: the 1/16 schedule the description names, the full
   average, no pruning, as every S1b lab check since 3 Dec (the P check, (b) on the lab R0, the
   E1b bank). The arms differ only in `share`, as section 8 asks.
2. **The tables rule.** Section 8 writes "x - 2.5 SE > -2.0 at the seven tuning tables
   (60,000 hands a table, paired)". At 60,000 hands a table the pooled SE of two blueprints'
   difference is about 0.70 bb/100 (the free check's 0.76, E1b's 0.57, the P check's 0.68 and
   0.74), so the bar asks x > -0.25: an S exactly as good as E1 fails a reading 36% of the time
   with no training noise at all, and L1 fails on the tables alone with chance 72 to 84% when
   sharing costs nothing (`oc.txt`, T-plan). Judged here instead: the same bar, read against
   the two exact runs as section 8 reads LBR6 (S against the weaker of E1 and E2), on 150,000
   hands a table (SE about 0.44, the size `NO_WORSE.md`'s kept plan chose for this bar). The
   plan's form is computed on the same hands and reported (section 6). If the manager or Kevin
   prefers the plan's form, the verdict under it is in the results without another run.
3. **The deciding LBR6 figure** is all-in equity, A6 beside, as every S1b lab check since the
   P check; section 8 does not say.
4. **Both reads are judged.** Section 8 says "read at 64M and 256M"; L1 passes only if both
   pass (section 5).

## 9. The dry run (before this file, never read)

`run.sh WORK dry`: E1, E2 and S to 1M iterations (E2 and S on the dry seed), then
every reading at a token size (the tables 120 hands a table, fcpa6 200 deals, wide-T 12 deals,
BR6 2M iterations valued on 20,000 hands, the arena 2,000 deals, the audit 60 hands a table),
all on the dry seed: 1,302,905 when it ran, before Amendment 1; `run.sh` now names
1,308,025 for any later dry run. Its only use was to check that `blueprint train`, `compare.py`, `lbr6`,
`blueprint respond`, `table-match` and `offtree.py` accept a shared file and that
`summarize.py` reads every output. Its results stay in the scratch directory and are not
committed.

## 10. Cost and time

$0. Projected from the E1b bank's and the P check's times on this machine: training about 3 h
an arm to 256M (9 h); at each read the tables about 9 h (four runs of 150,000 hands a table),
LBR6 about 2 h, BR6 about 1.5 h, the arena and the audit under 0.5 h. About 35 container-hours
in all, inside the plan's 3 container-days. A container restart resumes from the last stage
or checkpoint (`run.sh` skips what is done).

## 11. Files

| File | What |
| --- | --- |
| `PREREG.md` | This file |
| `specs.py` | Writes E1.json, E2.json and S.json from `p_lab/spec.json` |
| `run.sh` | Trains the arms and runs every reading (and the dry run) |
| `offtree.py` | The off-tree audit |
| `reduce_tables.py` | Keeps each deck's sum from `compare.py`'s save (the P check's) |
| `summarize.py` | Every figure, condition, flag and the verdict, from `results/` |
| `oc.py`, `oc.txt` | The operating characteristics of section 7 |
| `results/` | Written by the run: specs, binaries' sha256, training lines, memory, every reading (LBR6 deal rows gzipped), `summary.txt` and `summary.json` |

## 12. Amendment 1 (15 Dec 2026, before any reading): the seeds move

- **Why.** Merging main into this branch at about 03:35 UTC brought two allocations registered
  on main while this one was still on its branch: `s1b-blueprint2-crossover`, 1,302,881 to
  1,302,900 (its trainings C_a and C_b used 1,302,881 and 1,302,882), and
  `s1b-bp2-p6-representative`, 1,302,901 to 1,302,920 (#260). Both overlap this file's first
  allocation, 1,302,881 to 1,302,910, and `tools/seeds.py` rejects overlapping allocations. The
  entry still on its branch moves, as the crossover entry did for #260.
- **No reading had completed.** The run had trained the three arms to 64M and started its first
  reading step (the tables, S against E1 at mixed, 64M files) at 03:30 UTC. It was stopped
  there; that step's partial output was deleted unread, and no other reading had started.
- **The change.** S1b's own part (1,302,001 to 1,303,000) is fully allocated, so a second S1b
  part, `S1b-2`, 1,308,000 to 1,308,999, is opened from the roadmap's unassigned range (which
  becomes 1,309,000 to 1,310,000), and the allocation moves to 1,308,001 to 1,308,030, each seed
  at the same place in it (the old seed plus 5,120). Sections 2 to 4 give the new seeds.
- **What runs again.** E2 and S are trained again from the start on their new training seeds
  (1,308,001 and 1,308,002). E1 keeps its training to 64M: its seed is 1 and its spec is
  unchanged. The superseded E2 and S trainings' lines are kept in `results/superseded/` and
  are not used. Every reading runs as written, on the new seeds.
- **Nothing else changes**: the arms, sizes, readings, judged conditions, verdict and reported
  figures are as above.

