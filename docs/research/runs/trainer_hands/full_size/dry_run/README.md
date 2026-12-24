# The dry run ($0, 24 December 2026)

The whole job with 128 hands a deal, on the real engine and under the real cloud supervisor, in a container with 4 threads. The game was a
small one (`six-test`) with R+'s card tables, the trainings 15 seconds to 2 minutes long, the matches a few thousand deals. So nothing here says how strong or
how fast the real run is. `report.json` has every figure. The rehearsal ran with Python 3.11, no `HOME` and only the system's folders in the `PATH`.

```
env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin python3.11 docs/research/runs/trainer_hands/full_size/dry_run/rehearse.py --root DIR --tables K200 --menu six-test
```

| Step | What happened |
| --- | --- |
| Machine 1 | Read the speed over a first stretch, saved, fixed the four lengths and trained on. Past the first file it was stopped the way Google stops a Spot machine, and saved at 293,696 rounds |
| Machine 2, an empty disk | Took the checkpoint, the first file and the logs back from the bucket, went on at 293,696 and trained in three legs. After each leg the files so far played the stand-in for R4, both ways round, and training went on from the leg's own checkpoint |
| The end | Outcome `trained`, all four files in the bucket, the longest named for the exam, and the machine deleted itself |

**Two rehearsals before this one stopped at the end, on a check of the rehearsal itself**, not of the job: it expected one restart where three legs make more. In the second of them the stop
fell into the first early look's matches. The new machine went on from there and trained nothing twice.

An early look that stops the run is practised on a stand-in program only (`tools/hands_file/tests/`). In the dry run the looks allow everything, because files of a few seconds can be anywhere beside the stand-in.

**Not done: a rehearsal on a real Debian 12**, the rented machine's system. This container is Ubuntu 24.04 with Debian 12's Python version (3.11), and it couldn't unpack a Debian. The job under this one
was reviewed for that (`../../../big_tree/REVIEW.md`): it needs only its engine and Python's standard library. Whoever has a machine with Docker should run the line above once in `debian:12` before a launch.

**What it can't show:** 64 threads, 100 GB of memory, the machine's real speed, and Google itself.
