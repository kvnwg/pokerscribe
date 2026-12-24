# The dry run ($0, 24 December 2026)

The whole job, on the real engine and under the real cloud supervisor, in a container, with 2 threads. The game was a small one
with 10 card groups, the four trainings 15 seconds to 2 minutes long, the matches 4,000 deals. So nothing here says how strong or
how fast the bigger tree is. `rehearse.py` lists what stood in for what; `report.json` has every figure.

```
python3 docs/research/runs/big_tree/dry_run/rehearse.py --root DIR --tables K10 --menu six-test --threads 2
```

| Step | What happened |
| --- | --- |
| Machine 1 | Took R+ from the other run's folder, measured the speed, fixed the four saving points, trained past the first one, then was stopped the way Google stops a Spot machine. It saved at 237,055 iterations |
| Machine 2, an empty disk | Took the checkpoint, the first file and the logs back from the bucket. It kept the four points, went on at 237,055, wrote the other three files, played each against R+, wrote the summary and deleted itself |
| `prepare.py result` | Printed the outcome from the files in the bucket |

The seconds of training went on over the stop (the log has no hole), and all four strategy files were written block by block, as
the launch will do it.

**Also checked at $0, with made-up account names:** `prepare.py settings` (`ready`) and `sources` (`sources match`), tools/cloud's
own check of the settings (`tools/big_tree/tests/`), and its `launch --dry-run`: c4a-highcpu-64, Spot, a 500 GB disk, $1.56 an
hour, and $12.00 buys 7.7 hours.

**What it can't show:** 64 threads, 100 GB of memory, the machine's real speed, and Google itself. The first 20 minutes of the run
show the first three.
