# The dry run ($0, 24 December 2026)

The whole job with today's trainer, on the real engine and under the real cloud supervisor, in a container, with 4 threads. The game was
a small one with 10 card groups, the four trainings 15 seconds to 2 minutes long, the matches a few thousand deals. So nothing here says
how strong or how fast the bigger tree is. `rehearse.py` lists what stood in for what; `report.json` has every figure of the small game.

```
python3 docs/research/runs/big_tree/dry_run/rehearse.py --root DIR --tables K10 --menu six-test --threads 4
```

| Step | What happened |
| --- | --- |
| Machine 1 | Took a stand-in for R4 from the other run's folder and trained for 10 seconds (20 minutes in the real run). It read the speed, 63,858 iterations a second, fixed the four saving points (0.96, 1.92, 3.83 and 7.66 million) and trained on. Past the first point it was stopped the way Google stops a Spot machine, and saved at 963,316, inside the discounts |
| Machine 2, an empty disk | Took the checkpoint, the first file and the logs back from the bucket. It kept the four points, went on at 963,316, wrote the other three files, played each against the stand-in, both ways round, wrote the summary and deleted itself |
| The end | Outcome `trained`, the longest file named for the exam |

This is the practice of 24 December, 09:10 UTC, after the independent review's changes to the job, with the discounts ending at 2 million, 26% of the training, as in the plan.
The one before it, with a very short stretch of discounts, passed too.

**The review's fault, on the real engine.** The job and the trainer were killed the moment the second file was there and its line in `stages.jsonl` wasn't. Before the
repair the next start trained to the end and then failed. Now it finished: `trained`, all four files played and named, the second file's cost "unknown".

**The real tree, too** (`--menu six-mwi --threads 4 --minutes 0.5,1,2,4`, `report-real-tree.json`): the same steps with `six-mwi` at 10
card groups, 1.02 GB a strategy file and 6.1 GB a checkpoint. It was stopped at 1,454,000 iterations, just as it reached the first saving
point, and the second machine went on from there to the end. The whole process took 6.53 GB for 6.15 GB of numbers. It played against a
stand-in on today's tree, as the real run plays R4. After that only names, the planned speed, the discounts' end and that repair changed in the job, and only the small game was practised again.
(The free check ran beside it, so its speed is a third of an earlier practice's.)

**Its training took 11 minutes, not the 4 it had planned.** The dry run counts all its numbers every second or two and saves every 24 seconds:
the counts alone took 234 seconds. The real run counts every 2 minutes, about 1 second each by the lab's figure (1.5 seconds for 11 GB on
4 threads), and saves every 30 minutes. Both are in the plan's time.

The seconds of training went on over the stop (the log has no hole), and all strategy files were written block by block, as
the launch will do it.

**Also checked at $0, with made-up account names:** `prepare.py settings` (`ready`) and `sources` (`sources match`), tools/cloud's
own check of the settings (`tools/big_tree/tests/`), and its `launch --dry-run`: c4a-highcpu-64, Spot, a 520 GB disk, $1.56 an
hour, and $12.00 buys 7.7 hours.

**What it can't show:** 64 threads, 100 GB of memory, the machine's real speed, and Google itself. The first 45 minutes of the run
show the first three.
