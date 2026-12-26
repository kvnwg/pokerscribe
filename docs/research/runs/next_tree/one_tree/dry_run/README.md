# The dry run of the one tree's training ($0, 26 December 2026, 06:51 to 07:46 UTC)

**This page is `six`'s run, and `six` is out since 09:10 UTC** (`../README.md`, top). The runs with `wide` and with `five` are done on another machine since 10:45 UTC, so that the finer-cards test here goes on without a break:

## The dry runs on another machine: the commands

$0. 4 cores, 12 GB of free memory, 28 GB of free disk, Rust, git and python3 (no package). Nothing locked is needed: every file is made there. As the lab's machines, from a checkout with `claude/next-tree-1` in it (a fresh clone of the branch, or merged into your own), nothing changed under `engine` and `tools`:

```
git fetch -q origin claude/next-tree-1 && git merge --no-edit FETCH_HEAD
setsid nohup bash docs/research/runs/next_tree/one_tree/dry_run/elsewhere.sh ~/one-tree-dry > ~/one-tree-dry.txt 2>&1 < /dev/null &
tail -3 ~/one-tree-dry/reports/steps.txt
```

`elsewhere.sh` does it all in this order, and stops at the first fault with `FAILED` and the reason. The same command goes on where it stopped.

| Step | What it runs | Passed if `reports/steps.txt` says | And the report says | Time, estimated |
| --- | --- | --- | --- | --- |
| 1 | Builds the trainer from the commit, card tables with 5 groups | `BUILT` | The script compares the tables with those of the runs before, by sha256 | 5 minutes |
| 2 | `rehearse.py` with `wide`, a Spot stop, an empty disk, a last file that doesn't get through at first | `WIDE PASSED` | `report-wide.json`: `outcome.end` is `trained`, `points.at` is 160000, 300000, 440000, `share` is null, there is an `outage` | 35 |
| 3 | `after.sh`: the small form, the exam's tables, BR6 | `AFTER PASSED` | `after-wide.txt` ends with `AFTER: PASSED` | 15 |
| 4 | `start.py` with `five` on the real trainer | `FIVE-START PASSED` | `start-five.json`: `places` is 425336075, `resumed_at` 40000 | 5 |
| 5 | `rehearse.py` with `five`, as step 2 | `FIVE PASSED`, then `THE END` | `report-five.json`: as `wide`'s, but `share` is `spr13` | 35 |

**The first try stopped at step 1 (10:47 UTC), and that was the script's fault, not the kit's:** it asked `abstraction-build check` as well, which also tests how finely single hands are told apart. Tables with only 5 groups can't pass that (7 of 20 checks fail, here too). The tables themselves were the right ones. Mended at 10:49 UTC.

**The second try stopped in step 2 (10:53 UTC), and that was the rehearsal's numbers, not the kit:** the other machine trains 5,617 rounds a second with these small tables, about three times as many as this one, so the 20 seconds in which the speed is read ended behind the first file (74,003 rounds, the file stood at 60,000). Now the three files stand at 160,000, 300,000 and 440,000, for `wide` and for `five`. The same report found that a rehearsal that fails left its trainer running. It now takes its programs with it, with a test. Mended at 10:57 UTC. **Step 1 isn't done again:** the same command goes on with step 2.

**Step 4 has passed here at 10:49 UTC as well,** in 140 seconds: 425,336,075 places, gone on at round 40,000 in a folder with only the bucket's files (`start-five.json`). My first version of `start.py` gave the trainer an empty list of files to write, and it refused; that is mended too.

**The kit closes after step 4.** Step 5 is the whole run that `LAUNCH.md` asks for before a launch with `five`. It was planned for the afternoon here; there it is done sooner.

**The last look, on the commit that will be launched** (new, 11:05 UTC). When this kit is on main and one tree has won, or sooner for the one that leads: a checkout of that very commit, the same folder, and the tree's name behind it. It builds the program again if anything under `engine` has changed, runs that tree from start to end, and ends with `THE LAST LOOK HAS PASSED`, the tree and the commit. About 25 minutes (estimated):

```
setsid nohup bash docs/research/runs/next_tree/one_tree/dry_run/elsewhere.sh ~/one-tree-dry five > ~/one-tree-dry-last.txt 2>&1 < /dev/null &
```

**Why:** the first program there was built from commit d097a390. Since then #423 and #424 have changed main's engine. None of it is in the training's code, so this is insurance, not a repair. The four steps above don't wait for it. The script builds the program again by itself as soon as the checkout has a newer engine.

