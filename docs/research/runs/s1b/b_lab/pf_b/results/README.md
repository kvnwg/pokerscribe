# S_pf, option B at $0: read once, Pass (9 Dec 2026)

`../PLAN.md` (fixed 7 Dec, 22:55 UTC, at 00c0b99), read once with `../read_b.py` on
9 Dec at 05:29 UTC at 91cc048, after the five parts were merged and checked. bb/100 throughout,
± one standard error. `compare.py S_pf --base S` at the seven training tables (never the
held-out ones), 60,000 hands a table (10,000 decks, each played six times with the seats
rotated), "replayed 6 times", each deck one unit.

## The reading

**OPTION B: PASS.** Every table and the pool hold.

| Table | Δ_t, S_pf minus S | z | Bar Δ_t + 2.45 SE ≥ 0 | Hands where they part | Decks that differ |
| --- | --- | --- | --- | --- | --- |
| mixed | +1.28 ± 0.92 | +1.39 | holds (+3.53) | 1,047 | 1,016 of 10,000 |
| stations | -0.22 ± 0.45 | -0.49 | holds (+0.88) | 372 | 367 |
| nits | +0.17 ± 0.76 | +0.23 | holds (+2.03) | 861 | 840 |
| tags | -1.55 ± 0.91 | -1.71 | holds (+0.68) | 1,132 | 1,095 |
| lags | +1.85 ± 1.07 | +1.73 | holds (+4.47) | 1,263 | 1,219 |
| maniacs | +5.03 ± 1.36 | +3.70 | holds (+8.36) | 975 | 952 |
| fish247 | -0.16 ± 0.36 | -0.44 | holds (+0.72) | 537 | 533 |
| **pooled** | **+0.92 ± 0.34** | **+2.72** | Δ + 1.96 SE ≥ 0: holds (+1.58) | 6,187 of 420,000 | 6,022 of 70,000 |

`judged/reading_b.json` holds every figure; `reading.log` is read_b.py's output.

- **3(a)'s nits and tags losses** (-2.3 ± 0.7 and -1.7 ± 0.8, the blind spot option B was for):
  nits does not repeat (+0.17 ± 0.76). Tags reads -1.55 ± 0.91, the size of 3(a)'s loss; it
  holds because the bar reaches 2.2 there, so a tags loss of about 1.5 is neither shown nor
  ruled out. The direct comparison's SEs came out a little under PLAN.md's estimate (0.4 to
  1.6): 0.36 to 1.36.
- **Maniacs** carries most of the pooled gain (+5.03 ± 1.36); without it the other six average
  about +0.2.

## Beside the reading, never judged

| Table | Raw | Luck-adjusted | Replayed, raw | Rust decisions | Not replayable | CPU a hand | Peak GB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mixed | -0.08 ± 2.06 | +1.45 ± 1.71 | +0.73 ± 1.07 | 163,937 | 0 | 3.43 s | 3.03 |
| stations | -0.23 ± 1.01 | -0.69 ± 0.70 | -0.27 ± 0.57 | 183,930 | 0 | 3.81 s | 7.74 |
| nits | -0.81 ± 1.69 | -0.27 ± 1.13 | +1.10 ± 0.92 | 141,606 | 0 | 3.80 s | 2.22 |
| tags | -1.00 ± 2.02 | -0.40 ± 1.66 | -1.95 ± 1.02 | 151,410 | 2 | 3.77 s | 2.55 |
| lags | +4.20 ± 2.50 | +2.42 ± 2.04 | +1.30 ± 1.19 | 158,628 | 0 | 3.08 s | 2.46 |
| maniacs | +6.29 ± 3.21 | +5.06 ± 2.56 | +5.14 ± 1.49 | 151,431 | 2 | 0.88 s | 2.37 |
| fish247 | +0.11 ± 0.88 | +0.83 ± 0.63 | -0.52 ± 0.46 | 180,533 | 0 | 5.28 s | 6.43 |
| pooled | +1.21 ± 0.78 | +1.20 ± 0.62 | | 1,131,475 | 4 | 3.43 s | |

- **Not replayable: 4 of 1,131,475 Rust decisions**, two in `t-tags-029` and two in
  `t-maniacs-068`. compare.py's line for each names the case: "raises after an all-in for less
  than a full raise" (the engine's short all-in reopening), and its first example in both
  shards is S's (the base). The count is summed over the two arms, so the other two may be
  either arm's. Such a decision is played by the simulator's fallback (advice basis
  `agent-fallback`) and counted (`simulate.count_agent`).
  The free check's stop on these was for the free check only (PLAN.md); the judged run
  reports them. The hand-over-in-the-engine count is 0 at every table.
