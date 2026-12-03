# The S1a repair screen: the free check (safeguard 2, 3 Dec 2026, $0)

Before the paid screen (`../README.md`), every step of it at small sizes in this container (4
cores, 15 GB, x86_64 Xeon at 2.1 GHz), against every kind of opponent it uses: the seven training tables
(never the held-out ones), LBR6-wide-T (bets off the menu) and the arena. Seeds
`s1a-repair-screen-free-check` in `docs/research/seeds.json` (1,301,201 to 1,301,240): the
tables 1,301,201 to 1,301,207, LBR6 1,301,211, the arena 1,301,221, decision speed 1,301,231.
Two parts:

- **A, a trained lab file, end to end** (`screen-free.json`): the job as the cloud runs it, on a
  64M-iteration `six-lean` blueprint at lab buckets (k10), for what the screen reads on a real
  strategy: the figures, the pairing, the SEs, the off-tree shares, anything systematic.
- **B, a Mark 3 stand-in, end to end** (`screen-standin.json`): the same job on
  `examples/standin_strategy` of Phase 8's spec (`runs/phase8/trainer.json`: Mark 3's game,
  layout, k200 buckets and size, 5,881,958,724 bytes; made-up probabilities), for time and
  memory at Mark 3's size. Its figures are noise.

## B: the Mark 3 stand-in (timing only)

`python3 -m tools.s1a_screen.job --config docs/research/runs/phase8b/s1a/screen/free_check/screen-standin.json --checkpoint-dir D --engine engine/target/release/blueprint`,
with the stand-in (sha256 `dd905c2a...c9ac`) in D and the k200 tables built here (17.5 minutes).
Exit 0, all 76 steps, 21.8 minutes; the lab file's training ran beside it at the lowest priority.

| Step | Size here | Time here | Memory |
| --- | --- | --- | --- |
| sha256 of the base (Python) | 5.9 GB, in the page cache | 6 s | |
| `post` (purify) | 5.9 GB in, 5.9 GB out | 49.8 s | 6.35 GB peak |
| `arena-*`, 7 | 20,000 deals, 4 threads | 46 s each (12 s loading, 3,200 hands a second) | 4.4 GB peak (two files mapped) |
| `tables-*`, 49 | 120 hands, 4 jobs | 14.2 s each (mostly starting the workers) | 3.1 GB in use at most |
| `lbr6-*`, 8 | 40 deals (240 hands), 4 threads | 19 to 26 s each: 12 to 17 hands a second | 0.6 GB |
| `latency-set` | 200 deals, 2,202 decisions | 5 s | 0.5 GB |
| `latency-*`, 8 | 2,202 decisions, 1 thread | 6 s each (5 s of it loading) | 0.5 GB |

What it shows:

- **Every step runs on a file of Mark 3's size and layout** with the k200 tables, through the
  same commands the cloud runs; the purified file is written, hashed and read by every tool.
- **The arena can't see N or L**: the arms N, L and NL give exactly the same arena figure
  (+0.62 ± 6.65), and so do P, NP, LP and NLP (+6.68 ± 6.47). Every bet there is a menu size,
  so the read rules never trigger; the off-tree share in the arena is 0 for every file. As
  `../README.md` says (coverage), the arena tests P only.
- **LBR6 pairs by deal**: the correlation between LBR6's win against an arm and against the
  base on the same deal is 0.96 for N, L and NL, 0.69 to 0.79 for the arms with P (purification
  changes almost every information set of the stand-in: 1,205M of 1,212M visited, mean moved
  0.074; a trained file changes less).
- **Decision speed** (one thread, the stand-in's 2,202 decisions against five arena bots): p50
  0.008 ms, p95 0.011 to 0.058 ms, p99 0.017 to 0.124 ms, worst 0.17 to 4.5 ms, 0 fallbacks, 0
  deadline violations; about 5 s to load. Reported, never a gate.
- The stand-in's verdicts (none survives) mean nothing: its probabilities are made up.

**LBR6-wide-T's speed, measured apart** (the job's 40-deal readings are too short to time: the
arena under LBR6 hands out deals in blocks of 32, `arena::runner::DEFAULT_BLOCK`, so 40 deals
are two blocks and keep only two threads busy). Seed 1,301,212, `lbr6 --settings wide-t --load
map`, the same deals on 1 and on 4 threads (the figures equal to the last digit):

