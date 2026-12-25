# The dry run of the training with weak seats ($0, 25 December 2026, 13:34 UTC)

**Passed, from start to end, at the first try.** The whole job ran on the real engine under the real cloud supervisor, in a container with 4 threads: the bigger tree itself (`six-mwi`), 128 hands a deal, every hand, lean storage, the threads' own copies, and weak seats with a chance of 0.1 and all four kinds.

**The program was built from the very bytes that `tools/cloud` uploads,** with its command (`cargo build --release --locked --bin trainer -p trainer`) and its Rust 1.97. So the weak players' files are in there.

What is small: 10 card groups instead of 200, 3 training threads instead of 62, stretches of under two minutes, matches and attacks of 4,000 deals. Two files stand in for others: R4 is a small file made here, and `big-tree` is the same small training without weak seats. **So nothing here says how strong or how fast the real run is,** and every stop's limit was set out of reach.

```
env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin python3.11 docs/research/runs/trainer_hands/weak_seats_full/dry_run/rehearse.py --root DIR --tables K10
```

| Step | What happened |
| --- | --- |
| Machine 1 | Read the weak seats in the trainer's first line, measured the speed for 20 seconds, wrote its first file at 80,000 rounds, played its 16 match pieces and the attacker's 8, trained on, was stopped the way Google stops a Spot machine, and saved at 94,189 rounds |
| Machine 2, an empty disk | Took everything back from the bucket and went on at 94,189. Two more files, at 160,000 and 282,000 rounds, each with its matches and the attacker. The attack on the plain file wasn't played again |
| The weak seats | All 5 sessions in the training's log, on both machines, name the chance, the kinds and the people's seed |
| The end | Outcome `trained`, three files in the bucket, the last named for the exam, the machine deleted itself. No file of another run went up again |
| The launch brief's last step | `prepare.py result` reads the results and names the file with its bytes and sha256. It also says `NO EXAM`, rightly: 282,000 rounds are 0% of `big-tree`'s |

**The exports.** Read back from the bucket: their sha256 is what the job wrote down, and the engine opens each one and finds its own checksum right.

| File | Bytes | sha256 | The engine's fingerprint |
| --- | --- | --- | --- |
| `weak-seats-80000.bps` | 1,024,916,604 | `9cc364c81f6b94bd9063a60e208f3449969e59b9df0872ba377c84d7dd999148` | `184e6e004c3e19f1` |
| `weak-seats-160000.bps` | 1,024,916,604 | `f61e8813c4c26457fc65b5b28732d89b369f0304d2f4a2ba8222427354a40160` | `0469eef598dcc822` |
| `weak-seats-282000.bps` | 1,024,916,607 | `9c59bed8020b8019f7d72a3f5a1638a7d8327bb05582fe28cb9c92dabf157965` | `3a789e0425290fad` |

**The attacker, measured here:** 14 thousandths of a core second a deal and about 10 seconds to open the files. A process takes 1.6 GB on this tree, as a match does, so the plan's 2.3 GB holds for both. One thread and four give the same rows, byte for byte. 4,000 deals have an error of 9.9, so 600,000 have about 0.8.

**What it doesn't show:** 62 threads, 99 GB checkpoints, an ARM processor, the real bucket's speed, and a Spot stop that keeps the disk. The stops are tested on a stand-in program only (`tools/full_size/tests/`).
