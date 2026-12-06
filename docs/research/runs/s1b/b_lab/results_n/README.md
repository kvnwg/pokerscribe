# (b) on lab_n: the judged runs, merged and read once (6 Dec 2026)

The S4/S5 worker for Manager Fred, as `../PREREG_N.md` fixed it: candidate (b), the searcher S on
the lab R0 without P (`lab_n.bps`, read with `never-all-in+near-all-in`), against that blueprint R.
The shards were played in the worker's container ($0) and on three cloud runs
(`../cloud/CLOUD.md`), merged with `tools/shards.py` from 4add526 (`merge.sh`) once every shard of
every condition was done, and read once, on 6 Dec 2026 at about 01:57 UTC. The figures below come
from `summary.py` (`summary.json`). bb/100 throughout, ± one standard error.

**Status: the reading is reported and ranks nothing.** Te and the selection rule (the family, the
transfer factor, the cost model) are Kevin's (ROADMAP 2.2, section 13, item 23), and he hasn't
fixed them. It is a screen, never a promotion (ROADMAP 2.3).

## The reading (`../PREREG.md`, "Reading", items 1 to 7)

| | Figure | z | Guard | Holds |
| --- | --- | --- | --- | --- |
| **T**, S minus R at the seven training tables, pooled, "replayed 6 times", each deck of each table one unit | **x_T = +13.44 ± 2.14** (75,600 hands) | +6.28 | x_T + 1.96 SE_T = +17.63 ≥ 0 | yes |
| **E**, LBR6-wide-T against S minus against R, paired by deal, all-in equity | **De = -170.37 ± 7.15** (12,000 deals) | -23.84 | De + 1.96 SE_E = -156.36 < Te = 20 (provisional) | yes |

1. **The p values**: p_T = 1 - Φ(6.28) = 1.7 × 10^-10 and p_E = Φ(-23.84), under 10^-100. Both
   point to a gain (x_T > 0, De < 0). They join S1b.0's Benjamini-Hochberg family at q = 0.10
   once Kevin fixes the rule; until then they are written down here and read by no rule.
2. **Both guards hold**: no loss at the tables, and S is much less exploitable by LBR6-wide-T
   than R, not more.
3. **The lab gain** the rule would multiply by its transfer factor is x_T, +13.44 bb/100.
4. **The bank's EV loss**: not built. `bank check --agent` takes LBR6's names and `search6:` isn't
   one of them; seating the searcher in the bank was never built, so the yardstick stands without
   it, as `PREREG.md` allows.
5. **Reported, never judged**: each table, the arena, AIVAT, A6, decision speed, the searcher's
   counts and LBR6's questions and solves a deal (below).
6. **Nothing is measured again.** This is the screen's figure on one training, never (b)'s gain.
7. **What it answers**: case A of `EVALUATION.md` for these files (a play-time component on one
   training). Whether search helps another training of the spec as much is the transfer
   factor's question (LBR6-wide-T's σ_T between trainings is about 13).

## T: the tables

`compare.py S --base R`, 10,800 hands a table (20 shards of 540), each table on its own seed
(1,301,526 + its place in `TUNING_TABLES`). S minus R:

| Table | Replayed 6 times | z | Raw replays | Hands that differ | Rust decisions | CPU (S and R) |
| --- | --- | --- | --- | --- | --- | --- |
| mixed | +15.84 ± 5.17 | +3.06 | +14.88 ± 5.50 | 1,061 | 32,251 | 22,521 s |
| stations | +35.99 ± 10.91 | +3.30 | +32.44 ± 12.62 | 2,143 | 39,244 | 38,395 s |
| nits | +4.95 ± 2.48 | +1.99 | +4.93 ± 2.49 | 830 | 27,473 | 25,730 s |
| tags | +5.00 ± 2.59 | +1.93 | +5.58 ± 2.48 | 879 | 29,352 | 24,467 s |
| lags | +12.03 ± 4.13 | +2.91 | +10.79 ± 4.19 | 860 | 30,703 | 19,177 s |
| maniacs | +15.12 ± 5.85 | +2.58 | +12.73 ± 6.06 | 624 | 28,905 | 7,085 s |
| fish247 | +5.13 ± 3.81 | +1.35 | +4.94 ± 3.98 | 2,122 | 38,725 | 47,603 s |
| **All** | **+13.44 ± 2.14** | **+6.28** | | 8,519 | 226,653 | 51.4 hours |

- S gains at every table. Beside the pooled figure: the plain difference +6.48 ± 4.13 and the
  luck-adjusted one +12.76 ± 3.53.
