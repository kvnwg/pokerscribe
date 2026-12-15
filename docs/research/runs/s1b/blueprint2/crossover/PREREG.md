# Does a richer six-max blueprint overtake the plain one with more training? The crossover ladder (pre-registration)

10 Dec 2026, a worker for Manager Fred (the crossover worker). $0: this container's 4 cores and,
if the manager starts them, runner containers of the same kind. A measurement for the overall
plan (`../PLAN.md`), not a gate: nothing is promoted, tuned or paid for from it. Figures are
bb/100, plus or minus one standard error unless marked otherwise.

Written and committed before any reading of any file below. Two trainings started earlier,
since training reads nothing: C_a (05:23 UTC) and the reference R (10:18 UTC). Their history,
restarts and a small speed check included, is in "Before this file" at the end.

## The question

Bigger preflop menus and limps in the tree lose to the plain `six-lean` tree at matched lab
training (Q_re against R: -6.8 at 64M, -3.7 ± 0.8 at 256M, `../../preflop/results/README.md`,
"t256"; the limp trees: "S1a: cheap approximate limp handling" in `experiments.md`). The open
hypothesis: a richer game needs more training to converge, so it loses at small budgets and
wins past a crossover. Nobody has measured where, or whether, that crossover comes. Every
earlier reading was one training an arm, so its SE counted the deals only, never the training
(`EVALUATION.md`, case B).

This experiment trains three configurations three times each, on fresh seeds, up a ladder of
budgets, and at each rung reads each richer configuration against the control at the seven
training tables and on LBR6-wide-T, with standard errors that include the training noise.

## The arms, and why these two

All three share S1b's lab spec (`../../p_lab/spec.json`: six players, 100 big blinds, the k10
tables, the dense layout with the full average, no pruning, linear weighting to 17.5M, 4
threads), with fresh training seeds. Only the game differs.

| Arm | Game | Information sets (k10) | Dense arrays | Strategy file |
| --- | --- | ---: | ---: | ---: |
| **C**, the control | `six-lean` | 75.5M | 2.09 GB | 0.32 GB |
| **Vre**, re-raise sizes | `six-lean-reraises`: the min re-raise and re-raises of 1.1 and 2 pots beside 3 times at the 3-bet | 243.3M | 6.79 GB | 1.04 GB |
| **Vlm**, limps in the tree | `six-lean` with `limp: merged`: every seat may limp and limp behind; limp lines share one postflop tree per flop state | 213.1M | 6.00 GB | 0.93 GB |

(`blueprint size --players 6 --stack 100 --buckets 10`, this commit; Vlm's training was tested
at 2M iterations here: it builds, trains at 26,000 iterations a second at the start and peaks at
8.0 GB with its export.)

