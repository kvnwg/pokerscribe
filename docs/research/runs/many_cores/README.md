# The trainer on many cores ($0, 25 December 2026)

**The full-size training ran at a quarter of its planned speed on 64 cores and stopped itself. The trainer has a new way for its threads to share the busiest rows. On 4 cores it cuts the waits to a
fifteenth, loses no update, changes nothing on one thread and costs 4% of the speed. Its threads play from slightly old numbers: that costs strength in very short runs, and in the full-size one at most 0.02 bb/100 (estimated), or about 0.1 if the loss stops fading, which the last check can't rule out. Whether it is fast on 64 cores is not known: 4 cores can't show it.** The speed test on the real machine is ready (`PLAN.md`, `LAUNCH.md`, cap $1.50).

## What happened

37,329 rounds a second from the first report to the last, where 155,000 were planned. A thread waited 4.2 times a round for a row that another one held. Only 1 of 22 GB in use was in huge pages.

| Guess | What speaks for it | Settled by |
| --- | --- | --- |
| **1. The busiest rows.** Every traversal passes the first decisions before the flop, and a thread locks a row to add to it | The waits. And a sum: such a row is 200 groups by 3 to 5 actions by 12 bytes, 7 to 12 KB, and it moves from core to core each time. At an estimated 5 to 10 millionths of a second for that, no more than 100,000 to 200,000 threads a second can pass one row, and a round passes the first ones several times. **So a better lock alone can't be enough** | The profile, and today's way on 32 threads against 64 |
| **2. No huge pages.** The arrays are read before they are written. On Linux 6.1 the first write after a read then splits the page (changed in 6.13) | Tonight 1 GB of 22. **The same code gets 6.7 GB of 8.2 on this container's Linux 6.18** (measured). But the page faults, about 1,450 a second, are far too few to explain a factor of four | Today's way with memory written first |
| **3. A thread taken off its core while it holds a busy row** | Nothing yet | Today's way on 62 threads, and the count of such cases |

Nothing else that all threads write to was found in the traversal's code.

## What was built

All of it is off unless the config asks for it: `"sharing": {"patient": true, "merge_every": 64}` and `"written_first": true`.

| | |
| --- | --- |
| **Copies** (`engine/crates/cfr/src/copies.rs`) | Each thread counts what it passes over 64 rounds, and copies the points it passes at least once in 8 rounds: 250 to 350 of them. It reads and adds to its own copies, and merges them into the shared rows every 64 of its rounds, under the row's lock |
| **How old a number can be** | A row lacks at most what the other threads did since their last merges: 64 threads by 64 rounds, 4,096 rounds. At the start never more than a sixteenth of the training so far: with 64 threads the full 64 rounds are reached at round 65,536, in the first second |
| **Locks** | A waiting thread looks less and less often, up to a few millionths of a second apart. 32,768 locks, not 4,096: most of the waits that were left came from two different points sharing one |
| **Memory written first** | The system backs all arrays before the first round, 99.0 GB for the full-size game: about 101 GB in use from the start, on a machine of 134.8. A run that comes back from a checkpoint does it too |
| **Fewer threads than cores** | `threads` in the spec was always free in the trainer. The training's kit insisted on all cores and no longer does |

**What did not change:** one thread is bit for bit as before; checkpoints and strategy files keep their format, and a restart may change the way of sharing.

**No update is lost.** The copies are merged before the threads stop, and a discount, a save, a strategy file and a stop all happen after that. The tests compare every whole number that any thread added with what the
rows hold: after stretches of 1 to 5,000 rounds and of 3 ms, with 1 to 8 threads, across a save and a resume, after a real SIGTERM, for five ways of sharing. They notice one missing update in 15,000: with the last merge left
out, with the merge's lock left out, and with an update added twice, they fail.

## Speed on 4 cores

The full-size game (`six-mwi`, 200 card groups, 128 hands a deal), on numbers warmed up for 20 seconds, legs of 7 and 8 seconds in the order today, new, new, today. Huge pages off, because the arrays don't fit in this container's
memory. The machine is shared: the same leg varies by up to a third on one thread, by 4% on four.

