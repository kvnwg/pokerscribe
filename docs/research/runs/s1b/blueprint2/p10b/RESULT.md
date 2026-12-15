# Part 10b: the storage rule's checks on design B: the result (15 Dec 2026)

The storage rule's checks (ROADMAP section 13, item 3; CLAUDE.md, "Strategy storage") on design
B's shared storage (part 2's rule `spr13`), at lab scale, $0, this container's 4 cores and
15.7 GB. Every tolerance, seed, size and step was written in `PREREG.md` and committed (7853645)
before any run; the dry run's one finding (the summary read `lbr6 --out` as JSON lines) was a
script fix (5552cac) before the first reading. `summarize.py` computes every figure below from
`results/` (`results/summary.txt`, `results/summary.json`).

**10b's checks pass**: C1 and C2 pass exactly, C3 and C4 pass their pre-registered tolerances, and C6 completes. No flag was raised and no reading is missing. C5, the ordinary matches, is L1's (part 10c, #258), still running when these checks ended: the storage rule's whole verdict for design B is these checks and L1's together (section "C5" below).

| Check | Kind | Result |
| --- | --- | --- |
| C1 Strategy equivalence | exact | **Passes**: 14 of 14 test files exit 0, none failing, the three on built tables included |
| C2 Checkpoint recovery | exact | **Passes**: part 3's five recovery tests; a one-thread lab run stopped twice (once by SIGTERM) and resumed equals one session byte for byte |
| C3 BR6 | stochastic | **Passes**: S minus the higher exact run (X1) -0.17 bb/100, the bar +4.30 |
| C4 LBR6-wide-T | stochastic | **Passes**: S minus the exact run LBR6 wins more against (X1) -7.75 ± 9.11 bb/100 on all-in equity over 6,000 deals, z -0.85; it fails only at z >= 2.5 |
| C5 The ordinary matches | L1's (#258) | Cited, not run here: L1's verdict pending (#258 open) |
| C6 Representative scale | measured | **Completes**: design B's groups as pinned; opened at 7.18 GB; 1M iterations at k10 on 4 threads, checkpoint, streamed export and a full load, peak 10.74 GB |

## C1: strategy equivalence

`cargo test --release --locked` on each file, the binaries of 7853645 (`results/c1/`):

| File (crate) | Passed | Ignored | What it holds |
| --- | ---: | ---: | --- |
| `bp2_p0_groups` (blueprint) | 6 | 0 | the groups and the spec's share rule; an unshared game has a group per decision point; a permuted identity trains as the unshared game does |
| `bp2_p3_dense` (blueprint) | 9 | 1 | part 3: the permuted identity trains dense as the unshared game does; a shared game trains dense as on the index; stop and resume |
| `bp2_p4_file` (blueprint) | 8 | 0 | part 4: a permuted identity's file holds the unshared strategy; BR6 against it is BR6 against the unshared file; the exact responder; post-processing |
| `bp2_p5_play` (blueprint) | 8 | 0 | part 5: a permuted identity answers as the unshared blueprint under every read and limp rule; a shared file answers as its expansion |
| `bp2_p5_lbr6` (lbr6) | 2 | 0 | part 5: LBR6 values a permuted identity as the unshared file and a shared file as its expansion |
| `bp2_p6_leaf` (search) | 4 | 0 | part 6: a permuted identity's leaf tables are the unshared tables keyed by group |
| `bp2_p6_job` (search) | 8 | 0 | part 6: the leaf job; an unshared blueprint is planned as before |
| `bp2_p7_read` (search) | 9 | 1 | part 7: group-keyed tables read as node-keyed ones in the preflop and flop solves and the value data |
| `bp2_p9_stream` (blueprint) | 1 | 1 | part 9: the streamed file is the in-memory file byte for byte |
| `bp2_golden` (blueprint; search) | 3; 2 | 0 | the golden fixtures: unshared files, play, response, six-lean's tree, leaf files and a flop solve as on main |
| `bp2_p3_dense`, k10 built | 1 | 0 | the trainer records and checks the groups on built tables |
| `bp2_p9_stream`, k10 built | 1 | 0 | the binary streams the files it writes in memory |
| `bp2_p7_read`, k10 and k5 built | 1 | 0 | a search6 name's leaf cells must be the tables' own |

Each ignored test in the ordinary runs is the one that needs built tables, run in the last three
rows; none of those three logs says its tables were not set.

## C2: checkpoint recovery

Part 3's five recovery tests pass (in C1). The lab run: spec R (`p_lab/spec.json` on one thread,
seed 1,308,037), trained to 4M iterations once in one session and once in three sessions: to
1,000,003 (`--until`), then stopped by SIGTERM (sent 120 s after the second session started) at
1,974,310, then resumed to 4M. The two runs' checkpoints (798 MB) and `groups.json` are the same bytes, and the
strategy files' probabilities are the same bytes; their headers differ only in `train_seconds`
(518 s and 477 s), as `PREREG.md` allowed (`results/c2.json`).

## C6: representative scale

Design B (`six-bp2-b`, six players, 100bb, `spr13`, k10), seed 1,308,038 (`results/c6/`):

| Step | Measured |
| --- | --- |
| (a) design B's groups, `BP2_FULL_B=1` | part 2's pinned counts and fingerprint hold; peak 6.64 GB, 126 s |
| (b) the model (before the run) | 738,108,681 slots, 343,377,196 information sets, the dense arrays 9.25 GB, the checkpoint 8.86 GB, the strategy file 1.48 GB |
| (c) opened, before training | 264 s; resident 6.52 GB, peak 7.18 GB (the tree 149,558,300 nodes, 5.14 GB); groups 1,119,024, 381,768, 3,433,254, 11,611,192 (16,545,238); fingerprint 595734336086039021; arrays 8.86 GB allocated, untouched |
| (d) the decision | P(T) = 7.18 + 9.25 + 0.25 T + 0.5 GB: 17.2 to 17.9 GB at 1 to 4 threads, over L = 14.5 GB at every T, so the pre-registered run on 4 threads with 4 KiB pages under the guard |
| (e) 1M iterations | 78 s on 4 threads, 14,108 iterations a second; 29,231,022 of 343,377,196 information sets visited; resident 10.53 GB at the end of training; checkpoint 8.86 GB, saved in 7.5 s |
| (e) the export | streamed, 5.3 s, 1.48 GB; `blueprint info` loads it (checksum and full load); the process's peak 10.74 GB (the kernel's), no guard signal |

