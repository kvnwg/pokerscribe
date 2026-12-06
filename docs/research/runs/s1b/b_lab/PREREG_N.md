# Candidate (b) on the lab R0 without P: S1b.0's yardstick, pre-registered again

4 Dec 2026, S1b - 1 for Manager Fred. Kevin took P off S1b's default on 4 Dec 2026
(`../AMENDMENT_P_OFF.md`), so the lab R0 is now the unpurified 64M lab file read with N. This
file pre-registers candidate (b)'s screen on that file. It replaces `PREREG.md`, which used the
purified file and is closed: nothing from it is pooled here. ROADMAP 4.2's selection rule
applies: "For (b), the searcher on the lab R0 against the lab R0 at a lab budget", on the seven
training tables and LBR6-wide-T. It is a screen, never a promotion (2.3), and costs $0 in the
S4/S5 worker's container, where the files are.

**Status.** Everything below is fixed. The last three items were added on 4 Dec 2026, about
04:30 UTC, before any judged hand: the main commit the binaries are built from (4add526) and
their sha256s, and N_T = 10,800 and N_A = 8,100, from the registered pilot by the rule under
"Sizes" (the last section). The new leaf tables' sha256 was added on 4 Dec 2026, before any
pilot ran. **Amended before any judged hand** (Amendment 3, at the end):
both arms read with `never-all-in+near-all-in`. Te and the selection rule itself (the family, the
transfer factor, the cost model) are Kevin's (section 13, item 23; 2.2). Until he fixes them,
(b)'s figures are reported and rank nothing. **Merged and read once on 6 Dec 2026**:
`results_n/README.md`.

## What changes from `PREREG.md`, and what doesn't

