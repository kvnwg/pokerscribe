# S1b readiness map (3 Dec 2026, 21:00 UTC)

Worker session S1b - 1 (session_01UoYu8os2waDcRhif69JwNX) for Manager Fred, after the S1a repair
screen on Mark 3 and Kevin's Option A (N plus P into S1b's combination, with seven conditions).
Sources: `ROADMAP.md` 4.1 to 4.3, sections 3, 8 and 9; the state of `main` at 0107730 and of
the open branches. Docs only; $0.

Status words: **done**, **in progress** (another session), **unblocked** (can start now at
$0), **blocked** (with the kind of blocker: technical, a Kevin decision, or administrative).

## S1b.0: the cheap comparisons that choose the first paid run (ROADMAP 4.2)

| Need | Status | Detail |
| --- | --- | --- |
| R0 named and frozen (`runs/roadmap/r0.json`); from 4 Dec, R0-P (`runs/roadmap/r0_minus_p.json`) | **done** (3 Dec); **P off S1b's default** (Kevin, 4 Dec, `AMENDMENT_P_OFF.md`) | R0 = Mark 3 + N (`never-all-in`) + P (purified file, sha256 a78da712...6b3f3 from the screen's `screen-post.json`), Kevin's Option A. **P's place went to Kevin** (4 Dec): BR6 finds Mark 3 purified credibly more exploitable, +254.0 ± 1.2 bb/100 (`br6_mark3/results/`), so K5 refers it. The manager recommended dropping P and keeping N. Kevin dropped P from the default (4 Dec): the anchor is R0-P, Mark 3 + N |
| R0's figure against B0 on the seven training tables (4.1 item 5; the start of S1b.0's projection); from 4 Dec, R0-P's | **done, read once** (4 Dec, Kevin's Mac, `mac_r0p/RESULT.md`): -18.3 ± 2.5 training pooled, -14.9 ± 3.5 held-out (reported only); agrees with 3 Dec (z +0.27, +1.65). A candidate clears the +1.5 bar only with an expected gain over about 19.8, so S1b.0's result goes to Kevin under that rule | R0-P (Mark 3 + N) against B0, `compare.py`, 6,000 hands a table, replayed 6 times, the seven training tables and the four held-out ones, each on its own seed (`s1b0-r0p-b0-mac`, 1,301,546 on); the training tables pooled is the projection's figure, the held-out ones reported only. The same agent on 3 Dec's split (one seed for every table, `diag.py`): -19.4 ± 3.3 training, -23.6 ± 4.0 held-out (`../s0/mac_mark3/RESULT.md`, section 1). About 1 to 1.5 hours of the Mac, `tools/s1b_r0p/r0p.py` |
| A lab R0 (a `six-lean` tree on lab buckets, trained the way S1b trains, with N; P until 4 Dec) | **built** (the S4/S5 worker's 64M file; from 4 Dec it is played unpurified, read with `never-all-in+near-all-in`, `AMENDMENT_NEAR_ALL_IN.md`) | Dense layout with the full average (Kevin's four conditions passed, `full_average/RESULT.md`), **no pruning** (Kevin, 3 Dec), limps per the limp route (pending). About 1.5 container-hours a run at 64M, k10 |
| A lab reference bank in S1b's configuration (case B, `EVALUATION.md`) | **unblocked**, but the owner is S0 - 2 (#162) | E1's bank trains **with** pruning at -3M; S1b trains without, so for S1b.0 its training sd is an assumption (#162, item 2). A no-pruning bank: $0, about 10 container-hours |
| Candidate (a), repaired lean retrained with limps | **in progress** (Limps - 2, $0) | Full limps are off for the next major run (Kevin, 3 Dec). (a) becomes "the approximate limp route", whatever Limps - 2 recommends. Stage 1 due about 01:00 to 02:00 UTC 4 Dec; Stage 2 waits for approval. Treated here as a pending input |
| Candidate (b), repaired lean plus search | **pre-registered again on the lab R0 without P** (4 Dec, `b_lab/PREREG_N.md`; leaf tables built; both arms read with `near-all-in` from Amendment 3; built from 4add526, the equivalence check passed, the registered pilot stopped nothing, N_T 10,800 and N_A 8,100 fixed; the judged runs at $0 in the worker's container, about 53 container-hours). The purified-file yardstick (`b_lab/PREREG.md`) is closed | Merged: S2's leaf tables (#91), S3c (#100), S3d (#105), S3f (#122), S4 `search6` (#168), S5 its seat (#170), S4b multiway rounds (#171). The lab R0 and its leaf tables are built (the S4/S5 worker, $0). The yardstick: `b_lab/PREREG.md`, its budgets fixed from the worker's calibration. The census fixes (b)'s cost: `search census` built, Mark 3's a brief for Kevin's Mac (`b_lab/CENSUS_MAC.md`, minutes, $0) |
| Candidate (c), more bet sizes | **(i) done on Mark 3** (turns and rivers, and before the turn, 4 Dec); **(ii) not run** | (i) The menu error on a lab stand-in: done (#138; turns and rivers about 0.04 bb/100; the exposure is before the turn, off-menu opens and re-raises). On Mark 3 (4 Dec, one cloud job, $2.56, `menu_mark3/results/`): 0.121 ± 0.027 bb/100 weighted, on its tree; LBR6-wide-T +320.3 ± 17.5 against fcpa6's 42 and BR6's 5, so the exposure is where opponents' sizes leave its tree. Before the turn (`s1b-menu-wide-sizes.md`, `s1b-menu-tally.md`): wide-T's sizes gain 126.3 bb/100 over fcpa, 88.9 (70%) before the flop; the rule's candidates are re-raises of about 2 pots, 1.1 pots and the minimum, opens to 5bb and 2bb, and six flop sizes (13.6); turn and river min bets 15.2 are translation, (b)'s channel. Next: the same table on the lab R0 from (b)'s E against R, then two lab checks of preflop translation (preflop search on; the preflop candidates on the tree). (ii) Lab runs at equal compute with the extra sizes: not run; the sizes are chosen on the training set only |
| Candidate (d), better card abstraction | **(i) done on Mark 3: 0.259 ± 0.064 bb/100, under 1, so (d) ranks on its prior; (ii) not built** (the reading fixed before the run, `menu_mark3/results/`) | (i) The card-bucket error at the decision: `bank buckets` (3 Dec), read from the menu error's solved spots with no solve of its own, so it runs on Mark 3 in seconds after (c)'s menu step (`menu_mark3/README.md`; its reading, under 1 bb/100 weighted or not, is written into the job before any data); checked on the lab file's dry-run spots (28 buckets, the recorded play alike inside every one). (ii) Lab runs with multiway-aware buckets: not built; proposed only if (i) comes out over 1 bb/100 |
| The selection rule's per-candidate pre-registration (statistic, transfer factor 0.5, cost model, BH at q = 0.10) | **blocked, Kevin decision** for the rule itself (section 13, item 23); each candidate's text is unblocked once its lab arm exists | |

## S1b: the first paid run (ROADMAP 4.3, the gates table's S1b rows)

| Need | Status | Detail |
| --- | --- | --- |
| The winner of S1b.0 | blocked on S1b.0 (above) | |
| Free check, part 1: the training smoke test (section 8) | **done (built)**; its blanks wait | `tools/smoke_test.py`, `runs/s0/smoke/`. Blanks: pruning **none** (decided 3 Dec); layout **dense, full average** (conditions passed); limps **pending** (Limps - 2, then Kevin); the menu **pending** (the winner) |
| Free check, part 2: the lab blueprint against the current best | **blocked, technical** (not built; it needs the limp route and the winner) | Seeds `s1b-free-check` registered |
| Calibration, the full run's cap | Kevin decision (after the free check) | Proposed calibration cap $10 (ROADMAP 4.3) |
| Gate: B0 arena and the held-out tables | **done (tools)** | `tools/b0_arena.py`, `tools/compare.py`. Speed with a 59 to 88 GB mapped file in 16 processes not measured |
| Gate: equilibrium board among five Mark 3 | **done (tools)** | `blueprint table-match` |
| Gate: exploiter condition | **partly blocked** | Exploiters that exist and work today: **LBR6 fcpa6** (run on Mark 3 on the Mac: +42.0 ± 2.9 bb/100 at 20,000 deals, 774 hands a second a thread); **LBR6-wide-T** (on Mark 3 in the screen: +344.1 ± 3.5 at 50,000 deals); **BR6** (blueprints only, inside their own game; Mark 3 6.1 bb/100 in Phase 8; 25 GB). **LBR6-wide-H**: built, never run by design (only its grid test). **ABR6**: not built (S0-later; trade-off T22). **Te** needs the pilot (2.2): not run on Mark 3; most of its numbers can be read from the Mac's fcpa6 run and the screen's wide-T deal rows (pending the write-up). Te and the anchor (question 32) are Kevin's |
| Gate: leave-one-out of N and P (2.9) | **done (tools)**; amended for Kevin's conditions (`AMENDMENT.md`); P's not run (Amendment 2); N's leaves N and `near-all-in` out together (Amendment 3) | `compare.py`, `lbr6`, `table-match` |
| AIVAT deciding | not available for S1b's agents | Read rules, a purified file and a new menu are outside the validated configurations: the plain figure decides (T21) unless a validation is run first |
| Reported: fresh development tables (F1's bots, new parameters) | **unblocked** build, not started | |
| Reported: rake K1 in the bindings' `run_match` and `tools/b0_arena.py` | **built** (3 Dec) | `run_match(..., rake="5,3,nfnd")` and `b0_arena.py --rake 5,3,nfnd`: the arena's raked match, results net of the rake, pooled parts at one rake. The agents play as built (unraked files at any table; the searchers search unraked), the reading of T28 (measured, not trained) |
| Sealed final set (2.6) | not built | A fresh session Kevin or Fred starts; `SEALED_LOG.md` doesn't exist yet |
| Safeguard 4, independent review of S1b's plan (over $10) | after the plan exists | |
| Budget | Kevin decision | S1b's central estimate ($67 for (a), $89 for (c)) and the counted items pass the $100 (ROADMAP section 12) |

## Unblocked now at $0, in the order proposed

1. **P against every available exploiter at lab scale** (Kevin's conditions 1 to 3 before S1b's
   design is fixed): a lab `six-lean` file trained the S1b way, purified, read by BR6, LBR6
   fcpa6 and LBR6-wide-T, with N and NP, plus the seven training tables and the arena. BR6 and
   fcpa6 have never read P; purification raising BR6 is IDEAS.md A5's concern. This session,
   pre-registered first.
2. **The exploiter pilot's numbers from data already taken**: fcpa6's per-deal sd on Mark 3 (the
   Mac's rows), wide-T's paired and unpaired sds on Mark 3 and its arms (the screen's rows, when
   the write-up lands), giving SE(Δe) at two or three sizes and a proposed Te with its
   false-fail rate, for Kevin. This session.
3. **`r0.json`** from the screen's records: done (3 Dec).
4. **A no-pruning lab bank** for S1b.0's case-B comparisons: S0 - 2's bank. Pre-registered and
   running (E1b, #169).
5. **Builds**, each a session: rake K1 in the bindings; fresh development tables. S4
   (`search6`, two-player search with R0's read rules) is on main (#168), S5 (`search6` by name
   in table-match, lbr6 and the bindings) too (#170); the bucket-error tool for (d) is built
   (3 Dec).
6. **Mark 3's menu error** (about 260 spots, about 110 core-hours) for (c), with (d)(i): one
   cloud job in shards, planned for the manager (`menu_mark3/README.md`, `LAUNCH.md`; about
   2.4 h, $3.6, cap $4.80), after BR6 on Mark 3 (the vCPU quota). `menu_mark3/MAC.md` is the
   fallback, and finishes a run the cap stopped (3 Dec).

## Pending inputs from other sessions

- Limps - 2: the limp route (Stage 1 tonight).
- The repair screen's LBR6 deal rows: they stay in the bucket (its write-up, #166, "Changed
  after the run"), so the pilot keeps its estimates from the SEs until they come with Kevin's
  files (`pilot/README.md`, "When the screen's files land"). The write-up's results and the
  purified file's sha256 are in (`r0.json`).
- #162 (S0 - 2, merged): Kevin's three E1 items.

## Seed registry clash, found while mapping

`claude/limps-approx` (Limps - 2, unmerged) registers `s1a-limps-approx` as 1,301,201 to
1,301,300; `main` already holds `s1a-repair-screen-free-check` as 1,301,201 to 1,301,240 (#163).
`tools/seeds.py check` should refuse it at merge. Resolved: the limps' allocation on main is
`s1a-limp-alternatives`, 1,301,701 to 1,301,780.