**Where the reports go:** the folder `~/one-tree-dry/reports` (small texts), into `docs/research/runs/next_tree/one_tree/dry_run/reports/` of your own branch, please once after step 4 and once at the end. After a `FAILED` right away. Then `~/one-tree-dry` can go.

**Passed with `six`, from start to end, on the second try.** The first try found a real fault, which would have cost the whole training after a Spot stop (below). It is mended and tested.

The whole job ran on the real engine (`claude/shared-tree-1`, commit 4354ad421) under the real cloud supervisor, in a container with 4 threads. The program was built from the very bytes that `tools/cloud` uploads, with its command.

What is small: 5 card groups instead of 200, 3 training threads instead of 62, stretches of under two minutes, matches and attacks of 4,000 deals. R4 and `big-tree` are small files made here. **So nothing here says how strong or how fast the real run is.**

```
python3 docs/research/runs/next_tree/one_tree/dry_run/rehearse.py --root DIR --tables K5 --form six --at 60000,120000,210000
bash docs/research/runs/next_tree/one_tree/dry_run/after.sh DIR K5
```

## The training

| Step | What happened |
| --- | --- |
| Machine 1 | Took all its memory first, wrote its first file at 60,000 rounds, played its matches and fcpa6 with it, trained on, was stopped the way Google stops a Spot machine, and saved at 63,835 rounds |
| Machine 2, **an empty disk** | Took everything back from the bucket, **`groups.json` with it**, and went on at that round. Two more files, at 120,000 and 210,000 rounds, each with its matches and fcpa6 |
| The second attacker | off6 played the last file and `big-tree`'s stand-in on the same deals |
| The number of places | 604,380,640 with 5 card groups, on every start and in every file. `places` in `one_tree.py` reckons the same, and that is the count behind the real 6.01 billion |
| The tree in the files | The menu `six`, sharing `spr13`, 34,838,800 decision points. `big-tree`'s stand-in: its own tree, not shared |
| The end | Outcome `trained`, three files in the bucket, the last one named for the exam, the machine deleted itself. No file of another run went up again |

`report.json` has all of it.

## What comes after the training

| Step | What happened |
| --- | --- |
| The small form | Make, check and undo: the same file again, byte for byte (1,208,763,125 bytes, small 77,081,846) |
| The same hands with both forms | 2,000 deals against `big-tree`'s stand-in: every hand is the same |
| The exam's tables | `formula`, `amateur` and a strong one, with the file alone and with today's safer council on top, each in both forms. The same results in both forms, no illegal move |
| BR6 | 400,000 rounds against the last file. It trained every line by itself: 383,393,056 situations, exactly those of the tree without sharing (`exact_places` in `../counts.txt`), not the 280,040,186 of the file |

## Memory, measured here

| | Measured | What the plan reckons with |
| --- | --- | --- |
| Training | 9.41 GB at most, for 7.25 GB of numbers | 86 GB of 128 at full size |
| One process of the matches, four threads | 2.97 GB with a 1.2 GB file | 4.7 GB |
| fcpa6 and off6 | 2.39 GB | |

## The first try: failed at 06:41 UTC, and rightly

It ran with `rich6`, which was then the first choice. Machine 2 started with an empty disk and refused to go on:

> checkpoint.ckpt has no record of its storage groups (groups.json is not there)

A saved state of a shared tree is worth nothing without this small file, and it wasn't on the list of what goes to the bucket. The real machine keeps its disk after most Spot stops, but not after all of them. **Now it is on the list** (`ARTIFACT_PATTERNS` in `../cloud-one-tree-1.env.example`, tested), and the rehearsal takes its list from that same file.

## What this dry run doesn't show

- **`wide` hasn't had a run of its own with this kit.** The next tree's kit had one with `wide` (`../../full_size/dry_run/`), and the tests say that this kit asks for the same training.
- **The cut at the cap and the kept disk weren't tried again.** That code hasn't changed since the next tree's dry run, which tried both.
- **The caps and limits of time** were set out of reach, as in every rehearsal. Tests hold them against the plan.
- **Since this run began (06:51 UTC) the kit's texts have changed, and one number:** for `six` the limits and the cap (slowest speeds 85,000 and 75,000, the end by minute 182, $6.50). `six2` is gone. The tree, the sharing, the machine, the upload list and the job's code are those that ran.
