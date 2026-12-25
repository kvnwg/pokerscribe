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

## The same on a real Debian 12 ($0, 24 December 2026, 22:32 to 22:35 UTC)

**Passed, at the first try, with nothing changed in the job.** The line above, with the 200-group card tables (built anew, the same sha256 as the project's own), on main at 14caacf5. It took
2 minutes 41 seconds. `report-debian.json` has every figure.

| Step | What happened |
| --- | --- |
| Machine 1 | Measured 42,412 rounds a second, fixed the four lengths, trained past its first file, was stopped the way Google stops a Spot machine, and saved at 1,326,375 rounds |
| Machine 2, an empty disk | Went on at 1,326,375. After the second file it set the last two lengths again from the clock (40,111 rounds a second): 4,813,000 rounds instead of 5,089,000. All four files together trained for 118 of the 120 seconds planned |
| The end | Outcome `trained`, all four files in the bucket, the longest named for the exam, and the machine deleted itself |

**The system:** Debian 12.15 (bookworm) made with `debootstrap --variant=minbase` and entered with `chroot`, less than the rented machine's image has.

- **Installed as `tools/cloud/vm/startup.sh` does it, and nothing else for the job:** curl 7.88.1, Python 3.11.2, apt-transport-https, ca-certificates, gnupg, google-cloud-cli 596.0.2, build-essential 12.9 (gcc 12.2.0),
  and Rust 1.97.0 with rustup in `/opt/pscloud/rust`, not on the `PATH`. No Python packages. The engine was built there first with the startup script's own cargo line, in about a minute.
- **For the rehearsal's own script only:** git 2.39.5 and procps 4.0.2 (`ps`). Every call of the two was logged: two and one, all by `rehearse.py`, none by the job or the supervisor.

**What this still leaves out:** the rented machine is ARM and this one is x86. The startup script itself didn't run, only its installing commands by hand, and neither did systemd or `gcloud` (the bucket is a folder).

**What it can't show:** 64 threads, 100 GB of memory, the machine's real speed, and Google itself.

## The second start's kit ($0, 25 December 2026, 02:49 to 02:52 UTC)

**Passed, at the first try.** The same line with the 200-group card tables, on commit 2e280cb, Python 3.11, no `HOME`. `report-second.json` has every figure. New against the first kit, and all of it switched on here: the threads'
own copies of the busiest rows, the memory written before the first round, and one thread fewer than there are cores (3 of 4), as the speed test may ask for it.

| Step | What happened |
| --- | --- |
| Machine 1 | Read 12,338 rounds a second, fixed the four lengths, trained past its first file, was stopped the way Google stops a Spot machine, and saved at 384,201 rounds |
| Machine 2, an empty disk | Went on at 384,201. After the second file it set the last two lengths again from the clock (11,194 rounds a second): 1,303,000 rounds instead of 1,481,000. All four files together trained for 114 of the 120 seconds planned |
| Every start of the trainer | Four on machine 1 and 2 together after the first one. Each was told how to share and wrote its memory first, also the one that came back from the bucket |
| The end | Outcome `trained`, all four files in the bucket, the longest named for the exam, and the machine deleted itself |

The container was busy with another check at the same time, so the speeds are low and say nothing. **The three numbers of the speed test** went in on a trial copy (48 threads, memory first, 100,000 rounds a second): the config followed, all tests of the
kit still passed, and `launch --dry-run` showed run `hands-file-2`, a 500 GB disk and a stop after 3 hours 57 minutes for $6.15, with the first start's settings lying beside it.
