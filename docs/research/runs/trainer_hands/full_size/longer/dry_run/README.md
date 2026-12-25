# The dry run of going on ($0, 25 December 2026)

**Passed, with the final engine and nothing changed in between.** The whole job on the real engine under the real cloud supervisor, in a container with 4 threads. The game is a small one (`six-test`) with the real 200-group card tables, every stretch is 42 seconds instead of 80 minutes, and the matches are 4,000 deals. So nothing here
says how strong or how fast the real run is. Python 3.11, no `HOME`, only the system's folders in the `PATH`, on the merge with main (`af834e7f`).

```
env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin python3.11 docs/research/runs/trainer_hands/full_size/longer/dry_run/rehearse.py --root DIR --tables K200 --menu six-test
```

| Step | What happened |
| --- | --- |
| The first run | 400,000 rounds at 100 units a big blind, with its file, its checkpoint and its log in its own folder of the bucket. Checkpoint and log were copied as `LAUNCH.md`, step 3, does it |
| Machine 1 | Started at round 400,000, not at 0, and turned the numbers into the new unit once. Measured the speed, wrote its first file, played it, went on, was stopped the way Google stops a Spot machine, and saved at 1,041,754 rounds |
| Machine 2, an empty disk | Took everything back from the bucket and went on at 1,041,754. Two more files, each with its matches |
| The end | Outcome `trained`, three files in the bucket, the last named for the exam, the machine deleted itself. The first run's folder is untouched, byte for byte |

**The machine got slower while it trained**, because something else ran on it. Two stretches ran over their time by more than the allowed quarter. Each was told to save, and its file was written right there: at 1,024,000 rounds instead of 1,088,000, and at 1,524,000 instead of 1,548,000. That is the stop rule of `../../LONGER.md`, part 4, at work.

**The same with no time to spare** (`--over 1.0001`): all three stretches ran out of their time, and all three files were written where the training stood. `report-out-of-time.json`.

**The same with too little time at the end** (`--room 3.1`, the minutes by which all training must be over): the last stretch got 28 seconds instead of 42, and its file was written, played and kept all the same. In the paid run that is what lost time after Spot stops does. `report-short-of-room.json`.

**What it doesn't show:** a checkpoint of 99 GB, 62 threads, 128 GB of memory, the real bucket's speed, and a Spot stop that keeps the disk. The stops for a slow start and for a file that brings nothing are tested on a stand-in program only (`tools/going_on/tests/`). Here every speed and every gain is allowed.

**The engine's own tests** (25 December, after the merge with main): all tests of `cfr` and `blueprint` that `rust.yml` runs pass, and so do the five of the new trainer that need built card tables, among them the one that goes on from another run's checkpoint (`every_hand.rs`, with 20-group tables). The other slow tests weren't run here.