**The evidence for the two.** Where R0-P (Mark 3 with the never-all-in read) loses to B0 at the
training tables (`../PLAN.md`, section 1, from `../../../s0/mac_mark3/results/split/`):
- **Hands with a limp** (read as a 2.5bb open) carry about 57% of the loss (-11.0 of -19.4 a
  table): stations -52.3 of -83.5, fish247 -14.9 of -19.3, where 61% to 65% of hands have one,
  mostly multiway. Mark 3's turn and river decisions after a limp read as an open are 19% of
  all its turn and river decisions (`../../menu_mark3/results/README.md`). **Vlm** puts every
  limp on the tree with the pot read right (the S1a audit: the flop pot at its real size,
  against 2.2 times in `six-lean`'s reading). Earlier lab readings found the limp trees
  undertrained, not worse in themselves (`LIMP_APPROX.md`: class A against S64 rising +3.05 a
  doubling, zero at about 99M; at matched 180M, -0.16 ± 0.84 and +1.37 ± 0.84 on two
  trainings), so it is the clearest candidate for a crossover. The merged tree is the one of the
  limp trees that fits a lab container (`everyone` needs 15.3 GB at k10).
- **Unlimped preflop facing a raise** carries -7.4 a table, most at maniacs (-26.9, of which
  re-raises to other sizes -10.7), and LBR6-wide-T's preflop re-raises carry 75.6 of its 88.9
  bb/100 preflop edge over fcpa against Mark 3. **Vre** adds exactly those re-raise sizes. Its
  matched gap was closing in the lab (-6.6, -6.8, -5.3, -3.7 at 32M to 256M, one training), with
  a projected crossing near 1,200M: this ladder tests that projection on fresh trainings.

Left out, with reasons: the opens menu (`six-lean-opens`: its pace slowed at 128M, and opens
carry 12.5 of the 88.9); both menus at once or re-raises with limps (19.7 and 18.8 GB at k10,
over this container's 15 GB: a technical limit); more buckets (bucket error 0.26 ± 0.06 on Mark
3: small); a richer multiway postflop menu (postflop play in unlimped pots is about even
against B0, -0.19 a table, so no leak there to target). Postflop off-menu exposure is
translation, search's channel, not the menu's.

## Runs and seeds

Seeds: `s1b-blueprint2-crossover`, 1,302,881 to 1,302,920 (`../../../../seeds.json`).

| Runs | Training seeds |
| --- | --- |
| C_a, C_b, C_c | 1,302,881, 1,302,882, 1,302,883 |
| Vre_a, Vre_b, Vre_c | 1,302,884, 1,302,885, 1,302,886 |
| Vlm_a, Vlm_b, Vlm_c | 1,302,887, 1,302,888, 1,302,889 |
| R, the reference (below) | 1,302,890 |
| The seven training tables, at every rung for every run | 1,302,891 + i, i the table's place in `TUNING_TABLES` (mixed 891, stations 892, nits 893, tags 894, lags 895, maniacs 896, fish247 897) |
| LBR6-wide-T, at every rung for every run | 1,302,898 |

1,302,899 to 1,302,920 are held: for a reading on fresh deals if the manager asks for one, with
its own entry first. A failed or killed reading is played again from its start on its own seed.
(15 Dec 2026, after the readings: the allocation is narrowed to 1,302,881 to 1,302,900, and only
1,302,899 and 1,302,900 stay held. 1,302,901 to 1,302,920 went to `s1b-bp2-p6-representative`
(#260), registered on main while this entry was still on its branch. No seed from 1,302,899 up
was used here, so no reading changes.)

**Three trainings an arm.** A run's score is the configuration's mean plus a training effect
plus evaluation error (`EVALUATION.md`, 5.2). At 64M the lab bank put the training sd at the
tables at about 1.0 bb/100 (0 to 5.5, E1b) and on LBR6-wide-T at 3.8 (0 to 14, 6,000 deals);
nothing has measured it past 64M or on a bigger tree, where it may be larger. With one training
an arm, a gap of a few bb/100 can't be told from training noise. Three an arm is the fewest that
gives a usable t (4 degrees of freedom); "Power" gives what it can see.

Specs: `specs/RUN.json`, each `../../p_lab/spec.json` with its seed and, for Vre and Vlm, its
game (sha256 in `plan.json`). Binaries: `blueprint`, `lbr6` and the bindings built from this
commit (sha256 in `results/binaries_sha256.txt` and `plan.json`; every container checks its
build against them before training).

## The reference R

Every table reading of every run at every rung is against one file, **R**: the control's spec
trained on **one thread**, seed 1,302,890, to 64M iterations. On one thread the trainer is
deterministic bit for bit (checked here: two 2M trainings gave the same checkpoint sha256; the
strategy files differ only in the header's training seconds), so every container trains its own
R and checks the checkpoint's sha256 against `plan.json` before any reading. No file moves
between containers. R is never scored as a run: it is the common base that cancels in every
contrast (`EVALUATION.md`, 5.2, the shared part D). A fixed reference also pairs every run's
rungs by deck, so each run's own curve is read paired.

(Against B0 instead, the same 3,000 hands took 8 to 10 times as long with a larger SE, measured
here on C_a's 64M file; B0 is not used.)

## The rungs

**64M, 256M, 512M, 1,024M**, and **2,048M** as the extension. Every training passes through each
(stages at every doubling from 16M), so reading a rung trains nothing extra.

- The relevant range: by iterations per information set, the lab's `six-lean` at N iterations
  is the full-scale k200 tree (1.39 billion information sets) at about 18.4 N. So 256M to 2,048M
  cover 4.7 to 38 billion full-scale iterations: from just past Mark 3's 4,096M file (the lab's
  222M) to the top of the plan's Route 1 (16,384M central, 32,768M at most), with 64M as the link to the earlier lab
  readings.
- **The top rung** is 1,024M. The extension to 2,048M runs if the manager decides it, by time
  and usage only, before any 1,024M table reading is read; it is then read under the same rules
  and reported beside, the 1,024M reading standing as written.
- A rung is read only when all nine runs have its readings.
- **Decided, 10 Dec at about 23:50 UTC, before any reading**: the extension runs. The manager
  approved nine containers (this one with C_a, eight runners) and left the extension to this
  worker on time alone, fine with it if it adds about a day. On nine containers it adds about
  20 hours. Every part runs `part.sh RUN 2048000000`, which reads 64M to 1,024M first, as
  before, and then trains on to 2,048M.

## The readings at each rung

For every run X at every rung, with S1b's read rules, memory-mapped:

| Reading | Command | Size | Score |
| --- | --- | --- | --- |
| **T**, the seven training tables | `tools/compare.py X 60000 --base R --tables t --seed 1302891+i --jobs 4`, X = `blueprint:FILE?tables=k10&read=never-all-in+near-all-in&map=1`, R the same | 60,000 hands a table | "replayed 6 times", pooled over the seven tables with each deck of each table one unit (`../../preflop/read_b.py`'s `cluster`) |
| **E**, LBR6-wide-T | `lbr6 --against blueprint:FILE?read=never-all-in+near-all-in --tables k10 --settings wide-t --deals 6000 --seed 1302898 --threads 4 --load map --deal-rows` | 6,000 deals | A6 (all-in equity and actual chips beside) |

Sizes: 60,000 hands a table as every earlier lab table reading (SE about 0.8 a run), and 6,000
deals of wide-T as the manager's decision of 3 Dec for plans pre-registered since. The held-out
tables are in no reading.

## The statistics

For a metric, at rung r, run k of arm a has score s_ak(r) (bb/100 against R for T; LBR6's win
for E). For a variant v:

- **The gap** Δ_v(r) = mean_k s_vk(r) - mean_k s_Ck(r). Its SE and 95% interval come from the
  **pooled two-sample t** on run scores (3 + 3 runs, 4 degrees of freedom; t 2.776), the method
  `EVALUATION.md` chose (5.3). **The guard**, as there: if the variant's run sd is over 1.5 times
  the control's, Welch's t (Satterthwaite df) decides that interval instead, and both are
  reported. With three runs an arm it trips about 31% of the time even at equal training noise
  (the ratio of two sds on 2 df each), widening the interval when it does: the price of not
  assuming that a bigger tree trains as steadily as the control.
- **The change** between two rungs, c_v(r1, r2) = Δ_v(r2) - Δ_v(r1): each run's own change
  s_ak(r2) - s_ak(r1) (paired by deck: the same deals and R at both rungs) is a run score, read
  with the same pooled t.
- **The slope** b_v: each run's least-squares slope of s_ak(r) on log2 r over the rungs from
  256M to the top, a run score in bb/100 a doubling, read with the same pooled t.
- **Training noise**: σ_T for each arm and rung by the method of moments (the spread of the
  three run scores less their mean evaluation variance, truncated at 0), reported only.

Positive Δ on T means the variant does better at the tables; positive Δ on E means LBR6-wide-T
wins more against the variant (more exploitable).

## The reading (fixed), by `analyze.py`, once per rung and once for the top

For each variant on its own:

1. **The gap at each rung** (T): **ahead** if Δ's 95% interval is above 0, **behind** if below 0,
   otherwise **no clear difference**; and **within 2** if the whole interval lies inside -2 to +2
   (the safeguards' 2 bb/100 line).
2. **The trend** (T): c_v(256M, top) and b_v. **Closing** if the interval of c_v(256M, top) is
   above 0, **opening** if below 0, otherwise **no clear change**. c_v(64M, 256M) and every
   one-rung change are reported beside.
3. **The crossover**, read at the top rung (T):
   - **crosses within the ladder**: Δ at the top is ahead;
   - **level at the top**: Δ at the top is within 2;
   - **behind and closing**: Δ at the top is behind and the trend is closing. The projected
     crossing, an extrapolation and never a measurement: N* = top × 2^(-Δ_top / b_v), with a
     range from b_v ± its SE ("none" where b_v - SE ≤ 0);
   - **behind, not closing**: Δ at the top is behind and the trend is not closing (no crossing
     is projected);
   - **can't tell**: anything else (no clear difference and not within 2), with the intervals.
4. **Robustness** (E), at each rung: Δ_E with its 95% interval, flagged if its lower bound is over
   +20 (more exploitable by more than the margin of `EVALUATION.md` and S1b) and noted if its
   upper bound is under -20 (less exploitable by more than it). Reported beside the crossover,
   never folded into it. LBR6's by-size table (preflop, flop, turn, river over fcpa) is reported
   for each arm's mean.
5. **At equal compute** (beside, never a verdict): ρ_v, the variant's seconds an iteration over
   the control's (the mean over stages from 128M on with nothing else running), and Δ at equal
   seconds, Δ_v(r) minus the control's own gain from r to ρ_v·r (its mean curve against R,
   log-linear between rungs, the last step's slope past the top).
6. **The control's own curve** (beside): mean s_C(r) against R at each rung and its gain a
   doubling, with the three runs' spread: the lab's estimate of what more training of the same
   tree buys (the plan's Route 1), now with training noise in it.
7. **Cost** (reported): each arm's iterations a second by stage, peak resident memory in
   training and at an export, checkpoint and strategy file sizes, and each reading's seconds, so
   the full-scale cost can be extrapolated (sizes scale with the information sets: `blueprint
   size` at k200 is reported for each game).

Reported beside, never judged: every run's score at every rung, by table; σ_T by arm and rung;
the per-table gaps; E's all-in equity and actual figures; compare.py's counts of hands that
differ and decisions it could not replay; LBR6's illegal actions (any is an integrity stop).

**Multiplicity.** Each variant's crossover reading rests on two intervals at 95% (the gap at
the top and the trend), so across the two variants four. Nothing is promoted on them; the
chance that one shows a difference by chance alone is under about 10% one-sided, which the
write-up states beside the result.

## Power

Per-run variance = σ_T² + σ_E², σ_E about 0.8 at T (60,000 hands a table against a 64M
reference; Q_re against R read 0.8 to 0.9) and 5.0 at E (6,000 deals, E1b). With three runs an
arm, SE(Δ) = sqrt((σ_T² + σ_E²) × 2/3), interval ± 2.776 SE, and the gap seen with 80% power
(one-sided 2.5%) about (2.776 + 0.941) SE:

| Metric | σ_T | SE(Δ) | 95% interval | Seen with 80% power |
| --- | ---: | ---: | ---: | ---: |
| T | 0 | 0.65 | ± 1.8 | 2.4 |
| T | 1.0 (E1b's point) | 1.05 | ± 2.9 | 3.9 |
| T | 2.0 | 1.76 | ± 4.9 | 6.5 |
| T | 5.5 (E1b's upper end) | 4.55 | ± 12.6 | 16.9 |
| E | 0 | 4.08 | ± 11.3 | 15.2 |
| E | 3.8 (E1b's point) | 5.13 | ± 14.2 | 19.1 |
| E | 14 (E1b's upper end) | 12.1 | ± 33.7 | 45.1 |

So at E1b's training noise the ladder sees a gap of about 4 at the tables, the size of Q_re's
-3.7 at 256M, and tells "within 2" only if the gap is near 0 and the training noise small (σ_T
under about 0.4). If
σ_T at these trees turns out to be 2 or more, the reading says so: at that point a menu's gap of
a few bb/100 is smaller than the difference between two trainings of one menu, which is itself
the answer to "does the menu matter" at lab scale. The trend's per-run changes cancel each run's
lasting training effect, so its SE is likely below the gap's; it is not assumed.

## Written before the run

- **Vre**: on t256's single training, -6.8 at 64M and -3.7 at 256M; its last pace (+1.7 a
  doubling) gives about -2.0 at 512M, -0.3 at 1,024M and +1.4 at 2,048M. The slowing pace (+6.2,
  +5.1, +3.5 a doubling for Q_re against a fixed R) could put the crossing later or nowhere.
- **Vlm**: near level from 256M (-2 to +2): the earlier limp trees at 180M (index layout,
  pruning) read -0.16 ± 0.84 and +1.37 ± 0.84 in limped hands at matched iterations, with the
  hands without a limp about -1.3.
- **The control** gains about +3.7, +1.8 and +0.9 a doubling from 64M (B's 128M and 256M against
  R in t256, halving).
- **σ_T at T** near 1 at 64M, unknown after. **ρ**: Vre about 1.5 (t256: 1.47); Vlm about 1.4.

## Safeguards (`CLAUDE.md`, 1 Dec 2026)

**1. Trade-offs**, each against the question, so a reading can be wrong for these reasons:

| | Trade-off | Cost, how it shows |
| --- | --- | --- |
| t1 | Lab scale: 10 buckets, `six-lean`'s lab spec. The crossover in lab iterations maps to full scale by iterations per information set, an assumption | unknown; the plan applies its transfer factor. Reported, not measured here |
| t2 | Three trainings an arm: a gap under about 4 (at σ_T 1) is not resolved | the intervals say so ("can't tell") |
| t3 | Five rungs a factor 2 to 4 apart: the crossing is located only between rungs, or projected | the projection's range |
| t4 | Equal iterations is the primary match, not equal seconds or dollars | item 5 gives equal seconds beside |
| t5 | Each variant alone: re-raises with limps, and the opens, are untested | none measured; the joint trees don't fit 15 GB |
| t6 | One reference R (64M, one thread) for every rung: comparisons of 1,024M files against it part more often, so σ_E grows with the rung | each run's evaluation SE is reported; the pooled t uses the runs' spread, which includes it |
| t7 | One deal set for E and one deck set for T at every rung: rungs pair by deck, and a rung's reading isn't repeated on fresh deals | the held seeds allow a fresh read if asked |
| t8 | No pruning, dense layout, 4 threads: S1b's spec, not the earlier limp trees' (index, pruning) | the earlier figures are quoted as context only |

None of these saves money: everything is $0.

**2. Free check before paying**: nothing is paid. **3. Coverage**: T meets the seven training
tables' bots, whose sizes are mostly off every arm's menu (74.8% of their actions before the
turn on Mark 3's); E meets wide-T's sizes (opens to 2, 3.5 and 5 big blinds, the min raise, 0.2
to 2 pots, all in) at every street. Held-out tables never. **4. Independent review**: not needed
at $0.

## Containers, order and cost

Each run is a **part**: `part.sh RUN` trains it, reads it at each rung as soon as the rung's
file exists (training waits while it reads, so the speeds stay clean), and trains R first where
it is missing. Any container may run any part; results go to `results/RUN/`.

Estimates (this container: 4 Intel Xeon cores at 2.3 GHz, 15 GB):

| | C | Vre | Vlm |
| --- | ---: | ---: | ---: |
| Training to 1,024M | about 10.5 h (27,000 to 29,000 a second) | about 17 h (about 16,500) | about 16 h (to be measured) |
| Peak memory | 3.4 GB | about 10.7 GB | about 8 GB |
| Readings a rung (T about 66 min, E about 20 min) | 1.5 h | about 1.6 h | about 1.6 h |
| A part to 1,024M (four rungs read), plus R (2.3 h on one core, beside the first stages) | about 16.5 h | about 23.5 h | about 22.5 h |

- **All nine parts, to 1,024M: about 185 container-hours.** On one container, about 8 days; on
  three (one an arm), about 3 days; on nine, about 24 hours, set by Vre.
- **The extension to 2,048M** adds about 145 container-hours (about 20 more hours on nine).
- Order on fewer containers: the a runs first (C_a, Vre_a, Vlm_a), then b, then c. A rung is
  read only when all nine have it, so no partial reading is made.

## Stops and failures

- A training that fails, or peaks past the container's limit, resumes once from its last
  checkpoint (the trainer saves every 15 minutes and at each stage), then is reported. A
  container restart counts as a failure, and the part resumes where it was.
- A reading that fails is played again from its start on its own seed; partial outputs are
  written to temporary files and renamed only when whole, so none is ever used.
- R's checkpoint sha256 differing from `plan.json` stops that container's readings (R is then
  retrained once from scratch; a second difference is reported and the manager decides).
- Any illegal action in LBR6, or a strategy file whose sha256 changed between its training and
  its reading, stops the part.
- Training and readings in a container run one at a time. Two exceptions, recorded: R's one
  thread beside a run's first stages, and C_a's history below. Speeds are read only from stages
  that ran alone (`results/RUN/train.jsonl` marks the others).

## Before this file

- **C_a**: started at 05:23 UTC as "C" (the same spec, seed 1,302,881), trained alone to 128M
  (16M, 32M, 64M, 128M stages at 29,491, 28,077, 28,331 and 27,197 iterations a second).
  - The container was reclaimed at about 07:16 UTC while the session was idle, during the
    256M stage. Resumed at 09:57 from the trainer's checkpoint of 07:12.
  - A speed check of compare.py ran beside it from 10:00 to 10:15, to choose the reference: C_a's
    64M file against B0 and against C_a's own 32M file, 3,000 hands at stations and at mixed,
    seed 7 (SEs of 10 to 17 bb/100; only the seconds were used, above). A one-thread determinism
    check (two 2M trainings of a test spec) ran at the same time.
  - Stopped by SIGTERM at 193,684,643 iterations (the trainer saved) at 10:17, its folder and
    logs renamed to C_a, and restarted at 10:18, beside R. Nothing in its spec changed.
  - Its strategy files at 16M to 128M were written before this file (sha256 in
    `results/C_a/train.jsonl`). Apart from the speed check, none has been played.
- **R**: started at 10:18 UTC, one thread, beside C_a.
- Nothing else was trained. No reading in this file's sense (against R, on its seeds) has been
  made, and no other run's file exists.

## Files

| | |
| --- | --- |
| `PREREG.md` | this file |
| `plan.json` | the seeds, the sha256 of the specs, binaries and k10 tables, R's checkpoint sha256 once trained |
| `specs/` | the ten training specs |
| `setup.sh` | a runner's build and checks |
| `train.sh` | one training, in doublings |
| `part.sh` | one run: training, R, and the readings at each rung |
| `analyze.py` | the reading above, from `results/` |
| `RUNNER.md` | what a runner session does |
| `results/RUN/` | each run's training lines, memory, readings (reduced table files, LBR6 reports and deal rows) |
