# The dry run ($0, 23 December 2026)

The whole job, on the real engine and under the real cloud supervisor, in a container with 4 threads. The
code was this branch on main with parts 1 and 2, as the launch will have it. The game was a small one with 10 card
groups, the sizes tiny and the bars wide open. So nothing here says how strong or how fast the new trainer
is. `rehearse.py` lists what stood in for what; `report.json` has every figure.

```
python3 docs/research/runs/fast_trainer/full_size/dry_run/rehearse.py --root DIR --tables K10
```

| Step | What happened |
|---|---|
| Machine 1 | Took R+ from the other run's folder, built lbr6, measured the five speeds, fixed the four points, trained past p1, then was stopped the way Google stops a Spot machine. It saved at 135,637 iterations |
| Machine 2, an empty disk | Took the checkpoint, the first file and the logs back from the bucket. It kept the points, went on at 135,637, wrote the other three files, played the matches, ran all three attackers, wrote the summary and deleted itself |
| `prepare.py result` | Printed the outcome from the downloaded files |

**It found one bug, now fixed.** The first try didn't bring the trainer's `log.jsonl` to the second machine.
The trainer adds up its seconds from that file, so the later files looked cheaper than they were: p2 seemed
to cost less than p1. A Spot stop could have turned a fail into a pass. Now the settings keep the file, the
rehearsal checks that the seconds go on, and the job refuses to count if the log has a hole.

A later try stopped after the matches, because the rehearsal's own config lacked a number the real one has.
Now the job checks for it before anything runs.

**Also checked at $0**, with made-up account names: `prepare.py settings` and `sources`, tools/cloud's check
of the settings (no complaints), its `launch --dry-run` (c4a-highcpu-64, Spot, $1.52 an hour, $5.00 buys 3.3
hours), and that the 200-group card tables built here are the plan's, byte for byte.

**Parts 1 and 2 together** train the same file as part 1 alone (six-lean, 10 groups, one thread, 40,000
iterations: same checkpoint, same fingerprints).

**What it can't show**: 64 threads, 35 GB of memory, the machine's real speed, and Google itself. The first
eight minutes of the run show the first three.
