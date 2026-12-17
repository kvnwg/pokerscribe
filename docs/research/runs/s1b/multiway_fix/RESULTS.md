# The multiway fix's check: results (17 Dec 2026, $0)

Read once, by `analyze.py`, after every run of the check had finished
(`results/check.json`). Pre-registration: `PREREG.md`, committed before any run. Design:
`DESIGN.md`. Every figure is agent 1's all-in-equity score (`main`) in bb/100, each deal's mean
over its 6 hands; a difference is paired deal by deal on the same cards and pooled over the
three seeds (3,000 deals); SE is the sample standard deviation over the square root of 3,000.

## Verdict: the fix passes on V128

| Condition | Figure | Result | Bar | |
| --- | --- | --- | --- | --- |
| R0, S's loss shows on this base | S minus B | -24.0 ± 7.4, z -3.24 | z ≤ -2 | holds |
| F1, S_fix doesn't lose to the base | S_fix minus B | +10.5 ± 6.5, z +1.62 | mean ≥ -10 and z > -2 | passes |
| F2, S_fix loses clearly less than S | S_fix minus S | +34.5 ± 5.5, z +6.29 | z ≥ +2 | passes |
| F3, S_fix doesn't lose to S_off | S_fix minus S_off | +0.5 ± 3.9, z +0.12 | z > -2 | passes |
| M1, the rows S_fix plays are trained | S_fix's multiway decisions | 2,976 of 2,992 (99.5%) asked rows with 10 or more updates | more than half | passes |
| Legality | all 15 runs | no illegal action; every run complete; stderr empty | | passes |

R0 reproduces the diagnostic's loss on this base (D3: about -25 against Vlm 1,024M; here -24.0
against V128), so the check is informative, and the fix removes that loss. F2 holds on each seed
alone: +22.4 (z 2.62), +46.2 (z 4.44), +34.7 (z 3.69).

## What it does not show

- **No gain from searching multiway pots.** S_fix minus S_off is +0.5 ± 3.9 (95% interval about
  -7 to +8): with the fix, the multiway search plays as well as the blueprint in multiway pots,
  not measurably better. S_off (`multi=off`) is about 8% cheaper in wall time and about 0.3 GB
  smaller. This check had no bar for a gain and can't see one under about 10 bb/100.
- **No claim of strength.** S_fix minus B (+10.5 ± 6.5) and S_off minus B (+10.0 ± 5.5) are
  under 2 SE; this design detects effects of 15 to 20 bb/100 (PREREG.md, section 6). Nothing is
  adopted: any promotion meets the 2.5 SE rule on its own pre-registration.
- **Other bases and opponents.** Only V128 (Vlm's spec trained here to 128M; the 1,024M file
  can't be read in this container), and only copies of the base, which share its menu. The
  seven tuning tables, bets off the menu and LBR6 are not in this check (coverage, PREREG.md
  section 6).

## Reported without a bar (PREREG.md, section 7)

Paired differences (3,000 deals):

| Difference | Mean ± SE | z |
| --- | --- | --- |
| S_off minus B | +10.0 ± 5.5 | +1.83 |
| S_focus minus B | +1.2 ± 6.8 | +0.17 |
| S_focus minus S | +25.2 ± 5.4 | +4.66 |
| S_fix minus S_focus (what the bucket keys add) | +9.3 ± 4.7 | +1.98 |

`mfocus=on` alone removes most of S's loss; the bucket keys add about 9 bb/100 more (z just
under 2, no bar).

