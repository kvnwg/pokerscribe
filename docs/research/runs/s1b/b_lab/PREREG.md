# Candidate (b) on the lab R0: S1b.0's yardstick, pre-registered (draft)

3 Dec 2026, S1b - 1 for Manager Fred. ROADMAP 4.2's selection rule: "For (b), the searcher on
the lab R0 against the lab R0 at a lab budget", on the seven training tables and LBR6-wide-T. A
screen, never a promotion (2.3). $0, in a cloud session's container.

**Status: draft.** The files are fixed below. Three items are still open, and each is filled in
this file by a commit before the first judged hand:

1. The searcher's budgets (the S4/S5 worker's timing: fixed iteration counts by street and
   pot type, about 1 s a solve on one container core);
2. the sizes, which follow from the timing pilot by the rule under "Sizes";
3. the full sha256s of the two binaries.

Until then nothing judged runs. Te and the selection rule itself (the family, the transfer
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
| Binaries | `blueprint` from d2afa1b (sha256 `8390a424...`), `search` from 0eb230f (#172, sha256 `ed42c913...`); the full sha256s are open item 3 |

## Arms

- **R**, the lab R0: `blueprint:LAB_R0?read=never-all-in&map=1`.
- **S**, the searcher on it: `search6:LAB_R0?read=never-all-in&leaf=lab_r0.bps.leaf&map=1`
  with the budget options (`iters`, `min`, `multi`, `miters`, `mmin`; open item 1). The work
  caps aren't used. Both are counts, never the clock, so a match repeats exactly (ROADMAP 4.5,
  question 35).

LAB_R0 is the purified file above. Both arms play it on the same machine and binaries.

## Conditions and seeds

Seeds come from `s1b0-b-lab-search`, 1,301,501 to 1,301,520 (`docs/research/seeds.json`, split
from the reservation `roadmap-s1b0-comparisons`).

| Condition | Measure | Size | Seed |
| --- | --- | --- | --- |
| T | `tools/compare.py S --base R`, S and R in the app's seat. Each of the seven training tables (`TUNING_TABLES`) is played on its own decks and the tables are pooled, using the "replayed 6 times" figure with each deck of each table as one unit | N_T hands a table (Sizes) | 1,301,501 + the table's place in `TUNING_TABLES` |
| E | LBR6-wide-T against R and against S on one seed. De = (LBR6 against S) - (LBR6 against R), paired by deal, on all-in equity (A6 reported) | N_E deals | 1,301,511 |
| A, reported | the arena: S at one seat among five R (`search table-match`), plain figure (AIVAT reported) | N_A deals | 1,301,512 |
| Speed, reported | the latency harness (`blueprint latency`; `engine/crates/arena/README.md`, "Latency") on S: p50, p95, p99, worst, fallbacks and deadline violations against the guard the measurement uses | 2,000 deals | 1,301,513 |
| Timing pilot, never pooled | S at each table (120 hands) and LBR6-wide-T against S (20 deals): core-seconds a hand and a deal, solves a deal | as written | 1,301,516 to 1,301,519 |

Seeds 1,301,514, 1,301,515 and 1,301,520 are held for reruns of the pilot only.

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

## Sizes (the rule is fixed now; the numbers follow from the pilot)

From the timing pilot, before any judged hand:

- **N_T**: the same at every table, a multiple of 600. It is the largest whose projected run
  (S and R, all seven tables, `--jobs 4`) takes at most 12 container-hours on 4 cores, and at
  most 60,000 (the lab P check's size).
- **N_E**: a multiple of 100, the largest whose projected LBR6-wide-T against S takes at most
  6 container-hours, and at most 12,000 (the lab P check's).
- **N_A**: a multiple of 50, the largest within 3 container-hours, and at most 20,000.
- **Each condition's MDE** (3.34 SE) and its 2.5 SE are projected from the pilot's sd and
  written here with the sizes. The pilot's hands are never pooled into the result.

If the pilot shows a systematic problem (illegal actions, a fallback share over 1%, a table
where S loses by more than 3 SE at the pilot's size, LBR6's solves a deal far from the worker's
dry run), it stops and goes to the manager before any judged hand.

## Safeguards (CLAUDE.md, 1 Dec 2026)

1. **Trade-offs.**
   - (a) The lab budget, about 1 s a solve against the gate's 10 s limit. The screen measures
     search below its deployment budget, so a gain can be understated: a cost of unknown size,
     leaning against (b), reported with the budgets.
   - (b) The multiway minimum of 4,096 iterations: the same.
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
