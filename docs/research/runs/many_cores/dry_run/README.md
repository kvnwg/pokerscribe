# The dry run ($0, 25 December 2026)

**Passed.** The whole job on the real engine and under the real cloud supervisor, on 4 cores, with card tables of 20 groups a street (9.9 GB of numbers instead of 99) and legs of a tenth of the length. Python 3.11, no `HOME`,
only the system's folders in the `PATH`, and Rust. `report.json` has every figure; none of them says anything about 64 cores.

```
python3.11 docs/research/runs/many_cores/dry_run/rehearse.py --root DIR --tables K20
```

| Step | What happened |
| --- | --- |
| Machine 1 | Did the first two starts and was stopped in the third, the way Google stops a Spot machine |
| Machine 2, an empty folder | Took the lines back from the bucket, did the third start again and the other two, wrote the summary and deleted itself |
| The count | Every regret and every strategy that the threads added was in the shared rows: **none lost** |
| The profile | `perf` ran and gave a table with readable names |

**What it found**, all put right: the paid run's settings step would have failed, because a rule in `.gitignore` had kept `many-cores.json` out of the repo; the profile couldn't have shown time spent waiting for a lock, because the
compiler had folded the waiting into its callers; a profile made before a Spot stop was lost with the machine; and the count was wrong after a change of threads, which would have looked like lost updates.

**Not rehearsed:** installing `linux-perf` on Debian 12 (here `perf` was already there). The package exists for the machine's system and processor, 2.8 MB. If it can't be installed, the job goes on without the profile, which a test covers.