| | `PREREG.md` (closed) | Here |
| --- | --- | --- |
| The lab R0 | the 64M file purified (`bafa2857...`), read with N | **the 64M file itself** (`f9d4ea25...`), read with N and `near-all-in` (Amendment 3) |
| Leaf tables | built from the purified file (`lab_r0.bps.leaf`) | **built from the 64M file** (`lab_n.bps.leaf`, the same command) |
| Seeds | `s1b0-b-lab-search`, 1,301,501 to 1,301,520 | **`s1b0-b-lab-n-search`, 1,301,526 to 1,301,545**, in the same layout |
| Binaries and tools | f3421cc, then Amendment 1's 92c2147 | **one commit of main at or after #192's merge for every run** (Amendment 3; 92c2147's binary built the leaf tables and played the first pilot) |
| How runs execute | whole runs, then shards (Amendment 1) | **shards from the start** |
| The searcher's counts, the conditions, the reading, the size rule, N_E, the guards, the safeguards | as written there | **unchanged** |

The searcher's counts were calibrated on the purified file. They are strategy settings, kept as
they are, so the screen still measures the same searcher. The new pilot measures their time on
this file (trade-off (f) below).

## Files

| | |
| --- | --- |
| Spec | `../p_lab/spec.json`, sha256 `3c1c7ddbae81f549a9707dc1be5caba3fecf91fcda8b36f5d5298b3ce7dfb5b7`: `six-lean`, 100bb, k10, no pruning, dense layout with the full average, 4 threads, training seed 1 |
| **The lab R0 without P**: the worker's 64M file (stages at 16M, 32M and 64M; 3,623 s), played with `read=never-all-in+near-all-in` (Amendment 3) | `f9d4ea259856353bc10b254fc781417da528253e4f5650e8f47ed2ff5f3dc97b` |
| Leaf tables, `lab_n.bps.leaf` (`search leaf --strategy lab_n.bps --tables k10 --deals 20000 --lanes 16 --threads 4`, the 92c2147 binary; the worker, 4 Dec 2026, before the pilot: 294,751,206 bytes, 45,999 leaves, 180 parts, seed 7, peak 861 MB) | `3948899e78977ebb292829fbaea3ba2761a79a966a20ab7a6142f659a584675d` |
| `search` binary | built from main at #192's merge, `4add526c6c7aaaa2c07b5cc8a19e6a1412e26f1d`, in the worker's container (Amendment 3): `c5a85f73d35e070ffcf6dbf964c82bf66058f25145c52d918aa37c5b80053b1e`. Until Amendment 3 it was 92c2147's (`7c2042ac9896822b932c889258cc0451eb7fa32185687ee7bc12d309f8043f89`), which built the leaf tables and played the first pilot |
| Bindings (`pokerscribe_engine`, for `compare.py`) | built from the same commit, 4add526 (Amendment 3), in their own `PYTHONPATH` folder, import path checked: `pokerscribe_engine.abi3.so` `cf5f930464e1627ada318e09909e963e0dceca6ff866ddfa9dde583478dd7404`. Until Amendment 3: f3421cc's `0a1deb89e5ad4cfcf4ea72de1272caec213ce6f06a057ee051f14d706124c9cd`, which can't read `near-all-in` |
| Tools | `compare.py` and `tools/shards.py` from the same commit, 4add526 (unchanged on main since, at 3b1508c). That `compare.py` has #180's spawn fix, so a table shard may use `--jobs`; the hands are the same at any `--jobs` |

## Arms

LAB_N is the 64M file above. Both arms play it on the same machine and binaries.
- **R**, the lab R0 without P: `blueprint:LAB_N?read=never-all-in+near-all-in&map=1`.
- **S**, the searcher on it:
  `search6:LAB_N?read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_n.bps.leaf&map=1`.
  The counts and their reasons are `PREREG.md`'s ("Arms" and "The budgets' calibration"):
  - pots of two at the gate's settings, not cut;
  - multiway pots from the multiway search's average, at about 1 s a solve on the purified file.
  Every budget is a count, never the clock.

## Conditions and seeds

Seeds come from `s1b0-b-lab-n-search`, 1,301,526 to 1,301,545 (`docs/research/seeds.json`, split
from the reservation `roadmap-s1b0-comparisons`), in `PREREG.md`'s layout plus 25.

| Condition | Measure | Size | Seed |
| --- | --- | --- | --- |
| T | `tools/compare.py S --base R`, as in `PREREG.md`: the seven training tables on their own decks, pooled, the "replayed 6 times" figure with each deck of each table one unit | N_T = 10,800 hands a table | 1,301,526 + the table's place in `TUNING_TABLES`, from 0: mixed 1,301,526, stations 527, nits 528, tags 529, lags 530, maniacs 531, fish247 532 |
| E | LBR6-wide-T against R and against S on one seed. De = (against S) - (against R), paired by deal, all-in equity (A6 reported) | N_E = 12,000 deals | 1,301,536 |
| A, reported | the arena: S at one seat among five R (`search table-match`), plain figure (AIVAT reported) | N_A = 8,100 deals | 1,301,537 |
| Speed, reported | `search table-latency` on S, record then run, one thread, guard 60 s, clock guard off: p50, p95, p99, worst, fallbacks and deadline violations against that guard | 300 deals | 1,301,538 |
| Timing pilot, never pooled | S and R at each table (120 hands, `compare.py`), the arena (50 deals) and LBR6-wide-T against S (20 deals) | as written | Amendment 3: 1,301,544 the tables, 1,301,545 the arena, 1,301,539 LBR6. The first pilot (N alone, 92c2147) used 1,301,541, 542 and 543 |

Seed 1,301,540 is held for a rerun of the pilot only.
Seeds 1,301,533 to 1,301,535 are left unused, as 1,301,508 to 1,301,510 were.

## Reading (fixed)

`PREREG.md`'s "Reading" applies word for word, items 1 to 7. In short:
- p_T = 1 - Φ(x_T / SE_T) and p_E = Φ(De / SE_E) join S1b.0's Benjamini-Hochberg family at
  q = 0.10, once Kevin has fixed the rule.
- **Guards**: x_T + 1.96 SE_T ≥ 0, and De + 1.96 SE_E < Te (20 bb/100 provisional).
- The lab gain is x_T.
- The bank's EV loss is beside it if built. The arena, AIVAT, A6, speed and the searcher's
  counts are reported, never judged.
- Nothing is measured again.

## Sizes

- **N_E = 12,000 deals**, as before.
- **Fixed from the registered pilot** (the last section, before any judged hand): **N_T = 10,800
  hands a table** and **N_A = 8,100 deals**.
- **N_T and N_A by `PREREG.md`'s rule**, from this file's pilot:
  - N_T: the same at every table, a multiple of 600, the largest whose projected run (S and
    R, all seven tables, perfectly packed on 4 cores) takes at most 12 container-hours, and at
    most 60,000;
  - N_A: a multiple of 50, the largest within 3 container-hours, and at most 20,000;
  - each condition's MDE (3.34 SE) and 2.5 SE, projected from the pilot's sd.
- **The pilot stops for the manager** before any judged hand if it shows a systematic problem:
  - an illegal action;
  - a fallback share over 1%;
  - a table where S loses by more than 3 SE at the pilot's size;
  - LBR6's solves a deal outside 10 to 40.
- **Before the pilot**: the leaf tables are built and their sha256 recorded (done, under
  "Files"), and the pilot reports the `past_leaf` share beside the rest.

## How the judged runs execute

They run in shards from the start, by `PREREG.md`'s Amendment 1:
- **Tools**: `--first-deal` for `search lbr6` and `search table-match`, `--first-hand` for
  `compare.py`. Each shard is on its condition's own seed, and `tools/shards.py` puts them back
  together. The shards' sizes are an execution choice (about 20 to 30 minutes a shard, set from
  the pilot's times), and the merge checks that every deal or hand is played once.
- **Restarts**: a killed shard is rerun from its own first deal or hand, and its partial file is
  deleted unread.
- **Reading**: no condition is read until all its shards are done.
- **Order**: the speed run alone on the machine, then E against R, E against S, A, then T.

## Safeguards (CLAUDE.md, 1 Dec 2026)

`PREREG.md`'s apply. Trade-offs (a) to (e) are unchanged, with one added:
- **(f) The counts' time on this file.** The counts were set by time on the purified file. An
  unpurified blueprint's ranges are mixed, so a solve can take more or less time here. The counts
  stay, because they define the searcher and changing them would change its strategy. The pilot
  and the speed run report the time. A count that looks too low or too high on this file is
  reported, not retuned. Cost: unknown, and it leans neither way.

The pilot is the free check (2), with the same coverage (3): the training tables, LBR6-wide-T and
the arena, and no development or held-out opponent. There is no review (4), since it costs $0.

`near-all-in` (Amendment 3) is a misread fix, not a trade-off: it changes the reading only of
raises that commit the raiser, and both arms read the same way.

## What `PREREG.md`'s runs left

- On the purified file and f3421cc's binary, the speed run and E against R finished. On 92c2147's
  binary, E against S's first shard (es-00, deals 0 to 599) finished unread.
- They are recorded there as a closed pre-registration's runs. They are never pooled here and
  never read as (b)'s yardstick.
- E against R's figure (all-in equity +321.1 ± 6.4 bb/100) and the speed figures were seen. Both
  measure the purified file, which nothing here plays.

## Amendment 3 (4 Dec 2026, about 02:45 UTC, before any judged hand): near-all-in

The manager adopted the salvage review's misread fix (PR #192, `../AMENDMENT_NEAR_ALL_IN.md`).
Agents built from now read with `never-all-in+near-all-in`, the lab R0 included. Frozen anchors
keep N alone. (b)'s screen should measure the searcher as C will use it, and LBR6-wide-T's two-pot
bet can commit the raiser, so E can differ. Both arms change. The text above is updated in place
(the arms, the files, the pilot's seeds, the status). What changed from the commits before it:

- **The arms**: `read=never-all-in` becomes `read=never-all-in+near-all-in` on R and S. The
  searcher's counts, the leaf tables (`search leaf` takes no read rule) and every condition's
  seed and size are as before.
- **Binaries and tools**: 92c2147's binary and f3421cc's bindings can't read `near-all-in`.
  `search`, the bindings, `compare.py` and `tools/shards.py` all come from one commit of main at
  or after #192's merge. The commit and both sha256s are written under "Files" before any judged
  hand.
- **Equivalence check, before the pilot**: the new binary with N alone must reproduce the first
  pilot's figures (92c2147, N alone) exactly:
  - the arena, 50 deals on 1,301,542, report figures equal to every digit;
  - LBR6-wide-T against S, 20 deals on 1,301,543, the same;
  - `compare.py` at tags, 120 hands on 1,301,541, the same line.
  If any differs, it stops for the manager.
- **The pilot**: run again with `near-all-in` on both arms on held seeds, 1,301,544 (tables),
  1,301,545 (arena) and 1,301,539 (LBR6). N_T and N_A come from it by the rule under "Sizes", and
  so does the stop rule. The first pilot is recorded beside it, never pooled.
- **Nothing was read**: no condition of this file has run.

### The first pilot (N alone, 92c2147; never pooled, the equivalence reference)

The S4/S5 worker, 4 Dec 2026, 02:05:57 to 02:30:16 UTC, every exit 0. The setup:
- 92c2147's binary and tools, f3421cc's bindings, `lab_n.bps` and `lab_n.bps.leaf` as above.
- Both arms read with `read=never-all-in`, before Amendment 3.
- The machine was alone (load 2.21 at the start, no other process over 5%).

| Table (seed 1,301,541, 120 hands) | core-s a hand (S and R) | hands that differ | S minus R, bb/100 | z |
| --- | --- | --- | --- | --- |
| mixed | 1.70 | 12 | +21.8 ± 33.7 | +0.65 |
| stations | 3.23 | 21 | -15.4 ± 78.6 | -0.20 |
| nits | 1.94 | 10 | -2.0 ± 4.9 | -0.41 |
| tags | 0.59 | 9 | +96.0 ± 97.4 | +0.99 |
| lags | 1.61 | 5 | -1.6 ± 4.8 | -0.34 |
| maniacs | 1.74 | 8 | +38.8 ± 21.8 | +1.78 |
| fish247 | 4.10 | 21 | +53.3 ± 19.1 | +2.79 |

- **The tables**:
  - pooled +27.3 ± 18.8 over 840 hands, sd 5.46 bb a hand (5.51 within tables);
  - 2.13 core-s a hand on average, against 2.22 on the purified file;
  - compare.py's preflop jam labels on R's side only (four hands);
  - every decision replayed.
- **The arena** (seed 1,301,542, 50 deals):
  - 9.16 core-s a deal, against 3.43 on the purified file;
  - S -94.2 ± 47.3 bb/100 (all-in equity), AIVAT -68.1 ± 42.8;
  - 2.16 solves a deal;
  - no `past_leaf`, fallback, `unmet` or illegal action.
- **LBR6-wide-T against S** (seed 1,301,543, 20 deals):
  - 26.9 core-s a deal, against 7.81 on the purified file;
  - 34.45 solves a deal;
  - no `past_leaf`, fallback or illegal action.
- **The stop rule would not have stopped it**: no illegal action, no fallback, no table where S
  loses by more than 3 SE, and 34.45 solves a deal is inside 10 to 40.
- **The time on this file** (trade-off (f)): the searcher's counts take about 2.7 times the time
  a deal in the arena and 3.4 times in LBR6 that they took on the purified file. At this pilot's
  rate, E against S at 12,000 deals would take about 22 container-hours on 4 threads. N_E stays
  12,000: it was fixed before any pilot, and a size isn't changed for speed. The sizes come from
  the registered pilot with `near-all-in`.

## The registered pilot and the sizes (4 Dec 2026, before any judged hand)

### The equivalence check (passed)

The S4/S5 worker, 4 Dec 2026, about 03:46 UTC. 4add526's build, played with N alone, reproduced
the first pilot (92c2147, N alone) exactly:
- **`compare.py` at tags**, 120 hands on 1,301,541: the table's line and the Rust strategy's line
  are identical, character for character. The engine was asked 320 times and replayed every
  decision.
- **The arena**, 50 deals on 1,301,542: all 129 values of `arena.json` and all 160 of the
  report are equal to every digit. Left out as clock fields: `timing.seconds`,
  `hands_per_second`, `threads`.
- **LBR6-wide-T against S**, 20 deals on 1,301,543: all 244 values of `lbr6.json` are equal to
  every digit, and the printed line is identical. Left out as clock fields: `seconds`,
  `hands_per_second` (and per thread), `local_seconds`, and `local_ms_by_opponents` (the mean
  decision time an opponent, in ms).

### The registered pilot (near-all-in, 4add526; never pooled)

The S4/S5 worker, 4 Dec 2026, 03:45:38 to 04:14:50 UTC, every exit 0. The setup:
- 4add526's binary, bindings and tools, and `lab_n.bps` and `lab_n.bps.leaf` as above.
- Both arms read with `read=never-all-in+near-all-in`.
- The machine was alone (load 0.53 at the start, no other process over 5% CPU).
- The tables ran at `--jobs 1`, four at a time. The arena and LBR6 ran at `--threads 4`.

| Table (seed 1,301,544, 120 hands) | core-s a hand (S and R) | hands that differ | S minus R, bb/100 | z |
| --- | --- | --- | --- | --- |
| mixed | 2.55 | 14 | -16.0 ± 27.4 | -0.59 |
| stations | 3.34 | 23 | -86.1 ± 116.8 | -0.74 |
| nits | 3.18 | 13 | +8.5 ± 4.4 | +1.91 |
| tags | 0.90 | 11 | +2.3 ± 8.8 | +0.27 |
| lags | 1.33 | 10 | -10.9 ± 20.3 | -0.54 |
| maniacs | 1.07 | 9 | +1.8 ± 22.9 | +0.08 |
| fish247 | 3.49 | 23 | +69.6 ± 48.9 | +1.42 |

- **The tables**:
  - pooled -4.4 ± 19.0 over 840 hands, "replayed 6 times", each deck one unit;
  - sd 5.53 bb a hand pooled within tables (5.51 as the ALL line pools them; the first pilot
    5.51), stations dominating;
  - 2.27 core-s a hand on average, 1,903 core-s in all (2.13 in the first pilot);
  - the Rust strategy was asked 324 to 421 times a table and replayed every decision;
  - `compare.py`'s "all in 100bb deep preflop" label on ten hands, all on R's line, none on S's:
    fish247 85o; lags A5s; maniacs AKo, 52o, 92o, A8o; mixed 85o, AKo, A5s; stations 85o.
- **The arena** (seed 1,301,545, 50 deals):
  - 5.32 core-s a deal, 266 core-s in all (9.16 in the first pilot);
  - S -16.4 ± 27.7 bb/100 all-in equity, actual -19.2 ± 29.8, AIVAT -30.2 ± 23.0, so the sd a
    deal is 196 (AIVAT 163);
  - 411 searcher decisions, 94 searched, 1.58 solves a deal, 6 multiway;
  - no `past_leaf`, fallback, work-capped, clock-stopped, unsolved or `unmet` decision;
  - no illegal action.
- **LBR6-wide-T against S** (seed 1,301,539, 20 deals):
  - 45.8 core-s a deal, 916 core-s in all (26.9 in the first pilot);
  - 26.5 solves a deal;
  - 808 searcher decisions, 113 searched, 18 multiway;
  - `past_leaf` 8, 0.99% of decisions (1.03% on the purified file in `PREREG.md`'s pilot): multiway
    flops after the round's second raise, past the round subgame's leaves, played by the
    blueprint (`search/src/six.rs`, `Decide::PastLeaf`);
  - no fallback, work-capped, clock-stopped, unsolved or `unmet` decision;
  - no illegal action by LBR6 or the opponents;
  - its bb/100 is a by-product, not a reading.
- **The stop rule doesn't stop it**:
  - no illegal action and no fallback;
  - the lowest z at a table is -0.74 (stations), so no table where S loses by more than 3 SE;
  - 26.5 solves a deal is inside 10 to 40.

  The judged runs go ahead.
- **Its files** are committed by the worker under `pilot_n/near_all_in/`, and the equivalence
  check under `pilot_n/equivalence_4add526/` (PR #195; `eqcheck.txt` reads "EQUIVALENT").

### The sizes (fixed)

| | Size | Projected time | Projected SE | MDE (3.34 SE) | 2.5 SE |
| --- | --- | --- | --- | --- | --- |
| **T** | **N_T = 10,800 hands a table** (1,800 decks of 6), 75,600 in all | 47.6 core-hours, 11.9 container-hours on 4 cores (11,400 would take 12.6) | 2.01 bb/100 (sd 5.53; 2.00 at 5.51) | 6.72 | 5.03 |
| **A**, reported | **N_A = 8,100 deals** | 2.99 container-hours (8,150 would take 3.01) | 2.18 bb/100 plain, AIVAT 1.81 | 7.27 | 5.44 |
| **E** | N_E = 12,000 deals (fixed) | against S, about 38 container-hours at this pilot's rate (22 at the first's); against R, well under an hour | 5.2 to 7.6 bb/100 (below) | 17 to 26 | 13 to 19 |

- **T's SE is about 1.8 times `PREREG.md`'s** (2.01 against 1.13). The sd a hand is 5.53 here,
  against 3.11 on the purified file. Both pilots on this file agree on it (5.51 and 5.53 within
  tables).
- **E's time**: 45.8 core-s a deal here and 26.9 in the first pilot, each on 20 deals (the time
  a deal is heavy-tailed). On 4 threads, E against S takes about 38 container-hours at this rate,
  22 at the first's, and about 30 on both pooled. N_E was fixed before any pilot and a size isn't
  changed for speed, so it stays 12,000.
- **E's SE**: the pilot has no paired E. Against S alone, the spread of 593 bb/100 a deal gives
  5.4 at 12,000 deals. Paired with R at the lab P check's correlation of 0.53, SE_E is about 5.2
  if R's spread matches S's; uncorrelated, it is about 7.6. The guard De + 1.96 SE_E < 20 then
  holds for De under about 10 with SE_E 5.2, and under about 5 with SE_E 7.6.
- **All together**, at these rates: about 53 container-hours (E against S, T and A), plus the
  speed run and E against R. That is about two and a half days of the worker's container, at $0.
- **Wall time isn't a size**: each run plays to its size whatever it takes.
- **Only the speed run needs the machine alone**. Every judged figure counts iterations, never the
  clock. Other $0 work beside the other conditions changes only their wall time and their
  reported core-seconds.
