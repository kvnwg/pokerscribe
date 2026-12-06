# P against every available exploiter, at lab scale (pre-registered 3 Dec 2026)

**Ran 3 to 4 Dec 2026: results in `results/README.md`.** By then Kevin had taken P off S1b's
default (`../AMENDMENT_P_OFF.md`, on the branch of PR #190).

Worker session S1b - 1, for Manager Fred. $0, this container (4 cores, 15 GB). Kevin's
conditions 1 to 3 on P (`../AMENDMENT.md`) at lab scale, before S1b's design is fixed: BR6 and
LBR6 fcpa6 have never read purification, and IDEAS.md A5's concern is that a purified strategy
is easier to exploit. **A free check, never a verdict on P**: P's place is decided at S1b by
the amendment's section 6, on S1b's own file. Written and committed before any reading below
ran; the lab file's training (`train.sh`) started first (training reads nothing about P).

## The file

`spec.json`: S1b's training configuration at lab scale. `six-lean`, six players, 100 big
blinds, k10 tables (built here; checksums dcea9e9f1c2c1500, b472b71710cced64, 2e5a07f7749f10bd,
the same as E1's bank), the cloud trainer's settings scaled by 1/16 (as E1's bank and the
full-average check), the dense layout with the full average (Kevin's four conditions passed,
`runs/phase8b/s1a/full_average/RESULT.md`), **no pruning** (Kevin, 3 Dec 2026), training seed
1, 64M iterations on 4 threads. Limps as the menu has them today (the limp route is pending,
Limps - 2). Binaries' sha256 in `results/binaries_sha256.txt` (commit 67c9ddf).

## The agents

| Name | File and read rule |
| --- | --- |
| B | the lab file as trained |
| N | B with `read=never-all-in` |
| P | `blueprint post-process --how purify` of B (its sha256 recorded) |
| NP | P with `read=never-all-in` |

## What runs (seeds: `s1b-p-lab-check`, 1,302,601 to 1,302,650)

| Reading | Command, size | Seed |
| --- | --- | --- |
| BR6 on B and on P (N is a read rule BR6 never meets) | `blueprint respond`, 256M iterations, 4 threads, valued on 1M hands | response 1,302,601; valuation 1,302,602 (the same for both files) |
| LBR6 fcpa6 on B, N, P, NP | `lbr6 --settings fcpa6`, 100,000 deals each, 4 threads, `--deal-rows` | 1,302,611 (one seed: the four readings pair by deal) |
| LBR6-wide-T on B, N, P, NP | `lbr6 --settings wide-t`, 12,000 deals each, 4 threads, `--deal-rows` | 1,302,612 |
| Tables, P on its own | `tools/compare.py` P against base B, each of the seven training tables, 60,000 hands a table, 4 workers | 1,302,621 + the table's place in `TUNING_TABLES` |
| Tables, leave-one-out of P | `tools/compare.py` NP against base N, as above | 1,302,631 + the table's place |
| Arena | `blueprint table-match`: P at one seat among five B; NP at one seat among five N; 400,000 deals each, plain figure | 1,302,641 |

## The figures

For an exploiter e, **R_e(P)** = what e wins against B minus against P (P on its own), and
**R_e(P | N)** = against N minus against NP (the leave-one-out); positive when P makes the agent
harder to exploit. LBR6 figures are paired by deal on all-in equity (A6 beside). BR6's
difference has SE √(SE_B² + SE_P²) (the responses are trained apart). Tables: the arm minus its
base, "replayed 6 times", each table on its own decks, pooled with each deck of each table one
unit, and table by table. Arena: the arm's win rate at one seat.

## What is flagged (declared before any reading)

None of these decides anything; each flag goes to Fred and, through him, to Kevin, before S1b's
gate is pre-registered.

| Flag | When |
| --- | --- |
| F1, BR6 rises with P | BR6(P) - BR6(B) ≥ 2.5 SE: P is easier to exploit inside its own game (A5's concern) |
| F2, fcpa6 rises with P | R_fcpa6(P) ≤ -2.5 SE, or R_fcpa6(P \| N) ≤ -2.5 SE |
| F3, wide-T rises with P | R_wideT(P) ≤ -2.5 SE, or R_wideT(P \| N) ≤ -2.5 SE (the opposite of the screen on Mark 3) |
| F4, the arena | P or NP fails the no-worse bar: x - 2.5 SE ≤ -2.0 |
| F5, per-table triggers | every table whose 95% lower bound is under -2 (amendment, section 5), listed with the false-alarm rate at its SE; at about 2 a table most fire on noise, so they are listed, not investigated |
| F6, integrity | any illegal action, any unexplained LBR6 action, LBR6's deal rows not giving its report's figure |

**A rehearsal of the amendment's rule** (section 6, first stage, K1 to K4) is also read on the
leave-one-out figures: one run only, lab scale, wide-T at 12,000 deals (so K1's power is low),
the arena among five N. Reported as what the rule would have said here, never as P's verdict.

## Known limits

- The lab file is far more exploitable than Mark 3 (lab BR6 about 4 to 5 bb/100 at 64M with
  pruning; Mark 3 6.1 at k200 and 1,024M), and P moved single lab tables both ways in the
  screen's free check (stations +60.3 ± 23.8, fish247 -32.2 ± 10.5). Transfer to S1b's file is
  not known; the readings show direction and size at lab scale only.
- One training run (σ_T: E1 found BR6's and fcpa6's training sd about 0 to 1 at this scale, so
  a paired comparison of P against B on one file is little affected).
- 12,000 wide-T deals: SE(R_wideT) about 5 to 10 (the free check's pairing, 0.47 to 0.88).

## Files

- `spec.json`, `train.sh`: the file. `run.sh`: the readings, in the order above. Added after
  this pre-registration was committed, with no change to what runs: each command was dry-run
  at a tiny size on the 16M stage file first (nothing kept), and `reduce_tables.py` keeps each
  deck's sum of compare.py's "replayed 6 times" values (the full saves stay in scratch).
- `results/`: the trainer's lines and memory, every reading's report and deal rows (big files
  stay in the scratch directory), `summary.txt` from `summarize.py`.
