# S1b limps: was the remedy study undertrained? Pre-registered addendum (19 Dec 2026)

Item 1 of the independent review of the limp decision, asked for by the manager on 19 Dec 2026
for Kevin ("Begin all useful $0 work autonomously"). It runs at $0 in one cloud session's
container (4 cores, 15 GB) and, for seeds 3 and 4, in two helpers' containers by section 14. No
cloud spend, no `tools/cloud` launch. This file, the specs, the driver (`length/run.py`) and the
seeds are committed and pushed on `claude/limp-training-length` before any reading. It is not a
gate: nothing here promotes, stops or changes an agent, B0, a gate or a rule. The held-out
tables are not used anywhere. Folder: `length/`.

## 1. The question

The remedy study (`PREREG.md`, `README.md`) read every arm at 64M iterations. At the seven
tuning tables L2 (limps from the cutoff, the button and the small blind, at most two) was
−1.30 ± 1.21 bb/100 against S (the small blind only) and M (merged limps) −0.00 ± 1.28.

The crossover (`../crossover/README.md`, three runs an arm against a fixed reference R) found M's
edge over S absent at 64M and present from 256M:

| Rung | Vlm minus C (M minus S), bb/100 |
| --- | --- |
| 64M | +0.28 ± 0.63 |
| 256M | +2.08 ± 0.36 |
| 512M | +2.29 ± 0.48 |
| 1,024M | +2.76 ± 0.46 |
| 2,048M | +3.48 ± 0.74 |

So the remedy study read L2 where M's edge had not appeared yet. This addendum asks:

1. Does L2's strength against S grow with training as M's did?
2. Does its exploiter excess (LBR6-fcpa6 over S in flops of three or more players) change?
3. How does the lab's training length map to the full-scale run S1b would train?

Kevin's rule for the review: an architecture is not dropped because its curve matures later.

## 2. Comparability of the two studies (item 1.1)

