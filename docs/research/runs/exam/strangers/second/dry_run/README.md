# The dry run ($0, 24 December 2026)

The whole job from nothing, on the real engine and under the real cloud supervisor, in a container with 4 threads. The game was a small one
with 10 card groups, 24 million iterations and tiny matches. So nothing here says how strong the new file is or whether it is a stranger.
`rehearse.py` lists what stood in for what. `report.json` has every figure.

```
python3 docs/research/runs/exam/strangers/second/dry_run/rehearse.py --root DIR --tables K10 --stranger K10E
```

| Step | What happened |
| --- | --- |
| Machine 1 | Took R+'s stand-in from the other run's folder, built the exam program, trained past the half-way file, then was stopped in the training the way Google stops a Spot machine. It saved at 12,187,986 iterations |
| Machine 2, an empty disk | Took the checkpoint, the half-way file and the logs back from the bucket and went on at 12,187,986. It wrote the last file, played both matches and was stopped between two tables of the thinking step |
| Machine 3, an empty disk and no engine source | Didn't train again. Kept the finished tables, played the rest, wrote the outcome, played the half-way file's matches, wrote the summary and deleted itself |
| `prepare.py result` | Printed the outcome from the files: `NOT A STRANGER`. On this toy the thinking step read +6.23 ± 1.96, at best +10.07 |
| `prepare.py exam` | Refused to write `file.json`, as it must |

It took just over 6 minutes, with the build. **This is the last of three runs**, on the final code (`2f4c52e2`): after the second mark was
changed, and with the exam program as main has it since #341. The run before it, on the first mark, passed the same way.

**The first try found one bug, now fixed.** It stopped on machine 2 before the thinking step's first table was done. The `exam` program is built once and
comes back from the bucket on every later machine, but without the right to be run as a program. So any Spot stop would have ended the paid
run there. Now the job sets that right each time (`tools/fast_trainer/stranger.py`, `builds`). A test holds it
(`test_a_stop_goes_on_where_it_was`): it fails without the fix.

**Also checked at $0**, with made-up account names: `prepare.py settings`, `sources` and `cards`, tools/cloud's check of the settings (no
complaints) and its `launch --dry-run` (c4a-highcpu-64, Spot, $1.52 an hour, $4.00 stops it after 2 hours and 37 minutes). With a made-up
`file.json`, the exam's own command seats this stranger.

**On a bare machine** the job was tried a second time, by the session that coordinates this work (03:33 to 03:39 UTC, code at `d7654f8f`,
before the second mark was changed): Debian 12, Python 3.11.2,
no `HOME`, systemd's own `PATH`, Rust only in `/opt/pscloud/rust`. The trainer was built there as `startup.sh` does it (54 seconds on 4 cores). Then the job ran once from nothing to
the end in 5 minutes, exit 0: the sources, the exam program's build, one training with both files, the matches of both files and the five
tables of the thinking step (300 sessions in all, +4.21 ± 2.49, `thinker-gets-through` by either mark). That check had no bucket, no stop and no second
machine. The dry run above has all three.

**What none of this can show**: 64 threads, 35 GB checkpoints, the machine's real speed over a whole training, and Google itself.
