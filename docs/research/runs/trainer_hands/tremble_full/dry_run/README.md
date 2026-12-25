# The dry run of the training with a trembling hand ($0, 25 December 2026, 11:52 UTC)

**Passed, from start to end, with the review's fixes in it.** It wasn't needed: the free check said no half an hour later. The whole job ran on the real engine under the real cloud supervisor, in a container with 4 threads: the bigger tree itself (`six-mwi`), 128 hands a deal, every hand, lean storage, the threads' own copies, and the hand that the pilot chose (plain, 0.005).

What is small: 10 card groups instead of 200 (this container has 16 GB of memory, and the tree with 10 takes 8), 3 training threads instead of 62, stretches of under a minute, matches of 4,000 deals. Two files stand in for others: R4 is a small file made here, and `big-tree` is the same small training without the hand. **So nothing here says how strong or how fast the real run is.**

```
env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin python3.11 docs/research/runs/trainer_hands/tremble_full/dry_run/rehearse.py --root DIR --tables K10
```

| Step | What happened |
| --- | --- |
| Machine 1 | Read the hand in the trainer's first line, measured the speed for 20 seconds, wrote its first file at 80,000 rounds, played its 16 matches, trained on, was stopped the way Google stops a Spot machine, and saved at 97,105 rounds |
| Machine 2, an empty disk | Took everything back from the bucket and went on at 97,105. Two more files, at 160,000 and 282,000 rounds, each with its matches |
| The hand | All five sessions in the training's log, on both machines, say that they trembled with 0.005 |
| The end | Outcome `trained`, three files in the bucket, the last named for the exam, the machine deleted itself. No file of another run went up again |
| The launch brief's last step | `prepare.py result` reads the results and names the file with its bytes and sha256 |

**The exports.** Read back from the bucket: their sha256 is what the job wrote down, and the engine opens each one and finds its own checksum right.

| File | Bytes | sha256 | The engine's fingerprint |
| --- | --- | --- | --- |
| `trembling-80000.bps` | 1,024,916,571 | `1ca2f7957995a9947f3b4f1e130200605780c6739730171504bcd3ddddb03670` | `fe7cc16c04a19148` |
| `trembling-160000.bps` | 1,024,916,571 | `6106cc5d3b9affa8f11a1c48132bf1a44c8e73ace13a45b48ef6ede5d103c0b7` | `5380d3c33d5a544a` |
| `trembling-282000.bps` | 1,024,916,574 | `87e15c1eaa5cfd6870c4c900b275efe4fd84de9766e26c1ec59bd6ec1bb49b6f` | `650d79c4dc5a3b53` |

**One try before it failed, and it was the rehearsal's fault.** Its first file was asked for after 40,000 rounds, but the 20 seconds of the speed test had already made 56,164. So the trainer was asked for fewer rounds than it had and stopped with an error. The stretches are longer now, and the script says so if it happens again. The paid run can't get there: its speed test makes about 160 million rounds, and its first file comes at 408.75 million.

**What it doesn't show:** 62 threads, 99 GB checkpoints, the real bucket's speed, and a Spot stop that keeps the disk. The stops for a slow start and for a file that falls behind, and the end by the clock, are tested on a stand-in program only (`tools/trembling/tests/` in commit `bd17f8de`). Here every speed and every loss is allowed.
