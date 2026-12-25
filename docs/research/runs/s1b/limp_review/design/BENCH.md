# Item 8's benchmark: two arms at once, or one after the other? (19 Dec 2026, $0)

Pre-registered in `PREREG.md`, section 3 (commit 2245690, before any run). Read once by
`analyze_bench.py` (`results/bench.txt`); the cost arithmetic is `cost.py`
(`results/cost.txt`). One cloud session's container, 4 vCPUs, 15 GB: **$0**.

## In plain words

- **Training two blueprints at once on one machine is not cheaper.** Splitting the machine's
  cores between two trainings gets the same total work done as giving all the cores to one
  training and then the other: 5% and 7% more in the two rounds, inside the pre-registered ±5%
  band in one of them, so "no measurable difference". Running both with all cores each (8
  threads on 4 cores) is 4% to 5% worse.
- **It does need twice the memory**: the two trainings share nothing.
- **So the cheapest way to get matched readings** is to train the two arms one stage at a
  time on the same machine (S to 1,024M, then L2 to 1,024M, read both; on to 2,048M; and so on).
  It costs the same compute as training them together, holds one arm in memory at a time, and
  fits the cheaper 128 GB machine.
- **L2 is a little slower to train than S**: about 1.13 to 1.22 times S's time an iteration at
  lab scale, probably about 1.1 at full scale.
- **Cost of the full-scale comparison** (S and L2, one seed each, to 4,096M, every reading,
  BR6): about **$17.5** central, $24 slow. A second seed each adds about $14 to $19. Training the
  winner on to 16,384M adds about $15 to $19.

## 1. The result

The arms are the crossover's lab spec with dense storage (k10, `six-lean`, 100bb, no pruning, the
full average): S_b (the small blind only) and L2_b (`limited:co+btn+sb:2`). Phase 1 trained each
alone to 16M; phase 2 trained each on from copies of those folders, alone and together, twice, in
mirrored order. L2_b's increment (7.1M against S_b's 8M) came from phase 1's speeds, so alone the
two take about the same time.

| | Round 1 | Round 2 |
| --- | ---: | ---: |
| S_b alone, 4 threads (it/s) | 30,050 | 30,539 |
| L2_b alone, 4 threads | 24,245 | 25,358 |
| Together, 2 threads each: S_b / L2_b | 15,393 / 12,943 | 15,055 / 14,691 |
| **Efficiency E(Q3)** | **1.046** | **1.072** |
| Makespan together / one after the other | 0.970 | 0.970 |
| Together, 4 threads each (oversubscribed): E(Q4) | 0.965 | 0.945 |
| Makespan, Q4 | 1.033 | 1.057 |

**The rule** (E(Q3) >= 1.05 in both rounds is "cheaper together", <= 0.95 in both "costlier"):
1.046 and 1.072, **no measurable difference**.

**Memory, checkpoints, exports:**

- Peaks: S_b 3.37 GB, L2_b 3.55 GB, alone or together. Together they sum (6.9 GB): nothing is
  shared.
- Longest checkpoint save (1.9 GB): 1.7 to 2.4 s together, 1.7 to 2.0 s alone. Export: 0.9 to
  2.2 s either way. No contention measurable at this size.
- L2_b's tree and strategy file are 1.05 times S_b's (0.337 against 0.321 GB), as `limp_remedies`
  counted.

**rho(L2)**, S's speed over L2's at four threads alone: 1.134 (phase 1, 8M to 16M) and 1.222
(phase 2, from 16M). Phase 1 shared the container with nothing else either; the spread is the
container's run-to-run noise plus the stage.

**Caveat on round 2's Q3**: L2_b finished first (at its higher speed that round), so S_b ran its
last ~50 s with the machine half idle, which flatters its average a little. Round 1 had the
opposite order. Both rounds' makespan ratios are the same (0.970).

**A deviation, recorded**: phase 2's first start (19:15 UTC) deleted the 16M strategy file from
each copy. The trainer trained S_b to 24M and then failed, because it measures the change from the
previous stage's file. Nothing from phase 2 had been read. The script was fixed (commit 1cf20b7;
the copy keeps the file), the failed row left in `results/bench.jsonl` (exit 1, left out by the
analysis), and phase 2 rerun from the start; the rerun's rows carry `attempt: 2`.

## 2. What transfers to full scale

The lab has 4 x86 vCPUs and a k10 table of 3.4 GB; full scale has 64 Arm vCPUs and k200 tables
of 35 to 37 GB. What carries over:

- **The per-thread speed does not depend on which process the thread belongs to.** S_b did
  7,500 to 7,700 iterations a second a thread with 4 threads alone and with 2 threads beside L2_b.
  MCCFR here is bound by memory latency on random reads of a table far larger than cache; two
  processes add no contention that one process with the same threads does not have. Nothing in
  this points to a different answer at 64 threads, but 64-thread scaling itself is not measured
  here.