| | Crossover | Remedy study | This addendum |
| --- | --- | --- | --- |
| Game | `six-lean`, 6 players, 100bb | same | same |
| Arms | C (no `limp` field), Vlm (`limp: merged`), Vre | S (no `limp` field), M (`merged`), E, F, L2, L1 | S, M, L2 |
| Buckets | k10 (sha256 in its `plan.json`) | k10, the same sha256 (`../route_l/diagnosis/PREREG.md`) | k10, the same, checked by `run.py check` |
| Recipe | compact scale 100, regret floor −3,100,000, linear [437,500, 17,500,000], no pruning, 4 threads | same | same |
| Memory layout | dense | index | dense |
| Code | cbec4065 | `main` of 17 Dec 2026 | `main` at 8a988ba (this branch's base) |
| Iterations read | 64M, 256M, 512M, 1,024M, 2,048M | 64M | 64M, 128M, 256M, 512M |
| Runs an arm | 3 | 2 | 2 here, 2 more from the helpers (seeds 3 and 4) |
| Reference | R: C's spec on one thread, seed 1,302,890, 64M | S of the same seed and length | both |
| Table metric | `compare.py X 60000 --base R`, the seven tuning tables on 1,302,891 + i, "replayed 6 times", pooled over tables with each deck one unit | `limp_tables.py Y S`, 12,006 hands a table on 1,316,067 + i, the same pooling | both, section 6 |

Checked here, before writing:

- **The crossover's C is S, and its Vlm is M.** The specs are equal apart from the seed and the
  layout (`length/specs/` against `../crossover/specs/C_a.json` and `Vlm_a.json`: equal once
  the seed and the tables' path are removed; this addendum's specs also carry `"dense": {}`).
- **The layouts are one algorithm.** The blueprint README: "The run is the index's. On one
  thread every regret, every strategy sum, every draw and every counter is the index run's, bit
  for bit"; with more threads neither layout repeats to the bit. The dense layout is also the
  faster (the crossover's C at 21,000 to 29,000 iterations a second; the remedy study's S at
  10,000 to 24,000, sharing this container with readings at times).
- **The two table metrics estimate the same thing.** Both play the arm in one seat of a table
  of bots and replay the same deals with the base in that seat. `compare.py X --base R` and
  `limp_tables.py Y S` both measure the arm's win rate at the bot tables less the base's on the
  same decks. The crossover's Vlm minus C is a difference of two such figures against R, so R
  cancels in expectation and it estimates M's win rate at the tables less S's, which is what
  `limp_tables.py M S` measures directly. They differ in hands, decks and noise, not in target.
- **What is not comparable**: the crossover read at 60,000 hands a table against one R, the
  remedy study at 12,006 against each seed's own S; the remedy study's runs are on another
  layout and code version; and the remedy study's 64M figures are its runs, not the crossover's.

## 3. Why fresh trainings, not resumed ones

The brief asks to extend S, M and L2 "from your 64M states, where resuming is valid". It is not
valid here, so fresh runs replace it:

- **No checkpoint survives.** The diagnosis's and the remedy study's `train.py` deleted each
  run's `checkpoint.ckpt` once its 64M file was written (to save disk). A strategy file holds
  the average strategy only, not the regrets or the sums a resume needs.
- **Four-thread runs do not repeat to the bit**, so S_1 to 64M cannot be rebuilt either.

So S, M and L2 are trained afresh on new seeds (section 15), on the dense layout, with every
checkpoint kept, and the 64M rung is read again on these runs. That makes 64M a replication of
the remedy study's figures on new seeds and the crossover's layout (section 9, rule 7).

## 4. The arms and runs

`length/specs/`, each with the recipe of section 2 and `"dense": {}`:

| Run | Limp rule | Seed |
| --- | --- | --- |
| S_1, M_1, L2_1 | none, `merged`, `limited:co+btn+sb:2` | 1,316,101, 1,316,102, 1,316,103 |
| S_2, M_2, L2_2 | the same | 1,316,104, 1,316,105, 1,316,106 |
| S_3, M_3, L2_3 (helper, seed 3) | the same | 1,316,107, 1,316,108, 1,316,109 |
| S_4, M_4, L2_4 (helper, seed 4) | the same | 1,316,150, 1,316,151, 1,316,152 |
| R | none, **one thread** | 1,302,890 (the crossover's) |

Sizes at k10 (`blueprint size`): S 75.5M information sets, 160.4M slots; M 213.1M and 466.5M
(2.82 and 2.91 times S); L2 79.0M and 168.7M (1.05 times). Dense memory 2.1, 6.0 and 2.2 GB; the
crossover's Vlm peaked at 9.7 GB, inside this container's 15 GB.

**R** is the crossover's reference, retrained here: on one thread the trainer is deterministic,
so its checkpoint's sha256 at 16M, 32M and 64M must equal the crossover's (`length/plan.json`).
That also tests that the trainer at this commit is the crossover's trainer.

## 5. The rungs

**64M, 128M, 256M, 512M.** Each run trains once through all of them (`blueprint train --until`
at each rung, saving its checkpoint every 15 minutes and keeping it), so reading a rung trains
nothing extra and each run's rungs pair with each other.

- 512M is the top. The crossover's 1,024M and 2,048M rungs would double and quadruple the
  training (section 11). The checkpoints are kept, so a later extension resumes them.
- Reading against R is at 64M, 256M and 512M, the crossover's rungs (it read no 128M).

## 6. The readings at each rung

For seed k at rung r, with S1b's read rules (`never-all-in+near-all-in`), on the files of that
seed and rung. Commands as `run.py` runs them (`K10` the k10 tables, `X` a strategy file):

| Reading | What | Command | Size |
| --- | --- | --- | --- |
| **Tab** | M_k and L2_k against S_k at the seven tuning tables | `limp_tables.py "blueprint:Y?tables=K10&read=...&map=1" "blueprint:S?..." --hands 12006 --seed 1316110 --jobs 4` (table i on 1,316,110 + i) | 12,006 hands a table, the remedy study's size |
| **R** | S_k, M_k and L2_k against R | `tools/compare.py "blueprint:X?tables=K10&read=...&map=1" 60000 --base "blueprint:R?..." --tables t --seed 1302891+i --jobs 4 --save`, then `../../p_lab/reduce_tables.py` | 60,000 hands a table; the crossover's command and decks, reused on purpose; at 64M, 256M, 512M |
| **F** | LBR6-fcpa6 against S_k, M_k and L2_k, its preflop S_k of the same rung | `lbr6 --against blueprint:Y?read=... --settings fcpa6 --play blueprint:S_k?read=... --deals 100000 --seed 1316117 --players 6 --threads 4 --tables K10 --by-line on --deal-rows --line-rows` | 100,000 deals, the remedy study's size |
| **Self** | each of S_k, M_k, L2_k against itself before the flop | `examples/preflop_lines --strategy blueprint:Y?read=... --tables K10 --deals 50000 --seed 1316118 --threads 4` | 50,000 deals |

Every reading uses the same seeds at every rung and for every seed, so each run's rungs pair by
deck or deal, and the arms of a seed share decks. Before each reading the strategy file's
sha256 is checked against the training log. An LBR6 report with an illegal action stops the
driver. Per-hand rows and compare.py's saves stay outside the repository; the reports, the
tables' summaries and the deck sums (`reduce_tables.py`) are committed.

## 7. Checks

1. **Binaries.** Built from this branch (`cargo build --release --locked -p blueprint -p lbr6
   -p abstraction --bins`, `-p lbr6 --example preflop_lines`, `pip install ./engine/crates/py`);
   sha256 in `length/plan.json` (`run.py check --record`, this container). Another container
   checks its build with `run.py check`; a difference is recorded in its PR and does not stop
   it, because R's checkpoint check (2) tests the trainer and the code is the same commit.
2. **R.** Its checkpoint sha256 at 16M, 32M and 64M equal to the crossover's. If any differs,
   R stops, no reading against R runs in that container, and the report says so.
3. **The reading code against the crossover's** (only in this container; it decides whether
   the crossover's runs are pooled in 8.2). The crossover's code (cbec4065) is built in a git
   worktree: its bindings and `tools/compare.py` (built on 19 Dec: its blueprint, lbr6 and
   bindings have the sha256s of the crossover's `plan.json`, so they are its binaries exactly).
   Both versions play S_1 at 64M against R at
   the table `mixed`, 6,000 hands, seed 1,316,119, `--jobs 4` (`run.py equiv`). **Pass**: the
   saved per-hand `resampled` values and `decks` are identical. If they differ, or the old code
   cannot read this commit's files, the crossover's runs are not pooled and its figures are
   reported beside this study's only.
4. **Dry run** (`run.py dry`), before the first training: S, M and L2 to 1M and 2M on the dry
   seed, each reading at toy size; exit codes and files only, never read, then deleted. Run on
   19 Dec at 17:55 UTC with every reading but R's (R was training); it is run again for R's
   reading once R passes check 2.
5. **No reading is opened** (looked at or summarised) until `length/analyze.py`, which
   implements sections 8 and 9, is committed. The driver writes reports without printing them.
   If `analyze.py` and this text differ, this text decides and the difference is reported.

## 8. Statistics

Seeds are independent trainings, so the spread of a figure over seeds holds the training noise.
"With training noise" below means that spread is in the SE. Until the helpers' seeds arrive
n = 2 and the figures are reported as preliminary; the reading of section 9 uses every seed in
at that rung (n = 4 at 256M if all arrive; at 512M seeds 1, 3 and 4, and 2 if time allows).

**8.1 Tab (against S).** For arm a in {M, L2}, seed k, rung r: d_ak(r), `limp_tables.py`'s pooled
"replayed 6 times" figure (bb/100), with its evaluation SE e_ak(r) (decks the units). L2 minus M
is taken deck by deck within a seed (the remedy study's `T_minus_M`). Over the n seeds:

- the mean D(r);
- the evaluation covariance c_jk of two seeds' figures: the seeds share decks, so their
  evaluation errors correlate. ρ is measured from seeds 1 and 2's per-deck values here, and
  c_jk = ρ e_j e_k is used for every pair (for pairs with seeds 3 and 4 too);
- **SE with training noise**: SE² = s²/n + c̄, s² the sample variance of the n figures and c̄ the
  mean c_jk over pairs j ≠ k (the unbiased estimate when every figure has the same evaluation
  error); 95% interval with t on n − 1 degrees of freedom (12.71 at n = 2, 4.30 at n = 3,
  3.18 at n = 4);
- the evaluation-only SE beside, √(Σ_jk c_jk) / n with c_kk = e_k²;
- σ_T of the figure by the method of moments, √max(s² − mean e² + c̄, 0), reported;
- **the change** between two rungs: each seed's own d_ak(r2) − d_ak(r1) (same decks, same S
  seed), its evaluation SE from the per-deck values, then the same rule over seeds;
- **the slope**: each seed's least-squares slope of d_ak on log2 r over 64M, 128M, 256M, 512M
  (bb/100 a doubling), the same rule.

**8.2 R (against R).** The crossover's statistics, by its `analyze.py` functions: run score
s_xk(r) for each run (pooled over the tables, each deck one unit); the gap between arms
Δ(r) = mean s(arm) − mean s(other) with the **pooled two-sample t** on run scores and the
**Welch guard** (the first arm's run sd over 1.5 times the second's); the change between rungs
from each run's own change (paired by deck); the slope of each run over 64M, 256M, 512M on
log2 r; σ_T by the method of moments. Contrasts: M − S, L2 − S, L2 − M.

- **Pooled with the crossover** if check 7.3 passes: its C_a, C_b, C_c join S's runs and Vlm_a,
  Vlm_b, Vlm_c join M's (same game, recipe, layout, reference, command and decks). Then L2 − S
  has 4 + 7 runs with all four seeds (9 degrees of freedom) and M − S 7 + 7. This is the
  primary R figure when
  allowed; this study's runs alone are reported beside.
- If 7.3 fails, this study's runs only, and the crossover's figures beside.

**8.3 F (LBR6-fcpa6).** For a in {M, L2}: x_ak(r), LBR6's win against a_k less its win against
S_k, deal by deal on the same deals, in bb/100 (the remedy study's measure and cells, by its
`analyze.py` and the diagnosis's `per_deal`). Cells: all hands; **flops of three or more
players (X3, the headline)**; by preflop line; and the seat split of unraised limped flops of
three or more players by LBR6's seat. Also L2 − M by deal, and LBR6's absolute win against S_k
(S's own exploitability as it trains). Over seeds as 8.1, with ρ from seeds 1 and 2's deal rows.

**8.4 Self.** The share of hands that reach a flop of three or more players, overall and in
limped pots, for each arm, seed and rung; the mean over seeds with their spread. Descriptive.

**8.5 Seeds 3 and 4.** Each helper commits, for its seed k, the same reports and summaries,
and `length/results/figures-seedk.json`, which `analyze.py --figures k` writes from its local
rows (every 8.1 and 8.3 figure of that seed with its evaluation SE). The pooled reading takes
seeds 3 and 4 from those files. It waits for them until 12 hours after this container's seed 1
512M reading; a rung missing then is reported with the seeds that are in, and can be added later
under the same rules.

## 9. The reading (fixed), by `analyze.py`

For M, for L2, and for L2 − M, on Tab (8.1) and on R (8.2):

1. **The gap at each rung**: **ahead** if the 95% interval with training noise is above 0,
   **behind** if below, otherwise **no clear difference**; **within 2** if the whole interval
   lies inside −2 to +2 (the safeguards' line).
2. **Growth** from 64M to the top: c(64M, top). **Grows** if its interval is above 0,
   **shrinks** if below, otherwise **no clear change**. c(64M, 256M), each one-rung change and
   the slope beside.
3. **L2's growth against M's** over 64M to the top: c_L2 − c_M. On Tab, each seed's difference
   of changes (the same S, decks and seed), by 8.1's rule; on R, the L2 runs' changes against
   the M runs' by the pooled two-sample t. **Grows less than M** if the interval is below 0,
   **more** if above, otherwise **no clear difference**.
4. **Still rising at the top**: c(256M, 512M). **Still rising** if its interval is above 0;
   otherwise its interval is given, and a figure without a clear change at the top is not read
   as having levelled off.
5. **The exploiter excess**, X3 of 8.3, for M, L2 and L2 − M: its level at each rung and
   c(64M, top): **falls**, **rises** or **no clear change**, as rule 2.
6. **Multiway flops** (8.4): each arm's share at each rung and its change from 64M to the top.
7. **Replication**: this study's 64M Tab and X3 figures against the remedy study's (both SEs);
   this study's M − S on R at 64M, 256M, 512M against the crossover's Vlm − C.

What the outcomes would mean (for the reader; this addendum decides nothing):

- If L2's gap grows as M's does (rule 3 no clear difference, or more) and its X3 excess stays
  below M's, the 64M reading undersold L2: at the lengths S1b trains (section 10) it would keep
  the limp strength at less of the limp exploitability.
- If M's gap grows and L2's does not (rule 3: less), the strength that comes with training
  needs the limps L2 removes, and L2 trades strength for exploitability by the measured amounts.
- If this study's M does not grow while the crossover's did, the replication failed; checks
  7.2 and 7.3 and rule 7 are there to locate why.
- An arm still rising at 512M (rule 4) is not judged on its 512M level alone.

## 10. Transfer across abstraction sizes (item 3)

The crossover's bucket count is this study's (k10, the same tables). Sizes by `blueprint size`:

| Arm | k5 information sets | k10 | k200 | k200 over k10 |
| --- | --- | --- | --- | --- |
| S | 41.0M | 75.5M | 1,384.7M | 18.35 |
| M | 131.0M | 213.1M | 3,334.4M | 15.65 |
| L2 | 42.9M | 79.0M | 1,448.9M | 18.35 |

If a run matures by iterations per information set (the crossover's working assumption, lab N
like full-scale k200 at 18.4 N), the planned full-scale lengths sit at these lab rungs:

| Full scale (k200) | S and L2 in the lab | M in the lab |
| --- | --- | --- |
| Mark 3's 4,096M | 223M | 262M |
| Route 1, 16,384M (central) | 893M | 1,047M |
| Route 1, 32,768M (top) | 1,786M | 2,094M |

So the remedy study's 64M (1.2 billion full-scale iterations for S) is below every length S1b
would train, and this addendum's 256M and 512M rungs are at the low end of that range. Two
caveats, reported with the results: M has 2.82 times S's information sets at k10 but 2.41 times
at k200, so the lab makes M relatively bigger than full scale does; and the assumption itself is
untested here. Optional check O1 (section 12) tests it at k5, if time allows.

## 11. Trade-offs and limits (quality safeguard 1)

No paid run is involved; these are limits on what the addendum can show.

| Choice | Saves | Possible cost | How it shows |
| --- | --- | --- | --- |
| 512M top, not 1,024M or 2,048M | About 25 hours of training a seed | An L2 edge that appears only past 512M is missed | Rule 4 says whether the gap is still rising; checkpoints are kept for an extension |
| Three seeds, not more | Training time | Training-noise intervals on 2 degrees of freedom (t 4.30) on Tab | σ_T reported; the R figures pool the crossover's runs (7.3) |
| 12,006 hands a table on Tab | About 2 hours a rung | Evaluation SE about 1.2 a seed | Reported beside the training-noise SE |
| fcpa6 only, not wide-T | About 1.5 hours a rung | fcpa6's preflop is S's, so it never limps from UTG or HJ; the excluded lines are item 3's lane | Stated with the X3 figures |
| No R reading at 128M | About 1.4 hours a seed | None for comparability (the crossover read no 128M) | |

## 12. Optional, only if time remains

**O1, k5.** The k5 tables (`abstraction-build build --buckets 5`), S_k5, M_k5 and L2_k5 (one
seed each, section 15) to 32M, 64M and 128M, and Tab of M_k5 and L2_k5 against S_k5 at each
(`run.py optional --what k5 --k5 DIR`). By the iterations-per-information-set assumption, k5 at
N is like k10 at about 1.8 N for S and L2 and 1.6 N for M, so M's edge should show earlier at
k5 if the assumption holds. One seed: descriptive only, evaluation SEs only. About 9 hours, so it
runs only if both seeds reach 512M with their readings before 22 Dec 2026 at 00:00 UTC.

## 13. Order, time and disk (this container)

- R trains on one thread alongside everything else (about 3 to 4 hours).
- Then `run.py ladder --plan 1:256,2:256,1:512,2:512`, the brief's priority: seed 1 rung by rung
  to 256M (train S_1, M_1, L2_1 to 64M, read 64M; to 128M, read; to 256M, read), seed 2 the
  same, then seed 1 to 512M and read. Seed 2 to 512M comes last and is an extra: the helpers'
  seeds 3 and 4 carry 512M with seed 1 (the manager's split of 19 Dec). R readings catch up after each rung once R has
  passed check 7.2. Check 7.3 runs once S_1 at 64M and R are both there.
- Rates at 4 threads, dense (the crossover's and this dry run's): S about 25,000 iterations a
  second, L2 near S's, M about 14,000. Training to 256M about 11 hours a seed, to 512M about 11
  more; readings about 6 hours a seed to 256M and 2.5 hours at 512M. About 61 hours in all, so
  the 512M readings end around 22 Dec if no restart intervenes.
- Disk: checkpoints 1.9, 5.6 and 2.0 GB a seed (S, M, L2), strategy files 0.32, 0.93 and
  0.34 GB a rung; about 33 GB in all, with 48 GB free.

## 14. Seeds 3 and 4: the helpers' steps

Each helper works on its own branch, made from this branch at or after this section's commit, in
a container with 4 cores and 15 GB, from the repository's root. Its seed k and tag:

| Helper | Branch | k | Tag | Training seeds (S_k, M_k, L2_k) | Dry run | Reruns |
| --- | --- | --- | --- | --- | --- | --- |
| Seed 3 | `claude/limp-training-length-seed3` | 3 | `seed3` | 1,316,107 to 1,316,109 | 1,316,140 | 1,316,141 to 1,316,149 |
| Seed 4 | `claude/limp-training-length-seed4` | 4 | `seed4` | 1,316,150 to 1,316,152 | 1,316,153 | 1,316,154 to 1,316,160 |

The reading seeds are the same for every seed on purpose (section 6: Tab 1,316,110 + i, F
1,316,117, Self 1,316,118, R the crossover's 1,302,891 + i), so every seed's figures share decks
and deals and pair with each other's. The specs carry the training seeds (`length/specs/`).

```
SP=<your scratch folder>; L=docs/research/runs/s1b/blueprint2/limp_remedies/length
K=3; TAG=seed3                                   # the seed-4 helper: K=4; TAG=seed4
(cd engine && cargo build --release --locked -p blueprint -p lbr6 -p abstraction --bins \
   && cargo build --release --locked -p lbr6 --example preflop_lines)
python3 -m pip install ./engine/crates/py
engine/target/release/abstraction-build build --out $SP/k10 --buckets 10
python3 $L/run.py check --k10 $SP/k10            # k10 must match; binaries: record any difference
python3 $L/run.py dry --k10 $SP/k10 --work $SP/runs --raw $SP/raw --tag $TAG
nohup python3 $L/run.py r --k10 $SP/k10 --work $SP/runs --tag $TAG > $SP/r.log 2>&1 &
nohup python3 $L/run.py ladder --k10 $SP/k10 --work $SP/runs --raw $SP/raw --tag $TAG \
   --plan $K:256,$K:512 > $SP/ladder.log 2>&1 &
```

- Rungs: 64M, 128M, 256M, then 512M, each read as section 6 says (the driver does it).
- Waiting: one background wait that exits when the job ends, never a foreground sleep-poll.
  A restart loses nothing: rerun the same `r` and `ladder` commands (they resume). If R is
  still training when the ladder ends, rerun `ladder` once R reports ready (it then reads R).
- **Results folder**: `docs/research/runs/s1b/blueprint2/limp_remedies/length/results/`, only
  the files of your seed and tag, all small:
  - `train-$TAG.jsonl`, `R-$TAG.jsonl`, `steps-$TAG.jsonl` (and the dry run's `-dry` logs);
  - `tables/M_$K-*.json`, `tables/L2_$K-*.json`, `fcpa6/{S,M,L2}_$K-*.json`,
    `self/{S,M,L2}_$K-*.json`, `R/{S,M,L2}_$K/`;
  - `figures-seed$K.json`, from `python3 $L/analyze.py --figures $K --raw $SP/raw` after each
    rung's readings.
  Commit and push these after each rung. Nothing else is changed; the per-hand rows stay in
  `$SP/raw`. A draft PR is optional; do not merge. Report a failed step in the branch's
  `steps-$TAG.jsonl` as the driver logs it.
- Skip `run.py equiv` and section 12; they run in this container only.

## 15. Seeds (`docs/research/seeds.json`, allocation `s1b-limp-length`)

| Seeds | Use |
| --- | --- |
| 1,316,101 to 1,316,103 | S_1, M_1, L2_1 |
| 1,316,104 to 1,316,106 | S_2, M_2, L2_2 |
| 1,316,107 to 1,316,109 | S_3, M_3, L2_3 (helper, seed 3) |
| 1,316,110 to 1,316,116 | Tab, table i on 1,316,110 + i |
| 1,316,117 | F (LBR6-fcpa6) |
| 1,316,118 | Self |
| 1,316,119 | check 7.3 (one table, never scored) |
| 1,316,120 | held (not used) |
| 1,316,121 to 1,316,123 | O1: S_k5, M_k5, L2_k5 |
| 1,316,124 | this container's dry run (never read) |
| 1,316,125 to 1,316,139 | held for reruns here |
| 1,316,140 | the seed-3 helper's dry run (never read) |
| 1,316,141 to 1,316,149 | the seed-3 helper's reruns |
| 1,316,150 to 1,316,152 | S_4, M_4, L2_4 (helper, seed 4) |
| 1,316,153 | the seed-4 helper's dry run (never read) |
| 1,316,154 to 1,316,160 | the seed-4 helper's reruns |

Reused on purpose: R's 1,302,890 and the R reading's decks 1,302,891 + i, both the crossover's,
so every R figure here pairs with its runs deck by deck.

## 16. Files

- `length/specs/`: the runs' specs (`$K10` and `$K5` stand for the tables' folder).
- `length/run.py`: the driver. `length/plan.json`: R's checkpoint sha256s and the binaries'.
- `length/analyze.py` (committed before any reading is opened, check 7.5).
- `length/results/`: `train-TAG.jsonl`, `R-TAG.jsonl`, `steps-TAG.jsonl`, `tables/`, `R/`,
  `fcpa6/`, `self/`, `equivalence.json`, `figures-seed3.json`, `figures-seed4.json`, and the
  analysis.

## 17. Changes after the first commit (all before any reading existed)

- 19 Dec, about 19:00 UTC: seed 4 added (a second helper, the manager's message of 18:49 UTC),
  on the seeds held for it; the split moved to seeds 1 and 2 to 256M and seed 1 to 512M here,
  seeds 3 and 4 to 512M in the helpers' containers, seed 2 to 512M last as an extra.