| Threads | Today, rounds a second | The new way | | Waits a round, today | The new way |
| --- | --- | --- | --- | --- | --- |
| 1 | 3,066 | 3,004 | the same run, bit for bit | 0 | 0 |
| 2 | 4,800 | 4,360 | -9% | 0.09 | 0.01 |
| 4 | 8,751 | 8,403 | -4% | 0.30 | **0.02** |

**So on few cores the new way costs 4 to 9%.** There is no queue to cure there, and copying and merging is extra work. Its worth on 64 cores is a guess from the waits until the speed test has run.

## The same strength

`strength.sh`: two trainings each way of 5 million rounds, on 4 threads, today's tree with 20 card groups. The new way merges every 1,024 rounds there, so its numbers are as old as on 64 threads that merge every 64. **But the run is 220 times shorter than the
full-size one, so an old number costs far more in it (the next part).** It is a hard test, not a copy of the real run.

**By the rule written before the runs, the new way costs strength at this length: 0.19 ± 0.06 bb/100, 3.3 errors.** The matches against the stranger alone couldn't see it.

| Over the same stranger, bb/100 | First training | Second | Mean |
| --- | --- | --- | --- |
| Today's way | +0.92 ± 0.18 | +1.01 ± 0.18 | +0.96 ± 0.13 |
| The new way | +0.92 ± 0.18 | +0.65 ± 0.18 | +0.78 ± 0.13 |
| New minus today | | | -0.18 ± 0.18 |

| The new way against today's, bb/100 (AIVAT) | |
| --- | --- |
| First against first | -0.26 ± 0.11 |
| Second against second | -0.21 ± 0.11 |
| First against second | -0.27 ± 0.11 |
| Second against first | -0.03 ± 0.11 |
| **All four** | **-0.19 ± 0.06** |

The errors count the luck of the deals, not how two trainings of one kind differ, and there are only two of each. The size is what the next part expects at 1,221 changes.

The two sets of card tables, about 2 minutes each on 4 cores (the same settings give the same tables). Checksums: river `e04a24ac1213e8b3`, turn `481a3ad62fd807bb`, flop `52128d45eb23640c`; the stranger's `237f270643efee18`, `d62c23781e7b872a`, `6472f35134f55a64`.

```bash
abstraction-build build --out k20 --buckets 20 --threads 4                      # seed 1, the default
abstraction-build build --out k20s --buckets 20 --seed 1317807 --threads 3      # the stranger's
```

## What a lag costs

