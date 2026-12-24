# The dry run ($0, 24 December 2026)

The whole job, on the real engine and under the real cloud supervisor, in a container, with 2 threads. The game was a small one
with 10 card groups, the four trainings 15 seconds to 2 minutes long, the matches 4,000 deals. So nothing here says how strong or
how fast the bigger tree is. `rehearse.py` lists what stood in for what; `report.json` has every figure of the small game.

```
python3 docs/research/runs/big_tree/dry_run/rehearse.py --root DIR --tables K10 --menu six-test --threads 2
```

| Step | What happened |
| --- | --- |
| Machine 1 | Took R+ from the other run's folder and trained for 10 seconds (20 minutes in the real run). It read the speed: 12,325 rounds a second in the first half, 16,422 in the second. It fixed the four saving points and trained on from 140,082. Past the first point it was stopped the way Google stops a Spot machine, and saved at 223,774 |
| Machine 2, an empty disk | Took the checkpoint, the first file and the logs back from the bucket. It kept the four points, went on at 223,774, wrote the other three files, played each against R+, wrote the summary and deleted itself |
| `prepare.py result` | Printed the outcome from the files in the bucket |

**The real tree, too** (`--menu six-mwi --threads 4 --minutes 0.5,1,2,4`, `report-real-tree.json`): the same steps with `six-mwi` at 10
card groups, 1 GB a strategy file and 5 GB a checkpoint. It was stopped at 365,000 rounds, just as it reached the first saving
point, and the second machine went on from there. Its training was 2.5 times slower than the 13 seconds it had measured, because a
training that young still runs fast. The real run measures at 30 million rounds and more, where the lab's speed was level.

The seconds of training went on over the stop (the log has no hole), and all four strategy files were written block by block, as
the launch will do it.

**Also checked at $0, with made-up account names:** `prepare.py settings` (`ready`) and `sources` (`sources match`), tools/cloud's
own check of the settings (`tools/big_tree/tests/`), and its `launch --dry-run`: c4a-standard-32, Spot, a 500 GB disk, $0.97 an
hour, and $10.00 buys 10.3 hours.

**What it can't show:** 32 threads, 100 GB of memory, the machine's real speed, and Google itself. The first 45 minutes of the run
show the first three.
