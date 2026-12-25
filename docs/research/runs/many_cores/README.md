# The trainer on many cores ($0, 25 December 2026)

**The full-size training ran at a quarter of its planned speed on 64 cores and stopped itself. The trainer has a new way for its threads to share the busiest rows. On 4 cores it cuts the waits to a
fifteenth, loses no update, changes nothing on one thread and costs 4% of the speed. Whether it is fast on 64 cores is not known: 4 cores can't show it.** The speed test on the real machine is ready (`PLAN.md`, `LAUNCH.md`, cap $1.50).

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
| **Fewer threads than cores** | `threads` in the spec was always free in the trainer. The kit's job insists on all cores: see below |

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

Running (`strength.sh`): two trainings each way of the same length, against a stranger and against each other. The new way merges every 1,024 rounds there, so on 4 threads its numbers are as old as on 64 threads that merge every 64.

## The training after this test (a proposal, nothing is launched)

What should change in `../trainer_hands/full_size` once the speed test says "train as planned". Lengths, matches and looks stay.

| What | Now | Then | Why |
| --- | --- | --- | --- |
| `training.trainer` | | `"sharing": {"patient": true, "merge_every": 64}` and, if the test says so, `"written_first": true` | They aren't part of the training's spec, so a restart takes them again |
| `spec.training.threads` | 64 | What the test says | `tools/big_tree/job.py` refuses anything but all cores: "is" has to become "at most". `cores` stays 64, for the matches |
| The stop at minute 12 | 40,000 | **78,000** | 40,000 was low because the only earlier run had begun at a third of its later speed. The speed test shows how a fresh start goes. Below 78,000 the second stop would end the run anyway, $1.84 later |
| The stop after the second file | 78,000 | 78,000 | |
| The four lengths | 30, 60, 90, 120 minutes, by the clock | The same | |
| `speed` in `tools/hands_file/make_config.py` | 155,000 | The test's figure if it is more than 15% away, otherwise the same | It sets the discounts (27% of the rounds expected) and the most rounds |
| Memory | Up to 99 GB, slowly | About 101 GB from the start with memory written first | `TRAINER_MEMORY_GB=110` still holds, and no match runs beside the trainer |
| `RUN_NAME` | `hands-file-1` | `hands-file-2` | The first run's cost and its files stay apart |
| `BUDGET_USD` | 7.00 | **6.15** | $0.84 of the $7 is spent |
| `DISK_SIZE_GB` | 520 | 500 | The project's limit, already on another branch |

**With $6.15 there is less room for a Spot stop.** At 155,000 rounds a second the run costs about $5.08, and the machine keeps its last 30 minutes ($0.78) for uploads. That leaves about $0.29, 11 minutes. A Spot stop loses 6 to 40.
So after a bad one the fourth file would be missing, and the third doesn't sit the exam (`../trainer_hands/full_size/LAUNCH.md`). At 180,000 or more nothing gets cheaper either: the lengths go by the clock.
