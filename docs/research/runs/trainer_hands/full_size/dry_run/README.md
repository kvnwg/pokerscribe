# The dry run ($0, 24 December 2026)

The whole job with 128 hands a deal, as changed after the review, on the real engine and under the real cloud supervisor, in a container with 4 threads. The game was a
small one (`six-test`) with R+'s card tables, the trainings 30 seconds to 2 minutes long, the matches a few thousand deals. So nothing here says how strong or
how fast the real run is. `report.json` has every figure. The rehearsal ran with Python 3.11, no `HOME` and only the system's folders in the `PATH`.

```
env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin python3.11 docs/research/runs/trainer_hands/full_size/dry_run/rehearse.py --root DIR --tables K200 --menu six-test --minutes 0.5,1,1.5,2
```

| Step | What happened |
| --- | --- |
| Machine 1 | Read the speed over a first stretch, saved, fixed the four lengths and trained on. Its first file played the stand-in for R4. In the training after that it was stopped the way Google stops a Spot machine, and saved at 1,541,108 rounds |
| Machine 2, an empty disk | Took the checkpoint, the first file and the logs back from the bucket, and went on at 1,541,108. After the second file it set the third and fourth length again from the clock (44,822 rounds a second, not the 49,192 of the start): 5,422,000 rounds instead of 5,903,000. All four files together trained for 119 of the 120 seconds planned |
| The end | Outcome `trained`, all four files in the bucket, the longest named for the exam, and the machine deleted itself |

**It found a fault that the paid run would have had.** The first look is now at the first file, so the first leg of the training has no file before its end. The job asked for that with an empty list of
stages, and the engine refuses one. After 12 minutes of training the paid machine would have failed, started again three times and ended with nothing. The stand-in program of the tests had
accepted it. Now the job asks in words the engine takes, the stand-in refuses what the engine refuses, and a test holds it.

**What it doesn't rehearse is a Spot stop that keeps the disk** (`TERMINATION_ACTION=STOP`). The second machine here starts empty, which is the harder case. The other one has worked once in a paid run
(`../../../s1b/searcher_check/RESULTS_RPLUS.md`).

A stop by an early look or by a slow speed is practised on a stand-in program only (`tools/hands_file/tests/`). In the dry run the looks and the speeds allow everything, because files of a few seconds can be anywhere beside the stand-in.

**Not done: a rehearsal on a real Debian 12**, the rented machine's system. This container is Ubuntu 24.04 with Debian 12's Python version (3.11), and it couldn't unpack a Debian. The job under this one
was reviewed for that (`../../../big_tree/REVIEW.md`): it needs only its engine and Python's standard library. Whoever has a machine with Docker should run the line above once in `debian:12` before a launch.

**What it can't show:** 64 threads, 100 GB of memory, the machine's real speed, and Google itself.
