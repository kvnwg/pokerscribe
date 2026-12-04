# S1b step 3(b): the training files

Recorded on 4 Dec 2026 at 16:20 UTC, when both trainings ended and before any reading
(`../PREREG.md`, "Files"). `train.sh` ran from 13:49 to 16:15 UTC in this container (4 cores,
15 GB), with no stop or restart. The binary: `binaries_sha256.txt`.

| | Q_re, `six-lean-reraises` | Q_op, `six-lean-opens` | B, `six-lean` (`../../p_lab/`) |
| --- | --- | --- | --- |
| Information sets at k10 | 243,325,620 | 196,561,260 | 75,470,624 |
| 64M file, sha256 | `c5f92c576aacecebc8b699d045ceeff1b98075d72cb47ff38d58ba2203b5ae19` | `41689ec697981ebec95d7d6a414fd6c6bf5e0e1015a4ef8fcba63d1a9784f3a0` | `0eb60d91109910686077af9f04a46960add4e2c775818d59bf78597f562f63d8` |
| 64M file, bytes | 1,044,120,626 | 839,148,513 | |
| 32M file, sha256 | `71b9e46e3450285611cdd7004362d502f7389f5aa5c4f08c6d86f12c66701c72` | `cd0871a04ada63797dd27c2956f2c1fdda7bc9dfdaa28f7a7c9dd65db34a8d18` | |
| 16M file, sha256 | `c9a2e551f1fe9e055b9bfea27d5ad4657bb39d5c39efbd805b691803cfe762c7` | `7d90d0db7af2e6e060941c451eb5483d4f46171420a801017481cad4267bce3b` | |
| Training time to 16M, 32M, 64M (s) | 1,007, 2,065, 4,197 | 1,026, 2,133, 4,259 | 694, 1,425, 2,920 |
| Peak resident (the binary's own figure) | 10.53 GB | 8.67 GB | 3.43 GB |
| Strategy change, 16M to 32M and 32M to 64M | 0.0899, 0.0673 | 0.0895, 0.0656 | |

The 64M files are at `$S/runs/pre-reraises/` and `$S/runs/pre-opens/` (`train.sh`'s `$S`), with
their checkpoints. `train.jsonl` holds each stage's report from `blueprint train`, and `mem.jsonl`
the resident memory every 30 s (its largest samples, 9.52 and 7.10 GiB, are under the binary's
own peaks because they are sampled).

Each took 1.44 to 1.46 times B's time for the same 64M iterations, on trees 3.2 and 2.6 times
B's (trade-off t1).
