# The dry run of the one tree's training ($0, 26 December 2026, 06:51 to 07:46 UTC)

**This page is `six`'s run, and `six` is out since 09:10 UTC** (`../README.md`, top). `wide` runs at about 10:47 to 11:20 UTC, a short look at `five` on the real trainer follows it (`start.py`), and `five`'s whole run comes at about 14:20, beside the last games of the finer-cards test.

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