- **Problems** (`problems` is S's over all 60,000 hands a table; `other_problems` is S_pf's over
  only the hands where it parts from S and is replayed, so the two don't compare). S's
  "all in 100bb deep preflop" flags: stations 755, maniacs 891, fish247 383, mixed 300, lags 228,
  tags 95, nits 50; S also folded AA before the flop three times (mixed, tags, maniacs) and
  folded the best possible hand once (stations). S_pf's, in its replayed hands: only "all in
  100bb deep preflop", 8 to 103 a table.
- **Compute**: 400.6 core-hours in the 700 done shards (PLAN.md estimated about 385), 3.43
  core-seconds a hand over the seven tables; maniacs is the cheapest (0.88 s) and fish247 the
  dearest (5.28 s). Peak memory a shard 7.74 GB (a stations shard; PLAN.md's estimate 7.6 GB);
  no shard was killed for memory. **$0**: five 4-core cloud containers, no rented machine, no
  GCP.
- **Wall clock**: judged hands from 7 Dec about 22:48 UTC to 9 Dec 05:28 UTC (part 4 done
  8 Dec 20:26, part 3 9 Dec 02:32, part 2 02:52, part 0 02:58, part 1 05:28).

## The parts and the checks

| Part | Runner | Final commit | Done | CPU core-hours | Container restarts during the run |
| --- | --- | --- | --- | --- | --- |
| 0 | S1b - 1 (this container) | 66f49ec | 140 | 85.3 | 2 (8 Dec about 00:57, 9 Dec about 00:03) |
| 1 | part 1 runner | 38dc114 | 140 | 90.4 | several |
| 2 | part 2 runner | fbe9f56 | 140 | 74.2 | 3 |
| 3 | part 3 runner | da54c70 | 140 | 82.8 | 4 |
| 4 | part 4 runner | c9ceafc | 140 | 67.8 | 1 |

- **Every container** passed `run_b.py verify` (the repository's files against 00c0b99's
  sha256s) and the canary (`cn-maniacs`, digest `620379bb...3c7c`, equal to `CANARY.json`'s)
  before its first judged hand. Parts 0, 2, 3 and 4 report verify passing again after each
  restart (part 0 also the canary); part 1 reports rerunning the same judged command.
- **Restarts**: after each, the same judged command was run again: done shards were skipped and
  the shards that were running started over from their first hand (same seed, same hands); the
  partial runs were discarded. 33 shards were started twice this way (the `pool-part*.log`
  files list them); no shard was started a second time for any other reason, and none failed.
- **Merge** (91cc048): each runner's `results/judged/` at its final commit, next to part 0's.
  700 done records, 2,100 files (each shard's `.json`, `.out`, `.err`), every one equal to the
  sha256 its done record names; no failed record; 140 shards a part. read_b.py checks the
  same sha256s again, each shard's arguments (S_pf against S, the table's seed 1,301,573 + i,
  its first hand, the registered options) and that each table's 100 shards cover its 60,000
  hands once each.
- Left out of the merge: the parts' `results/free/verify.json` (their free-check verify, the
  same files and sha256s as `free/verify-part1.json`, `-part3` and `-part4`, already there). Part 3's
  `judged/STATUS-part3.md` is its runner's status note, kept and not read.
- The pool logs (`judged/pool-part*.log`) also hold each container's free-check lines.

## What follows (`../../pf/NEXT.md`, "Pass")

- S_pf is the (b) searcher worth carrying forward (the manager's call). Option A's reading
  (#221) stands; nothing here is pooled with it.
- The projection for the S1b.0 decision note: S_pf adds its Δ over S times the transfer factor.
  With (b)'s +13.44 ± 2.14 and S_pf's +0.92 ± 0.34, R0-P's -18.3 projects to about -11.1 at the
  factor 0.5 and about -3.9 at 1.0, against the +1.5 S1b's table condition needs. (Adding the
  two Δs is the note's projection, not a measurement of S_pf against R.)
- The trade-offs p1, p2, p3, p5 and p6 stay with Kevin before S_pf is adopted, as
  `../../PREREG_PF.md` lists them; option B removes p4.