C6 completes. What it shows and what it does not:

- Design B at k10 trains, saves its checkpoint and exports in this container, and its sizes
  match the model: 343,377,196 information sets and 738,108,681 slots as counted, the
  checkpoint 8.86 GB and the file 1.48 GB as modelled.
- It fits only because 1M iterations touch 8.5% of the information sets, and with 4 KiB pages
  only touched pages are resident. A training long enough to visit most of the tree would hold
  about the opened 7.18 GB plus the 8.86 GB of arrays, about 16 GB: more than this container.
  Measured for the project owner; at the cloud scale (k200) the model, not this container,
  sizes the machine.
- `PREREG.md` 6(b) typed the groups' total as 16,544,238; the four streets it lists sum to
  16,545,238, which the run, `blueprint size` and the file's header all give. A typing slip in the
  pre-registration; no rule reads it.

## C3: BR6

BR6: `blueprint respond`, 256M iterations on 4 threads, seed 1,308,034, valued on 1M hands with
seed 1,308,035, on each arm's 64M file; for S part 4's exact responder (the responding seat
trained on exact decision points, 75,470,624 information sets, the fixed seats read from the
shared file). `results/br6-*.json`.

| Arm | BR6, bb/100 | Responder's training |
| --- | ---: | ---: |
| X1 (exact) | +5.54 ± 1.18 | 1,571 s, peak 2.28 GB |
| X2 (exact) | +4.31 ± 1.19 | 1,517 s, peak 2.28 GB |
| S (shared, `spr13`) | +5.37 ± 1.25 | 1,565 s, peak 1.98 GB |

| Difference | Value | Bar (2.5 SE of the two valuations) |
| --- | ---: | ---: |
| **S minus H (H = X1, the higher exact run): the rule** | **-0.17** | **+4.30 (one-sided): passes** |
| S minus X2 | +1.05 | ±4.32 |
| X1 minus X2 | +1.23 | ±4.19: within, so no flag |

BR6 finds no more against the shared file than against the exact files: S lies between X2 and
X1, and the full-average check's two-sided form (|S - X1| and |S - X2| both within their bars)
holds too. The three sit inside the E1b bank's range on this configuration (+5.15 to +6.20, six
runs, `bank_np/results/br6-*.json`). This also judges L1's BR6 flag (`../l1/PREREG.md`,
section 6) as pre-registered.