A thread plays from copies that lack the others' last rounds. **What that costs hangs on one number: how many times the busiest rows' strategies can change in a run, which is rounds / (threads x rounds between two merges).** Measured on a
toy game, where the distance to perfect play can be computed (two-player Leduc, the full-size run's discounts and floor). The threads take turns there (`Mccfr::take_turns`), so the lag is exact and no busy machine can change it. The figure is how much
further from perfect play a run ends than today's way, the average of 4 to 8 seeds:

| Changes in the run | 64 threads, 100,000 rounds | 400,000 | 1.6 million |
| --- | --- | --- | --- |
| 98 | 0.359 (merging every 16 rounds) | 0.339 (every 64) | |
| 391 | 0.103 (every 4) | 0.105 (every 16) | 0.101 (every 64) |
| 781 | | 0.054 (every 8) | |
| 1,562 | 0.019 (every 1) | | 0.031 (every 16) |
| 3,125 | | | 0.017 (every 8) |
| Today's way itself, from perfect play | 0.064 | 0.038 | 0.021 |

- **The same number of changes costs the same**, whatever the length and the lag. Four times as many changes leave a bit more than a quarter of the cost: about 40 divided by the changes, a little more in the longest runs.
- **4 threads cost about three quarters of what 64 cost** at the same number of changes. So the strength check above is a little kinder than the real machine.
- **The full-size run makes 272,000 changes** (155,000 rounds a second for two hours, 64 threads, merging every 64 rounds). Drawn on from the table, that costs 0.00015 to 0.00025 on the toy game, a hundredth of what today's way lacks after the longest run here. This goes 87 times past the longest run
  measured.
- **The first moments don't matter.** At most a sixteenth of the training so far may be missing. With a 256th instead, a run of 800,000 rounds ends in the same place (0.0310 and 0.0312; 0.0457 and 0.0455): the discounts wipe that phase out. So the sixteenth stays.

**In poker too** (`lag.sh`, `lag.py`): 64 threads that take turns on 4 cores, so the lag is the real machine's, for 5 million rounds as above. Each file against the same stranger:

Done twice, with two strangers and other trainings of today's way, the second half by the manager on another machine. So there are two trainings for each lag:

| Merging every | Changes in the run | Loses to today's way | The second half | Mean, ± 0.17 | The same loss in the full-size run |
| --- | --- | --- | --- | --- | --- |
| 1,024 rounds | 76 | 1.38 ± 0.23 | 1.51 ± 0.26 | **1.44** | 0.0004 to 0.024 |
| 256 | 305 | 0.63 ± 0.23 | 0.50 ± 0.26 | **0.57** | 0.0006 to 0.019 |
| 64 | 1,221 | 0.19 ± 0.23 | 0.16 ± 0.26 | 0.18 | 0.0008 to 0.012 |

So the loss is real in a short run and fades as the changes grow, here too: four times as many leave about a third of it. The last column (estimated) lets it fall from there as 1 / changes, as the toy game nearly does, or only as 1 / their root, which is slower than anything measured here.
**If it keeps falling, the full-size run loses at most about 0.02 bb/100**, too little for any test here to see. The weak point: this goes 223 times past the most changes measured, and a small part of the loss that never fades would look the same up to here.

**Does the loss fade? By the rule fixed beforehand yes, but narrowly: 0.10 ± 0.06 is left with 19,531 changes.** The same trainings on 4 threads, merging every 64 rounds as the real run does, in four matches against today's way (added after the matches above were read). The rule: a loss that fades is 0.05 or
less there, one that doesn't stays at 0.19, and the line between them is 0.12.

| Merging every 64 rounds against today's way, bb/100 (AIVAT) | |
| --- | --- |
| First against first | -0.13 ± 0.11 |
| Second against second | -0.06 ± 0.11 |
| First against second | -0.16 ± 0.11 |
| Second against first | -0.05 ± 0.11 |
| **All four** | **-0.10 ± 0.06** |

This doesn't settle it: it is 1.8 errors from no loss at all, and 1.6 errors from a loss that hasn't faded. Both sets of matches were played against the same two trainings of today's way, so a lucky pair of those would show as a loss in both. **What is at stake is about 0.1 bb/100**: if none of
these 0.10 faded any more, that is what the full-size run would lose, in place of 0.02 at most.

**Merging more often is cheap on 4 cores** (the full-size game, legs of 7 seconds, two each and noisy): every 64 rounds 8,300 rounds a second, every 16 7,850, every 8 8,300, every 4 7,400; the waits rise from 0.02 a round to 0.04, 0.06 and 0.09, today's way has
0.30. On 64 cores each busy row would be merged 2,400 times a second at 64 rounds, 9,700 at 16, 19,400 at 8, and at an estimated 5 to 8 millionths of a second each it would be locked 2%, 6% and 12% of the time. **So 16 and probably 8 should fit, and the speed test times both**:
the training takes the fewest rounds within 3% of the best speed (`PLAN.md`).

## The training after this test

**Its kit is built** (`../trainer_hands/full_size/`, "The second start: what changed"): the new way of sharing, one stop of 78,000 rounds a second, a name of its own and a cap of $6.15. Four numbers are missing, and
nothing launches without them. After the speed test one step takes them from its results:

```bash
cd ~/pokerscribe && python3 docs/research/runs/trainer_hands/full_size/prepare.py numbers ~/many-cores-2/results
```

If the test says "ask the owner first", the figures for that question are in the same `PLAN.md`, "If the machine is slower than planned".
