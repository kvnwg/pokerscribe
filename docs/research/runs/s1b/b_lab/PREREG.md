# Candidate (b) on the lab R0: S1b.0's yardstick, pre-registered

3 Dec 2026, S1b - 1 for Manager Fred. ROADMAP 4.2's selection rule: "For (b), the searcher on
the lab R0 against the lab R0 at a lab budget", on the seven training tables and LBR6-wide-T. A
screen, never a promotion (2.3). $0, in the S4/S5 worker's container, where the files are.

**Status.** The files, the binaries, the searcher's budgets and N_E are fixed below (the S4/S5
worker's go, 3 Dec 2026, 23:33 UTC). N_T and N_A follow from the timing pilot by the rule under
"Sizes", and are written here by a commit before the first judged hand. Until then nothing
judged runs. Te and the selection rule itself (the family, the transfer
factor, the cost model) are Kevin's (section 13, item 23; 2.2). Until he fixes them, (b)'s
figures are reported and rank nothing.

## Files (fixed)

| | |
| --- | --- |
| Spec | `../p_lab/spec.json`, sha256 `3c1c7ddbae81f549a9707dc1be5caba3fecf91fcda8b36f5d5298b3ce7dfb5b7`: `six-lean`, 100bb, k10, no pruning, dense layout with the full average, 4 threads, training seed 1 |
| Training | stages at 16M, 32M and 64M; 3,623 s, 22,224 iterations a second with nothing else running. With 4 threads it isn't bit-reproducible, so this copy is the lab R0 by its sha256 |
| 64M file | `f9d4ea259856353bc10b254fc781417da528253e4f5650e8f47ed2ff5f3dc97b` |
| **Lab R0**: the 64M file purified (`blueprint post-process --how purify`; 8.0M of the 11.9M visited information sets changed, mean move 0.23), played with `read=never-all-in` | `bafa2857598cf346826d237c7aefa4a036674a2c1cd26dfdd0a1ce99db4b8afc` |
| Leaf tables, `lab_r0.bps.leaf` (`search leaf --lanes 16 --deals 20000` from the purified file; 180 s, 295 MB) | `d6f783b08f1d4c451791b92caacb67a49027b968e7fb7c569a2c9813f260c27b` |
| `blueprint` binary | from d2afa1b (S5's head, merged as #170): `8390a4243999842b47f4d2bcc51f3b8b1946796b84222950a8f17f83f3aaaf42` |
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

## Sizes (the rule is fixed now; N_E fixed, N_T and N_A from the pilot)

**N_E = 12,000 deals, fixed.** The worker's timing run of LBR6-wide-T against S (`search lbr6
--settings wide-t --players 6 --deals 30 --seed 902 --threads 1`, seed outside the range, never
pooled) gave:
- 4.8 s a deal on one thread (1.24 hands a second);
- 20.7 solves a deal, and 38.5 searcher decisions a deal, of which 4.47 were searched;
- 15 multiway decisions, `past_leaf` 0.61% of decisions, no fallback, unsolved, work-capped
  or clock-stopped decision.
At 12,000 deals the run against S projects to about 16 thread-hours, about 4.0 container-hours
on 4 threads, inside the 6 hours. The cap of 12,000 binds.

From the timing pilot, before any judged hand:

- **N_T**: the same at every table, a multiple of 600. It is the largest whose projected run
  (S and R, all seven tables, `--jobs 4`) takes at most 12 container-hours on 4 cores, and at
  most 60,000 (the lab P check's size).
- **N_A**: a multiple of 50, the largest within 3 container-hours, and at most 20,000.
- **Each condition's MDE** (3.34 SE) and its 2.5 SE are projected from the pilot's sd and
  written here with the sizes. The pilot's hands are never pooled into the result.

If the pilot shows a systematic problem (illegal actions, a fallback share over 1%, a table
where S loses by more than 3 SE at the pilot's size, LBR6's solves a deal outside 10 to 40 against the
worker's 20.7), it stops and goes to the manager before any judged hand.

## Safeguards (CLAUDE.md, 1 Dec 2026)

1. **Trade-offs.**
   - (a) The budgets: pots of two at the gate's settings (not cut, above). Multiway pots are
     at about 1 s a solve, against the 5 s of ROADMAP 4.5's proposed gate budget, which can
     understate a multiway gain. The cost is unknown and leans against (b). On this file
     multiway decisions are rare (the census: 0.039 a seat-hand after the flop). It is
     reported with the budgets.
   - (b) The multiway turn's count is scaled from 6 decisions, and the river's is the minimum,
     unmeasured. They are rare on this file (0.053 and 0.021 multiway decisions a hand).
   - (c) The sizes: each MDE is reported, and an effect under it can be missed.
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