Each arm alone among five copies of V128 (not paired; the deal's luck is in these):

| Arm | Mean ± SE | Seed 1,303,601 | Seed 1,303,602 | Seed 1,303,603 |
| --- | --- | --- | --- | --- |
| B | +5.9 ± 5.0 | -3.1 | +5.6 | +15.3 |
| S_fix | +16.4 ± 6.1 | +9.1 | +12.9 | +27.3 |
| S | -18.1 ± 7.2 | -13.3 | -33.4 | -7.5 |
| S_off | +15.9 ± 5.7 | +8.8 | +4.6 | +34.4 |
| S_focus | +7.1 ± 6.7 | +3.4 | +3.2 | +14.7 |

Counts, the three seeds summed:

| Arm | Decisions | Searched | Multiway | Unmet | Past leaf | Pruned | Fallback | Solves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S_fix | 30,034 | 11,216 | 2,992 | 0 | 19 | 6 | 0 | 8,953 |
| S | 29,549 | 10,595 | 1,949 | 67 | 87 | 7 | 0 | 8,795 |
| S_focus | 29,566 | 10,754 | 2,555 | 0 | 10 | 9 | 0 | 8,630 |
| S_off | 30,340 | 8,568 | 0 | 0 | 0 | 6 | 0 | 6,991 |

No run had an unsolved, work-capped or clock-stopped decision.

Regret updates of the row asked at each multiway decision (played and unmet):

| Arm | 0 | 1 to 2 | 3 to 9 | 10 to 49 | 50 or more |
| --- | --- | --- | --- | --- | --- |
| S_fix | 0 | 4 | 12 | 158 | 2,818 |
| S_focus | 0 | 0 | 6 | 82 | 2,467 |
| S | 413 | 527 | 502 | 463 | 111 |

S's median falls in the 3 to 9 class (the diagnostic's D6: a median of 3), and 20% of its rows
had never been updated; S_fix's median is in the 50 or more class.

Wall time and memory (4 threads, 1,000 deals a run):

| Arm | Seconds a run (mean of 3) | Against S | Peak resident |
| --- | --- | --- | --- |
| B | 7 | | |
| S_off | 2,245 | -17% | 3.9 GB |
| S_fix | 2,442 | -10% | 4.1 to 4.2 GB |
| S_focus | 2,590 | -4% | 4.5 to 4.7 GB |
| S | 2,700 | | 4.7 to 4.8 GB |

The design expected S_fix to take 6 to 8% more than S (one more traversal an iteration); it
took 10% less. The cause was not investigated: S_fix plays different hands from S (more
multiway decisions, fewer unmet and past-leaf ones) and its tables are smaller with bucket keys.
Per-decision percentiles (p50, p95, p99, worst case) were not measured: the check's
pre-registration asked only for wall time, and the latency harness (`arena`, "Latency") wasn't
run. They are owed before S_fix becomes an engine version.

## How the runs went

- Order as pre-registered: B, S_fix, S, S_off on each seed, then S_focus on the three.
  `results/check/runs.jsonl` has every start and end.
- **One interruption.** The container restarted at about 00:10 UTC on 17 Dec, during S_off's
  run on 1,303,601 (started 23:37), which left empty files. It was not an error of the run. It
  was started again from the beginning with the same command at 00:11 (logged in `runs.jsonl`)
  after the binary's, V128's and the leaf tables' sha256s were checked against
  `results/files.json`. A match is deterministic on any number of threads, so this is the same
  run. No run was repeated for any other reason; no run stopped on an error.
- Total: about 8.9 hours of wall time in this container (including the 34 minutes lost to the
  restart), $0.

## Files

- `results/check.json`: `analyze.py`'s output (every figure above, by seed too).
- `results/check/`: each run's report and line, `runs.jsonl`, the rows in `rows.tar.xz`
  (sha256s in `rows.sha256`).
- `results/files.json`: the binary, V128, its leaf tables and the k10 tables, by sha256.
- `results/base/`: V128's training script and lines. `results/smoke/`: the smoke run.

## What this leaves (recommendations, for the manager and Kevin)

1. The fix does what it was built for: the multiway search stops losing to its base, on a base
   where the loss reproduces. Before S_fix is the searcher of any paid run, it passes S1b's free
   check item (v) (the seven tuning tables, bets off the menu, its counts) on that run's base,
   LBR6's cost against it is put to the manager (`DESIGN.md`, section 4), and its decision
   speed is measured with the latency harness.
2. On this evidence, searching multiway pots (S_fix) and playing the blueprint in them (S_off)
   are level. Which one Route L's searcher uses is the manager's and Kevin's call; S_off is
   cheaper, and S_fix keeps the option of a gain that this sample can't see.
3. The 1,024M Vlm base: the same check can run where that file is readable, on the held seeds
   (1,303,606 to 1,303,610) under a new pre-registration.