- SE_T is 2.14 against the 2.01 projected from the registered pilot (MDE 7.2 at 3.34 SE).
- The Rust strategy replayed every decision (no unreplayable decision at any table).
- compare.py's checks label R's line only, as in both pilots: 440 jams 100bb deep before the flop
  (stations 145, maniacs 131, fish247 49, lags 48, mixed 43, tags 15, nits 9) and one fold of AA
  before the flop (maniacs). S's list is empty.

## E: LBR6-wide-T

On seed 1,301,536, 12,000 deals of 6 hands, the same deals for both arms (against R: 2 shards of
6,000; against S: 100 of 120).

| | Against R | Against S | S minus R, by deal |
| --- | --- | --- | --- |
| All-in equity | +295.42 ± 6.74 | +125.05 ± 7.53 | **-170.37 ± 7.15** |
| A6 | +288.15 ± 5.34 | +123.75 ± 6.51 | -164.39 ± 6.27 |
| Actual chips | +300.61 ± 7.73 | +122.91 ± 8.82 | -177.70 ± 7.93 |
| A6 minus all-in equity | -7.27 ± 3.83 (7,098 hands averaged) | -1.29 ± 3.40 (5,141) | |

- SE_E is 7.15, inside the 5.2 to 7.6 projected. Against S alone the spread a deal is about 825
  bb/100, against the pilot's 593.
- **LBR6's questions** (its decisions, by the opponents still in): 151,020 against R (12.59 a
  deal) and 147,753 against S (12.31); by 1 to 5 opponents, 85,525 / 20,538 / 15,922 / 14,795 /
  14,240 against R and 82,480 / 20,343 / 15,905 / 14,785 / 14,240 against S.
- **The searcher's counts** against LBR6: 488,447 decisions, 72,451 searched (14.8%), 5,078
  multiway, 351,742 solves (**29.31 a deal**, inside the pilot's 10 to 40), `past_leaf` 2,783
  (0.57% of decisions, 0.99% in the pilot), `unmet` 59, pruned 71; no fallback, work-capped,
  clock-stopped or unsolved decision. The blueprint's off-tree share: 0.045%.
- No illegal action by LBR6 or the opponents, in either arm.
- For scale only (never pooled): on the purified file, closed with `PREREG.md`, E against R was
  +321.1 ± 6.4.

## A, reported: the arena

`search table-match`: S at one seat among five R, seed 1,301,537, 8,100 deals (20 shards of
405), 48,600 hands for S.

- **Plain (all-in equity): +0.07 ± 3.67** (z +0.02). Real chips -1.18 ± 4.74, AIVAT +1.55 ± 2.82;
  plain play's SE 5.68.
- The spread is wider than the pilot's: about 330 bb/100 a deal (AIVAT 254), against 196 (163),
  so the SE is 3.67 against the 2.18 projected (MDE about 12 instead of 7.3).
- The searcher's counts: 69,313 decisions, 18,970 searched (27.4%), 1,256 multiway, 15,771
  solves (1.95 a deal), `past_leaf` 53, `unmet` 25, pruned 9; no fallback, work-capped,
  clock-stopped or unsolved decision. No illegal action by any seat.

## Speed, reported

`search table-latency`, the container alone (4 Dec 2026, 04:20 to 04:52 UTC; load 1.23 at the
start, no other process over 5% CPU), one thread, 300 deals recorded by six R seats on seed
1,301,538: 800 decisions. Guard 59 s (deadline 60 s, margin 1 s), the clock guard off. Init 5.9 s,
peak resident memory 1.99 GB.

| Decisions | n | p50 | p95 | p99 | Worst |
| --- | --- | --- | --- | --- | --- |
| All | 800 | 319 ms | 13.8 s | 25.2 s | 42.4 s |
| Flop | 394 | 329 ms | 3.0 s | 3.6 s | 4.5 s |
| Turn | 261 | 2.9 s | 21.9 s | 39.9 s | 42.4 s |
| River | 145 | 13 ms | 138 ms | 215 ms | 251 ms |
| Pots of two | 760 | 294 ms | 14.2 s | 26.0 s | 42.4 s |
| Multiway | 40 | 1.05 s | 1.38 s | 1.45 s | 1.45 s |

No fallback and no deadline violation against the 59 s guard. The slow tail is the two-player
turn (p95 22.0 s, worst 42.4 s): the searcher's budgets are counts, not times.

## How it ran

- **Shards** (an execution choice): E against R 2 of 6,000 deals; E against S 100 of 120; A 20
  of 405; T 20 of 540 hands a table, 140 in all. Each on its condition's own seed, with
  `--first-deal` or `--first-hand`.
- **Binaries**: everything from 4add526 (`../PREREG_N.md`, "Files"). The container used the
  registered `search` (`c5a85f73...`) and bindings (`cf5f9304...`); each cloud run built its own
  from 4add526 and passed the equivalence check against the container's digests first (all four
  pieces, on both runs whose shards count). The cloud played T under Python 3.11.