## C4: LBR6-wide-T

`lbr6 --settings wide-t --deals 6000 --seed 1308036 --threads 4 --load map` on each arm's 64M
file: the same 6,000 deals (36,000 hands) for the three, paired by deal, no illegal action by
LBR6 or the opponents. Per deal, bb/100. `results/lbr6-wide-t-*.json`, deal rows `.csv.gz`.

| | X1 (exact) | X2 (exact) | S (shared) |
| --- | ---: | ---: | ---: |
| All-in equity (decides) | +349.75 ± 10.22 | +325.30 ± 10.20 | +342.00 ± 10.00 |
| A6 | +350.46 ± 8.13 | +337.55 ± 7.79 | +340.63 ± 7.81 |
| Actual chips | +341.24 ± 12.54 | +325.65 ± 12.38 | +339.89 ± 12.08 |

| Paired by deal, 6,000 deals | All-in equity | A6 | Actual |
| --- | ---: | ---: | ---: |
| **S minus H (H = X1): the rule** | **-7.75 ± 9.11, z -0.85: passes** | -9.82 ± 7.17, z -1.37 | -1.35 ± 11.40, z -0.12 |
| S minus X2 | +16.70 ± 9.08 | +3.09 ± 7.13 | +14.24 ± 11.47 |
| X1 minus X2 | +24.45 ± 9.19 | +12.91 ± 7.28 | +15.59 ± 11.72 |

**The INTERFACES form** (the same rule on the first 3,000 deals): S minus X1 -0.32 ± 12.73 on
all-in equity (z -0.03), -4.97 ± 9.97 on A6: passes too.

LBR6-wide-T wins no more against the shared file than against the more exploitable exact run:
S lies between the two exact runs on every measure. One thing reported, deciding nothing: the
two exact runs, the same spec on different seeds, differ by +24.45 ± 9.19 (z +2.66) on all-in
equity, as the full-average check's control found (two index runs at z +2.62,
`full_average/RESULT.md`, "A control"). The paired SE counts the deals, not the training, and
two 4-thread runs differ in training by about this much on LBR6-wide-T. That is why the rule
reads S against the more exploitable of two exact runs rather than against one: against X2
alone S would read +16.70 ± 9.08 (z +1.84), within 2.5 SE as well, while against X1 it reads
-7.75.

## The arms' training

The arms: `p_lab/spec.json` (sha256 3c1c7ddb...b5b7) with seeds 1,308,031 (X1), 1,308,032 (X2)
and 1,308,033 (S, `"share": "spr13"`), each trained to 64M on 4 threads in one session (three
checkpoint saves, no stop), one after another with nothing else running:

| Arm | Seconds | Iterations a second | Peak | Information sets (visited) | File sha256 |
| --- | ---: | ---: | ---: | ---: | --- |
| X1 | 2,530 | 25,418 | 3.08 GB | 75,470,624 (11,789,666) | 093382f3...74a1 |
| X2 | 2,608 | 24,646 | 3.09 GB | 75,470,624 (11,783,490) | b80cc450...4066 |
| S | 2,600 | 24,652 | 1.62 GB | 30,753,544 in 2,457,862 groups (8,244,548) | ece9f162...da6d |

Sharing keeps 41% of the exact arms' information sets and about half their memory at the same
speed, as L1's S on the same configuration (30,753,544 information sets, 2,457,862 groups, peak
1.76 GB). The binaries (`results/binaries_sha256.txt`) were built from 7853645, the commit that
added `PREREG.md`; the run started at 5552cac, which changed only `summarize.py`.

## C5 and the storage rule's whole verdict

C5, the storage rule's ordinary matches for design B (the seven tuning tables against two exact
runs, LBR6 fcpa6 and LBR6-wide-T, at 64M and 256M), is L1's (part 10c, `../l1/PREREG.md`, PR
#258). When these checks ended (15 Dec 2026, 09:15 UTC) #258 was open with its readings still
running, so its verdict is not cited here yet.

The storage rule's whole verdict for design B is 10b's checks and L1's together: **10b's part
passes** (C1, C2, C3, C4 pass; C6 completes), and the whole verdict follows L1's. Nothing in 10b
is waiting on L1, and nothing here was rerun or extended: every reading was read once at its
pre-registered size, with no group-sequential look.