- **Memory adds.** At full scale (`PLAN.md`, section 4): S's dense layout 35.5 GB, its export
  peak about 52 GB (the dense bench measured 29.1 GB at 64M, resident 9.2 GB in training); L2
  1.05 times that, about 37 GB and 55 GB.
  - **Together**: about 73 GB of dense tables at full allocation, plus one export at a time
    (+17 GB) if the job serializes them: about 90 GB. It fits the 128 GB c4a-highcpu-64 only
    with serialized exports and staggered checkpoints; two exports at once (about 107 GB plus the
    system) would be too close. A 256 GB c4a-standard-64 fits easily (its Spot price checked at
    launch).
  - **Interleaved by stage**: one arm in memory, peak about 55 GB. Fits the c4a-highcpu-64.
- **Checkpoints**: 35.3 GB in 41 to 45 s (the dense bench). Two at once on one disk would
  roughly double that, further past Spot's 30-second notice; interleaving avoids it.
- **Switching arms** (interleaved): a checkpoint save and a load, about 1.5 to 2 minutes, six
  switches to 4,096M: about 0.2 hours, under 2% of the training.
- **Evaluation** does not depend on how the arms were trained: the readings run on the stage
  files with training paused, as Route L's did. A0 read 11 conditions on 64 vCPUs in 18 minutes;
  the matched readings of two arms at one stage are about that size.

**Verdict for item 8: train the arms interleaved stage by stage on one c4a-highcpu-64.** Same
compute as training together, half the memory, no checkpoint contention, the cheaper machine,
and matched readings at every stage.

## 3. One seed per arm?

The crossover's three runs an arm give the spread of a single run's gap (Vlm minus C, its
evaluation noise included): about 0.6, 0.8, 0.8 and 1.3 bb/100 at 256M, 512M, 1,024M and
2,048M (the SE of the three-run mean times the square root of 3). With an evaluation SE of about
0.6 for one run's gap, one arm's training spread sigma_t is about 0.1 to 0.8 bb/100 (three runs
pin it loosely).

- **A file**: the rules judge a file on its own readings (evaluation SE only), so one seed per
  arm is enough to decide which file becomes the base.
- **A tree (the architecture)**: one seed each gives SE_arch = sqrt(0.45² + 2 sigma_t²), about
  0.5 to 1.2 at 120,000 hands a table.
  - If the true L2 - S gap is +2, the sign comes out right with probability about 0.95 to 0.998,
    but a 2.5 SE_arch claim only about 0.2 to 0.6 of the time.
  - So one seed each, with a second seed each only when the first gap is ambiguous
    (0 < x < 2 SE_arch). From the gaps item 9 expects (+1.5 to +3.5), with the exploiter trigger
    beside it, that is about 0.3 to 0.4 of the time (0.4 is used for the cost).

## 4. Cost (`cost.py`)

Speeds: S 410,000 iterations a second central, 330,000 slow (`PLAN.md`, dense, unpruned, 64
vCPUs). L2: S's divided by rho, central 1.094 (the lab's 1.178 shrunk by Route L's own lab to
full-scale ratio, 0.53), slow 1.222 (the lab's larger, unshrunk). Checkpoints 4% of training.
Overheads: boot 0.5 h; readings 0.3 h at 1,024M and 2,048M and 1.0 h at 4,096M (four times the
exploiter deals, the repeat); BR6 1.4 h; uploads 0.5 h; preemptions 1.5 (central) or 4 (slow) at
0.6 h.

| c4a-highcpu-64, $1.60 an hour | Central | Slow |
| --- | ---: | ---: |
| S and L2, one seed each, to 4,096M, every reading, BR6 | 10.9 h, **$17.5** | 15.3 h, $24.4 |
| A second seed each | +8.6 h, $13.7 | +11.8 h, $18.8 |
| The selected arm on to 16,384M | +9.7 h, $15.5 | +12.0 h, $19.1 |

On a c4a-highmem-64 ($2.42) everything is 1.5 times dearer: no reason to use it when the arms
are interleaved.

| Total | |
| --- | --- |
| **Minimum** | $1.6 (the calibration stop); $3.7 (a futility stop at 1,024M) |
| **Expected** | $23.0 for the comparison (with a second seed 0.4 of the time); $38.5 with the winner on to 16,384M |
| **Maximum** | $62.4 (slow, a second seed, the winner to 16,384M); $84.0 with a remedy arm |

Suggested caps, each to Kevin separately: **the comparison $45** (two arms, a second seed
included; $65 with a remedy arm), **the continuation $25**. Both are over $10, so each needs the
free check and an independent review first (safeguards 2 and 4).
