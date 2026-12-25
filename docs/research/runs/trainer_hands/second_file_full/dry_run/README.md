# The dry run of the second file's training ($0, 25 December 2026, 19:06 to 19:40 UTC)

**Passed, from start to end, at the first try. A second run passed too,** in the way that a real run can go: the disk kept after the Spot stop, and the training cut at the cap (below). The whole job ran on the real engine under the real cloud supervisor, in a container with 4 threads: the bigger tree itself (`six-mwi`), 128 hands a deal, weak seats with a chance of 0.2 and all four kinds.

**The program was built from the very bytes that `tools/cloud` uploads,** with its command (`cargo build --release --locked --bin trainer -p trainer`). So the exam's program is in there.

What is small: 10 card groups instead of 200, 3 training threads instead of 62, stretches of under two minutes, 40 sessions at a weak table, matches and attacks of 4,000 deals. Two files stand in for others: R4 is a small file made here, and `big-tree` is the same small training without weak seats. **So nothing here says how strong or how fast the real run is,** and every stop's limit was set out of reach.

```
env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin python3.11 docs/research/runs/trainer_hands/second_file_full/dry_run/rehearse.py --root DIR --tables K10
```

| Step | What happened |
| --- | --- |
| Machine 1 | Measured the speed for 20 seconds, wrote its first file at 80,000 rounds, **played it and `big-tree`'s stand-in at the three weak kinds**, trained on, was stopped the way Google stops a Spot machine, and saved at 97,901 rounds |
| Machine 2, an empty disk | Took everything back from the bucket and went on at 97,901. Two more files, at 160,000 and 282,000 rounds, each with its three weak tables |
| **The last file** | **fcpa6, off6 and trap6** played it and the stand-in on the same deals, then both seatings beside the stand-in. Every figure is in the bucket, none failed |
| The weak seats | All 5 sessions in the training's log, on both machines, name the chance, the kinds and the people's seed |
| The end | Outcome `trained`, three files in the bucket, the last one named, the machine deleted itself |
| The launch brief's last step | `prepare.py result` reads the results, names the file with its bytes and sha256, and says of each attacker what it wins more. It also says `ASK THE MANAGER before it plays`, rightly: 282,000 rounds are 0% of what is planned |

**The exports** (`report.json`): their sha256 in the bucket is what the job wrote down, and the engine opens each one and finds its own checksum right.

## The second run: the disk kept, and the cut at the cap (19:18 to 19:40 UTC)

Another form too, a chance of 0.4 and only two of the kinds:

```
rehearse.py --root DIR --tables K10 --form 0.4:GR --at 80000,160000,5000000 --cap 14 --same-disk
```

| Step | What happened |
| --- | --- |
| Machine 1 | As above. Stopped as a Spot machine, saved at 90,320 rounds |
| Machine 2, **the same disk, with half a save lying on it** | Went on at 90,320 from the disk. The half save did no harm |
| **The cap:** 14 minutes of money for all training, and a last file far out of reach (5 million rounds) | The job asked the cloud program, ended its training there, and wrote the last file after 1,254,000 rounds |
| After the cut | The last file got everything: the three weak tables, all three attackers and both seatings. Outcome `trained` |
| Not planned: this container's own disk ran full once | One saved state couldn't be copied into the stand-in bucket, which lies on the same disk here. The run went on, and the next one was copied |

## What the attackers cost, measured here

| On the 1.0 GB files | Thousandths of a core second a deal, the start included |
| --- | --- |
| fcpa6 | 11.3 |
| off6 | 13.7 |
| **trap6,** never planned for a rented machine before | **7.6** |

All three with 300,000 deals against two files are 5.4 core hours. One file's 32 pieces run at once, so that is about ten minutes on the big machine.

**What it doesn't show:** 62 threads, 99 GB checkpoints, an ARM processor, the real bucket's speed. The stops are tested on a stand-in program only (`tools/full_size/tests/test_second_file.py`).
