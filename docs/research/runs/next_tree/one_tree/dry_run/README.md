# The dry runs of the one tree's training ($0, 26 December 2026)

| Tree | Where | Result |
| --- | --- | --- |
| **`wide`, from start to end** | The other machine, commit `3766daaef42a57dc97c97ec8dbf9d365e6841ff1`, 10:59 to 11:09 UTC | **Passed** |
| **What comes after `wide`'s training** (small form, the exam's tables, BR6) | There, 11:09 to 11:12 | **Passed** |
| **`five`, the short start** | Here at 10:49 and there at 11:13 | **Passed, both** |
| **`five`, from start to end** | There, commit `3766daae`, 11:13 to 11:36 | **Passed** |
| **The last look at `five`, without the small form** | There, `cf745cdff` (main's engine after #425), 11:39 to 12:02 | **Passed** |
| **The last look at `wide`, with the small form** | There, `01f82df7` (the manager's next package), 12:14 to 12:26 | **Passed** |
| **The last look at `five`, with the small form** | There, the same commit, 12:26 to 12:50 | **Passed** |
| **The last look at `five` on today's main** (#428, more than 256 card groups) | There, `ab13bf46e`, 12:52 to 13:16 | **Passed** |
| **The last look at `wide` on today's main** | There, the same commit, 13:16 to 13:27 | **Passed** |
| **`five` with finer card groups** (below), first try, `05ddef0e` | There, 13:27 to 13:53 | **Failed at the end, by my own new check:** it compared the engine's four numbers of card groups (169, 300, 5, 5) with three. The run itself went through: 617,719,735 places, on from 171,235 rounds on an empty disk, the late last file, the small form `"different": 0` |
| The same, second try, `b848f95d6`: the whole run | There, 13:59 to 14:24 | **Passed** |
| The same: what comes after it | There, 14:24 to 14:30 | **Passed** (`finer/`) |

I have looked over the other machine's reports myself (11:15 UTC); they lie on its branch, `claude/exam-thinker-lines-5`, in `dry_run/reports/`, and `report.json` here has the newest last look at each of the two trees (both on `ab13bf46e`). What the first round showed:

- **`wide`:** the tree that was asked for, no line shared, 26,545,710 decision points, the same as in `../counts.txt`. The first machine was stopped as Google stops a Spot machine, at round 174,246. The second one had an empty disk and went on at that very round. Files after 160,000, 300,000 and 440,000 rounds, each with its matches and fcpa6. The last file didn't get through at first and went up at the next start. The outcome is `trained`.
- **After it:** the small form gives the same file back byte for byte (974,940,372 bytes, small 115,634,660), both forms play the same hands, and the exam's three tables and BR6 run with it.
- **`five`, the short start:** 425,336,075 places with the small card tables, as reckoned, and it goes on at round 40,000 in a folder that has only the bucket's files.
- **`five`, from start to end** (read 11:40 UTC): the tree that was asked for, its lines shared as `spr13`, 28,728,732 decision points. Stopped at round 176,986, gone on at that very round on an empty disk. Files after 160,000, 300,000 and 440,000 rounds with their matches and fcpa6, the last one held up once and then sent. The outcome is `trained`.

- **Both last looks** (read 12:55 UTC): the same trees, stopped and gone on at that very round (`wide` 174,968, `five` 173,732), the three files with their matches, the last one held up once and then sent, and small forms with not one number different.

**None of this says how strong or how fast the real run is.** The files had minutes of training and 5 card groups.

**Since that commit two things have changed:** new engine code from main (#425), and in the job's code one addition, the small form (11:35 UTC, `../README.md`, the kit, 13), which is off unless the settings ask for it. The last look tries both, below. `changed.sh` shows what has changed since the newest last look. #424 changed only the home bot and the Python door.

## With finer card groups

**Only for a launch with finer cards** (`../LAUNCH.md`, part F). The cards of all runs above have 5 groups, so they never meet the engine's new code for more than 256. This one has **300 on the flop, over the same 5 and 5: 617,719,735 places.**

```
setsid nohup bash docs/research/runs/next_tree/one_tree/dry_run/elsewhere.sh ~/one-tree-dry finer > ~/one-tree-dry-finer.txt 2>&1 < /dev/null &
```

- **It needs:** a checkout with this branch (since 13:07 UTC it has the engine for more than 256 groups), 36 GB of free disk, 12 GB of free memory, and no other `elsewhere.sh` on that machine. It first clears away what the runs with `five` and `wide` have left in that folder. Their reports stay.
- **How long:** a build if the engine is new, 2 minutes for the tables, about 30 for the run, 10 for what comes after (all estimated from `five`'s 24).
- **It has passed** if `steps.txt` says `FINER PASSED` and then `THE LAST LOOK HAS PASSED: finer,` with the commit. `changed.sh finer` reads that line before a launch.

| What must be seen | Where |
| --- | --- |
| The trainer counts 617,719,735 places at every start, and its files have 300, 5 and 5 groups, trained with the new tables. `big-tree`'s stand-in has 5, 5 and 5 with the old ones | The rehearsal checks it. `report-finer.json`: `places`, `groups` |
| **A saved state with more than 256 groups comes back:** the first machine is stopped as Google does it, the second has an empty disk and goes on at that very round | `machine_1.saved_at` is in `machine_2.resumed_at` |
| In the matches and the attack each file plays with its own cards | The job writes the commands so (tested), and they run |
| The small form: `"different": 0` with 617,719,735 numbers, and the same hands with it | `small_form`, and `after-finer.txt` |
| The exam's tables: the new file with its own cards beside `big-tree`'s stand-in with the old ones, alone, small and with the council on top | `after-finer.txt` |
| BR6 with more than 256 groups | `after-finer.txt`. **It answers a file of a much smaller tree here,** trained in a minute with the same 300 / 5 / 5 cards and shared lines: with a copy for every line the big one would need 37 GB |

**What it can't show:** the speed and the memory with the real rows on 64 cores, and 1,000 groups instead of 300. The engine's code is the same for both, and the test of `FINER_FIVE.md` trains with 1,000.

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

**The second try stopped in step 2 (10:53 UTC), and that was the rehearsal's numbers, not the kit:** the other machine trains 5,617 rounds a second with these small tables, about three times as many as this one, so the 20 seconds in which the speed is read ended behind the first file (74,003 rounds, the file stood at 60,000). Now the three files stand at 160,000, 300,000 and 440,000, for `wide` and for `five`. The same report found that a rehearsal that fails left its trainer running. It now takes its programs with it, with a test. Mended at 10:57 UTC. The same command went on. It built the program again first, because #423 had come in with the merge.

**Step 4 has passed here at 10:49 UTC as well,** in 140 seconds: 425,336,075 places, gone on at round 40,000 in a folder with only the bucket's files (`start-five.json`). My first version of `start.py` gave the trainer an empty list of files to write, and it refused; that is mended too.

**The kit has closed after step 4** (11:15 UTC). Step 5 is the whole run that `LAUNCH.md` asks for before a launch with `five`.

**The last look: both trees once more, on the commit of main that will be launched.** It is needed: main has had new engine code since the first round (#425), and the training's machine now also makes the small form of its last file (`../README.md`, the kit, 13). From a checkout with that commit in it, the same folder, first `wide`, then `five` with the other word. It builds the program again first (a few minutes), and the runs took 10 and 22 minutes the first time:

```
setsid nohup bash docs/research/runs/next_tree/one_tree/dry_run/elsewhere.sh ~/one-tree-dry wide > ~/one-tree-dry-last.txt 2>&1 < /dev/null &
```

- **It has passed** if `steps.txt` says `THE LAST LOOK HAS PASSED:`, the tree and the commit, and the report (`report-wide.json`, `report-five.json`) has a `small_form` with `"different": 0`. The rehearsal itself asks the engine once more, on the copy in the bucket, and checks that the small form went up after everything else.
- **Please push the reports after each of the two,** `steps.txt` with them, to `claude/exam-thinker-lines-5`: `changed.sh` reads the commit there, and `../LAUNCH.md`, part B, point 6, asks it before the money.
- **If that machine is free before the commit exists:** `wide` from this branch is worth its 15 minutes. The small form has passed its tests here, but it hasn't gone through a whole run yet, and this shows it earlier. It doesn't replace the last look unless `changed.sh` then says that nothing has changed.
- **If the small form fails there,** I empty one line, `TRAINER_LAST_ARGS` in the settings example, and the run is as it was.
- **Every later change under `engine` or in the job's code** needs one more such look.

**Where the reports go:** the folder `~/one-tree-dry/reports` (small texts), into `docs/research/runs/next_tree/one_tree/dry_run/reports/` of your own branch, please once after step 4 and once at the end. After a `FAILED` right away. Then `~/one-tree-dry` can go.

## The run with `six`, here, 06:51 to 07:46 UTC

**Passed from start to end, on the second try.** The first try found a real fault, which would have cost the whole training after a Spot stop (below). It is mended and tested.

The whole job ran on the real engine (`claude/shared-tree-1`, commit 4354ad421) under the real cloud supervisor, in a container with 4 threads. The program was built from the very bytes that `tools/cloud` uploads, with its command.

What is small: 5 card groups instead of 200, 3 training threads instead of 62, stretches of under two minutes, matches and attacks of 4,000 deals. R4 and `big-tree` are small files made here. **So nothing here says how strong or how fast the real run is.**

```
python3 docs/research/runs/next_tree/one_tree/dry_run/rehearse.py --root DIR --tables K5 --form six --at 60000,120000,210000
bash docs/research/runs/next_tree/one_tree/dry_run/after.sh DIR K5
```

### The training

| Step | What happened |
| --- | --- |
| Machine 1 | Took all its memory first, wrote its first file at 60,000 rounds, played its matches and fcpa6 with it, trained on, was stopped the way Google stops a Spot machine, and saved at 63,835 rounds |
| Machine 2, **an empty disk** | Took everything back from the bucket, **`groups.json` with it**, and went on at that round. Two more files, at 120,000 and 210,000 rounds, each with its matches and fcpa6 |
| The second attacker | off6 played the last file and `big-tree`'s stand-in on the same deals |
| The number of places | 604,380,640 with 5 card groups, on every start and in every file. `places` in `one_tree.py` reckons the same, and that is the count behind the real 6.01 billion |
| The tree in the files | The menu `six`, sharing `spr13`, 34,838,800 decision points. `big-tree`'s stand-in: its own tree, not shared |
| The end | Outcome `trained`, three files in the bucket, the last one named for the exam, the machine deleted itself. No file of another run went up again |

`report.json` has all of it.

### What comes after the training

| Step | What happened |
| --- | --- |
| The small form | Make, check and undo: the same file again, byte for byte (1,208,763,125 bytes, small 77,081,846) |
| The same hands with both forms | 2,000 deals against `big-tree`'s stand-in: every hand is the same |
| The exam's tables | `formula`, `amateur` and a strong one, with the file alone and with today's safer council on top, each in both forms. The same results in both forms, no illegal move |
| BR6 | 400,000 rounds against the last file. It trained every line by itself: 383,393,056 situations, exactly those of the tree without sharing (`exact_places` in `../counts.txt`), not the 280,040,186 of the file |

### Memory, measured here

| | Measured | What the plan reckons with |
| --- | --- | --- |
| Training | 9.41 GB at most, for 7.25 GB of numbers | 86 GB of 128 at full size |
| One process of the matches, four threads | 2.97 GB with a 1.2 GB file | 4.7 GB |
| fcpa6 and off6 | 2.39 GB | |

### The first try: failed at 06:41 UTC, and rightly

It ran with `rich6`, which was then the first choice. Machine 2 started with an empty disk and refused to go on:

> checkpoint.ckpt has no record of its storage groups (groups.json is not there)

A saved state of a shared tree is worth nothing without this small file, and it wasn't on the list of what goes to the bucket. The real machine keeps its disk after most Spot stops, but not after all of them. **Now it is on the list** (`ARTIFACT_PATTERNS` in `../cloud-one-tree-1.env.example`, tested), and the rehearsal takes its list from that same file.

## What these dry runs don't show

- **The cut at the cap and the kept disk weren't tried again.** That code hasn't changed since the next tree's dry run, which tried both.
- **The caps and limits of time** were set out of reach, as in every rehearsal. Tests hold them against the plan.
- **Since `six`'s run began (06:51 UTC) the kit's texts have changed, and one number:** for `six` the limits and the cap (slowest speeds 85,000 and 75,000, the end by minute 182, $6.50). `six2` is gone. The tree, the sharing, the machine, the upload list and the job's code are those that ran.