| File | Deals | 1 thread | 4 threads | Speed-up | Pots by opponents left (0 to 5) |
| --- | ---: | --- | --- | ---: | --- |
| lab 64M (k10) | 48 | 27.8 s, 10.4 hands a second | 18.7 s | 1.49 (2 blocks) | |
| lab 64M (k10) | 128 | 73.7 s, 10.4 | 19.4 s, 39.7 | 3.81 | 0, 552, 220, 166, 158, 153 |
| stand-in (k200, 5.9 GB) | 128 | 86.5 s, 8.9 | 24.4 s, 31.4 | 3.54 | 0, 29, 63, 148, 245, 364 |

So a thread does 9 to 10 hands a second on either file, and the threads scale once every
thread has blocks: the paid reading's 50,000 deals are 1,563 blocks for 64 threads. The
stand-in's made-up strategy goes multiway far more often than a trained one (364 decisions with
five opponents against the lab's 153), which is LBR6's costly case, so it is the slow end.
Removing the table blueprint's two shared counters (`TableBlueprint::action_probs`) changed
nothing (9.9 and 15.5 hands a second on 48 deals): the 48-deal slowness was the blocks.

## A: the trained lab file

`python3 -m tools.s1a_screen.job --config docs/research/runs/phase8b/s1a/screen/free_check/screen-free.json --checkpoint-dir D --engine engine/target/release/blueprint`,
with `strategy-64000000.bps` (a `six-lean` blueprint at k10 trained here for 64M iterations;
320,796,990 bytes, sha256 `a4a09821...93b3`) in D. Exit 0, all 76 steps, 22.0 minutes: tables
713 s, LBR6 456 s, arena 111 s, decision speed 31 s, `post` 5 s. Sizes: 1,200 hands a table
(4 workers), LBR6-wide-T 512 deals (4 threads), the arena 20,000 deals. The summary's figures
(arm minus the lab file, bb/100):

| Arm | Tables (BH p) | LBR6 De, equity (correlation) | Arena | Guards (no loss, exploiter, arena) | Verdict |
| --- | --- | --- | --- | --- | --- |
| N | +26.14 ± 4.73 (0.0000) | +13.4 ± 31.6 (0.59) | -1.98 ± 2.16 | yes, no, no | screened out |
| L | -0.55 ± 1.59 (0.64) | +18.7 ± 17.8 (0.88) | -1.98 ± 2.16 | yes, no, no | screened out |
| P | +1.29 ± 5.28 (0.40) | +12.2 ± 26.8 (0.72) | +1.44 ± 1.91 | yes, no, no | screened out |
| NL | +24.37 ± 4.72 (0.0000) | +16.9 ± 32.9 (0.55) | -1.98 ± 2.16 | yes, no, no | screened out |
| NP | +25.68 ± 7.15 (0.0002) | +48.1 ± 35.1 (0.47) | +1.44 ± 1.91 | yes, no, no | screened out |
| LP | +1.39 ± 5.30 (0.40) | +12.2 ± 26.8 (0.72) | +1.44 ± 1.91 | yes, no, no | screened out |
| NLP | +25.72 ± 7.15 (0.0002) | +48.1 ± 35.1 (0.47) | +1.44 ± 1.91 | yes, no, no | screened out |

LBR6-wide-T against the lab file: +318.2 ± 36.7 bb/100 (A6 +328.3 ± 25.8), against the arms
+330 to +366. `post` (purify) changed 7,973,859 of 11,801,411 information sets, mean moved
0.230 (preflop 0.257, flop 0.251, turn 0.237, river 0.204).

What it shows:

- **The rules work end to end on a trained file.** BH makes four discoveries, every arm with N
  (their tables p values at most 0.0002); no arm survives because at these sizes the exploiter
  condition and the arena's no-worse bar can't be shown (SE(De) 18 to 35 against Te = 20, the
  arena's SE 2.2 against a 2 bb/100 margin). At the paid sizes both SEs are about a tenth
  (below), so the same figures would be read.
- **N carries the gain**: +26.1 ± 4.7 alone (Mark 3 on Kevin's Mac: +24.5 ± 2.8), and +24.3 to
  +24.9 with L, P or both beside it. It changes 2.1% of the hands, those where a raise that
  isn't all in was read as the menu's all in (compare.py's problem list there: all ins 100bb
  deep preflop with hands such as T9s, 33, AJo); maniacs +89.5 ± 24.3, mixed +32.8, lags
  +26.6, tags +21.8, the other three +3 to +6. L changes 0.2% of the hands (-0.55 ± 1.59 alone; nothing
  measurable). The arena can't see N or L here either (the figures for N, L and NL are equal,
  as are P's four).
- **Something systematic, for the paid screen to read and for Kevin: purification moves single
  tables both ways.** P alone: stations +60.3 ± 23.8, fish247 -32.2 ± 10.5 (z -3.1), lags
  -20.9 ± 12.0, nits -5.6 ± 4.2; pooled +1.3 ± 5.3. It changes 10.3% of the hands (12.2% with
  N). A 64M-iteration k10 file's mixed actions carry more noise than Mark 3's (1,024M
  iterations, k200), so purification may cost less there, but the sign at fish247 (247's bots)
  is the kind of cost rule 3's flags exist for. Not a problem of the run: the screen's per-table
  flags and its BH read exactly this on Mark 3, and P can't survive a table loss without a flag.
- **LBR6 pairs less on a trained file than on the stand-in**: correlation 0.88 for L, 0.72 for P
  and LP, 0.47 to 0.59 for the arms with N (N answers LBR6's all-ins differently, so the two
  readings part more often). On the lab file's sd a deal, SE(De) at the paid 50,000 deals is
  1.8 (L), 2.7 (P, LP), 3.2 to 3.6 (N, NL, NP, NLP); the stand-in's give 1.1 to 3.2. The
  exploiter condition needs SE(De) at most 5.6 for Te = 20 (`../README.md`, sizes): met with
  room, so an arm as hard to exploit as Mark 3 passes it almost surely.
- **The other SEs at the paid sizes**, scaled from these: tables pooled 0.28 (L), 0.82 (N),
  0.91 (P), 1.24 (NP, NLP); the arena 0.31 (P's four). The plan's expectations were about 1.1
  and 0.32.
- **Off the tree**: 0 in the arena for every file (as designed). At the seven training tables
  (G4's diagnosis, `offtree.sh`, 1,200 hands a table, B0 the baseline; `results/offtree-*.txt`)
  the lab file as built is off the tree at 2.5% (stations) to 45.7% (maniacs) of its
  decisions: fish247 4.7%, nits 5.2%, mixed 13.2%, tags 13.5%, lags 18.6%; nearly all after a
  raise read as all in, and more on later streets (maniacs' river 64%). With N and L: 0.1% to
  5.1% (maniacs 5.1%, mixed 2.9%, lags 2.4%, the other four at most 0.5%). So the tables test
  N and L where they act, and the arena (0 there) doesn't. Two of the 2,176 decisions at lags
  met a hand over in the abstract game but not at the table (0.14 chips behind), the known case
  the blueprint answers with a check.
- **Decision speed** (one thread, 2,210 decisions against the five bots; reported, never a
  gate): p50 0.027 to 0.034 ms, p95 0.037 to 0.051, p99 0.058 to 0.079, worst 0.23 to 2.9 ms,
  0 fallbacks, 0 violations of the 9,500 ms guard, for the lab file and every arm.
- **Memory**: the engine's peak 1.0 GB (`arena-P`, two files mapped), the Python steps 2.1 GB in
  use at most (`tables-P-mixed`).

## Projection of the paid run

**The tables step's cost, measured apart** (compare.py, 4 workers; `tools/compare.py` plays the
base's hands once, asks the arm at each decision, and replays 6 times only the hands where the
arm decides otherwise):

| Run | Hands | Hands that differ | Time |
| --- | ---: | ---: | ---: |
| lab, L at nits | 1,200 / 4,800 | 0 / 0 | 7.2 s / 8.4 s |
| lab, NLP at stations | 1,200 / 4,800 | 193 / 683 | 26.3 s / 66.5 s |
| stand-in, L at nits | 1,200 | 0 | 11.3 s |
| stand-in, NLP at stations | 1,200 | 306 | 46.7 s |

So a run starts in about 7 s (lab) to 11 s (stand-in, 5.9 GB mapped); each of the base's hands
costs about 1.3 ms of a worker; each hand that differs costs 0.34 to 0.40 s of a worker on the
lab file and 0.46 s on the stand-in (1.2 to 1.4 times, the price of Mark 3's size). Hands that
differ: 7.1% of the lab's 58,800 (L 0.2%, N 2.1%, P 10.3%, NP and NLP 12.2%), 13.1% of the
stand-in's 5,880 (its P changes almost every information set). G4 found a worker on the cloud
machine about as fast as one here (compare.py at 3.3 to 5.1 hands a second a worker there, 3.9
here, with B0 in the seat). An Axion core is a little faster than a thread here (Phase 7), not
counted.

| Step (c4a-highcpu-64) | Paid size | Basis: central; pessimistic | Central | Pessimistic |
| --- | --- | --- | ---: | ---: |
| Boot, Rust builds (`blueprint`, the bindings, `lbr6`), the bundle, Mark 3 from the bucket and its sha256 | | G4's 15 to 25 minutes | 0.35 h | 0.50 h |
| `post` (purify) and its sha256 | 5.9 GB | the stand-in here: 50 s and 6 s | 0.03 h | 0.05 h |
| `arena-*`, 7 | 1,000,000 deals (6M hands) each | gate 1's rate for Mark 3 on this machine, 250,000 hands a second, and 20 s loading; the stand-in's 800 hands a second a thread here | 0.09 h | 0.29 h |
| `tables-*`, 49 | 40,000 hands each, 64 workers | the stand-in's 13.1% of hands differ at 0.46 s each, 3 ms a base hand, 80% of the workers busy (the slowest share ends a run), 20 s start; twice the hands that differ, 40 s start | 0.95 h | 1.87 h |
| `lbr6-*`, 8 | 50,000 deals (300,000 hands) each, 64 threads | the stand-in's 7.9 hands a second a thread, P's arms 1.36 times faster (the lab file: 2.7 times), 90% of the threads busy (1,563 blocks of 32); 5 hands a second a thread | 1.27 h | 2.31 h |
| `latency-set`, `latency-*`, 9 | 2,000 deals, one thread | loading Mark 3, then 22,000 decisions at 0.03 ms | 0.05 h | 0.10 h |
| Summary, upload, power off | | | 0.05 h | 0.05 h |
| **Total** | | | **2.8 h** | **5.2 h** |
| **At $1.5133 an hour** (Spot, all in: the machine $1.4459, the IP $0.0025, the disk $0.0649) | | | **$4.22** | **$7.82** |

At the lab file's rates throughout (7.1% of hands differ at 0.34 s, LBR6 9.6 hands a second a
thread and P's arms 2.7 times faster) the run takes about 1.7 h, $2.56. A Spot preemption adds
a boot and at most the running step (an LBR6 reading, 11 to 17 minutes): about 0.64 h, $0.97.
The pessimistic case with one preemption is 5.8 h, $8.79.

## Files

`results/`: each part's summary as the job wrote it (`lab-summary.md` and `.json`,
`standin-summary.md` and `.json`, scratch paths replaced by `<scratch>`) and the off-tree
diagnosis (`offtree-built.txt`, `offtree-NL.txt`). The per-hand files, the LBR6 deal rows and
both strategy files stayed in the container.