- **The counted copy of each shard** (`sources.json`, with every file's sha256):

  | | Container | Cloud, third run (`s1b-b-lab-n-3`) | Cloud, fourth run (`s1b-b-lab-n-4`) |
  | --- | --- | --- | --- |
  | E against R | 2 | | |
  | E against S | 27 (es-000 to es-007, es-064 to es-066, es-070 to es-085) | 59 (es-008 to es-063, es-067 to es-069) | 14 (es-086 to es-099) |
  | A | 1 (a-00) | | 19 |
  | T | | 1 (t-maniacs-00) | 139 |

- **Shards played twice are the same to the bit.** 58 shards were done both in the container and
  on the fourth run (es-071 to es-099, a-00 to a-19, and t-mixed-00, t-mixed-01, t-stations-00,
  t-stations-01, t-nits-00, t-nits-01, t-lags-00, t-tags-00, t-fish247-00): all 58 have the job's
  digest equal, the deal rows (CSV or rows) byte for byte, and their reports differ only in clock
  and path fields (`duplicates.jsonl`, by `compare_dupes.py`); the 20 A shards' JSON lines too, but for
  clock, memory and load fields (`a_lines.json`, by `compare_a_lines.py`). Before the fourth run,
  es-008, es-009 and t-maniacs-00 from the third were played again in the container under the
  fix and matched to the bit (`../fixcheck/`).
- **The first done counts** (the manager's rule): the container's for es-071 to es-085 and a-00
  (done before the fourth run started, about 15:25 UTC on 5 Dec); the cloud's for a-01 to a-19,
  the nine T shards, es-091 and es-093 to es-099 (the container's were done after the run ended,
  17:47 UTC). es-086 to es-090 and es-092 were done in the container during the run, whose
  download keeps no finish times: the cloud's copy counts. With every pair the same to the bit,
  the merge is the same whichever counts.
- **Restarts**: in the container, es-005 was killed by a restart and played again from its first
  deal, its partial files deleted unread (`container_steps.jsonl`). The fourth run had none. The
  third run was stopped by its cap; only shards with a done file are used.
- **The merge** checked that every deal or hand of every condition was played exactly once, on
  one seed and one setting; `merge_b.py` (the worker's) also checked that E's two arms have the
  same seed, players, stacks, rake and LBR6 settings. `merge.sh` gives the same four files
  byte for byte from `shards.tar.xz`.

## What was seen before the read

- es-008's own line (5 Dec, while checking the fix, `../fixcheck/README.md`) and the top of
  es-000's report (6 Dec, about 01:56 UTC, minutes before the merge, while checking that E's two
  arms have the same settings): one shard of 100 of E against S each. Nothing was decided on
  either. Every condition was merged first and read once.
- `PREREG.md`'s runs on the purified file (E against R, the speed run there) are a closed
  pre-registration's, never pooled here.

## Cost

$0 in the container. The cloud: the first three runs $9.43, the fourth about $4.21 (the
manager's figure), so (b)'s cloud total is about **$13.64** of the $19.43 approved.

## Files

- `README.md`: this reading. `summary.py` and `summary.json`: the figures above, from the files
  below.
- `t.json`, `e.json`, `er.json`, `a.json`: `tools/shards.py`'s output for T, E (against S, minus
  against R), E against R alone (its counts), and A.
- `merge.sh`: the merge from `shards.tar.xz` with 4add526's `tools/shards.py`.
- `shards.tar.xz`: the counted copy of every shard (`er-*`, `es-*`: deal rows `.csv` and report
  `.json`; `a-*`: `.rows`, report `.json` and JSON line `.out`; `t-*`: compare.py's `--save`
  `.json`). `sources.json`: each one's origin, why it counts, its name as downloaded and its sha256.
- `merge_b.py`: the worker's merge (counted copy by the rule above, the arms' check, then
  shards.py).
- `compare_dupes.py`, `duplicates.jsonl`, `compare_a_lines.py`, `a_lines.json`: the comparisons
  of the shards played twice. No value of a result is printed by them.
- `speed/`: the speed run (`speed.json`, `speed.ms.json`, the recorded set `speed.set.json.gz`,
  `speed.err`, `speed.time`).
- `container_steps.jsonl`: the container's run log (each shard's start and end).
