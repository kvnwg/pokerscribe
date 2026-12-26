# The dry run of the next tree's training ($0, 25 December 2026, 14:55 to 17:31 UTC)

**Passed, from start to end: with each of the two forms, and once more with `wide` in the way that a real run can go wrong** (below: the disk kept, and the cut at the cap). The whole job ran on the real engine under the real cloud supervisor, in a container with 4 threads: the tree of the form (`wide`, then `between` for `two`), 128 hands a deal, every hand, lean storage, the threads' own copies, all memory written first.

**The program was built from the very bytes that `tools/cloud` uploads,** with its command (`cargo build --release --locked --bin trainer -p trainer`).

What is small: 10 card groups instead of 200, 3 training threads instead of 62, stretches of under two minutes, matches and attacks of 4,000 deals. Two files stand in for others: R4 is a small file made here, and `big-tree` is the same small training in its own tree. **So nothing here says how strong or how fast the real run is,** and every stop's limit was set out of reach.

```
env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin python3.11 docs/research/runs/next_tree/full_size/dry_run/rehearse.py --root DIR --tables K10 --form two:short --at 60000,120000,210000
```

| Step | What happened (`two`; `wide` did the same) |
| --- | --- |
| Machine 1 | Measured the speed for 20 seconds, wrote its first file at 60,000 rounds, played its 16 match pieces and fcpa6's 8, trained on, was stopped the way Google stops a Spot machine, and saved at 66,003 rounds (`wide`: 64,469) |
| Machine 2, an empty disk | Took everything back from the bucket and went on at that round. Two more files, at 120,000 and 210,000 rounds, each with its matches and fcpa6 |
| The second attacker | off6 played the last file and `big-tree`'s stand-in on the same deals |
| The memory | Every start of the trainer wrote all of it first: 9.15 GB for `wide`, 8.68 for `between`, over 99% of all numbers |
| The end | Outcome `trained`, three files in the bucket, the last named for the exam, the machine deleted itself. No file of another run went up again |
| The launch brief's last step | `result` reads the results and names the file with its bytes and sha256. It also says `NO EXAM`, rightly: 210,000 rounds are 0% of what is planned |

**The exports** (`report.json`): their sha256 in the bucket is what the job wrote down, and the engine opens each one, finds its checksum right and the tree of the form in it, with 37% more decision points than `big-tree` (`between`: 34%).

## The third run: the disk kept, and the cut at the cap (17:13 to 17:31 UTC)

The two runs above end as planned, and their second machine starts with an empty disk. The real one keeps its disk after a Spot stop, and a run can come near its cap. So `wide:short` ran once more, with the code as it is now:

```
rehearse.py --root DIR --tables K10 --form wide:short --at 60000,120000,5000000 --cap 14 --same-disk
```

| Step | What happened |
| --- | --- |
| Machine 1 | As above. Stopped as a Spot machine, saved at 66,003 rounds |
| Machine 2, **the same disk, with half a save lying on it** | Went on at 66,003 from the disk. The half save did no harm |
| **The cap:** 14 minutes of money for all training, and a last file far out of reach (5 million rounds) | The job asked the cloud program, ended its training there, saved at 410,522 rounds, and started the trainer once more to write the last file at 411,000 |
| After the cut | Two more saved states went up (the second one is what the reader had missed in the plan), then the file, its matches, fcpa6 and off6. All of it done 4 minutes later |
| The end | `trained`, exit 0. The small results in the bucket are the machine's, to the last byte. No saved state was left on the disk |

## Two attempts before

1. **14:29, `wide`: the container's disk was full** when the third file was written. The disk was too small for this rehearsal, but it showed a real gap: a save looked for room, a strategy file didn't. It waits for room now.
2. **14:55, `wide`: the run passed, one check of the rehearsal didn't.** It wanted every start to write the same number of bytes first, and two starts wrote 2 MB less. Only whole pages of 2 MB are written first, and how many fit depends on where the system puts the arrays. The check now asks for over 99% of all numbers. The finished run was read again with it, without training again: everything is right. That is `wide` in `report.json`.

## The real size, for 60 rounds

The dry run has 10 card groups, so its numbers end far below 2^32 places. `whole.rs` makes the real one: `wide` with 200 groups, 11,379,723,991 places. Memory that nobody touches costs nothing, so 60 rounds fit in 16 GB (2,000 didn't).

- **The strategy file came out at 22,759,449,639 bytes,** the size that the plan estimates.
- **Every situation that the 60 rounds touched was compared with the file:** 72,536, of which 15,218 lie above place 2^33, up to four places before the last. None differs.
- **No saved state was written,** it would be 137 GB. Its writer is the dry run's.

## What the attackers cost, measured here

| On the 1.5 GB files | Thousandths of a core second a deal | Error of the difference with the planned deals |
| --- | --- | --- |
| fcpa6 | 10.8 to 11.4 | 0.8 (600,000 deals) |
| off6 | 12.3 | 1.1 (300,000 deals) |
| wide-T | 473 to 496 | Not planned: 22,000 deals would cost nearly as much as all of fcpa6 and have an error of 6 |

**What it doesn't show:** 62 threads, 137 GB checkpoints, an ARM processor, and the real disk's and bucket's speed. A small result that has to pass a big upload is tested in `tools/cloud/tests` (here an upload takes seconds). The stops are tested on a stand-in program only (`tools/full_size/tests/`).
