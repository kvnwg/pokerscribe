# Late-training test of the vector trainer ($0, one 4-core container)

**The question.** `vec_lab.rs` updates every hand the traverser could hold on each sample of the
cards; the production trainer updates one. At small budgets it reaches the same strength with
far less processor time, but that factor shrinks as budgets grow (numbers at the end). Does
anything of it remain where the project works, at 64M to 512M lab iterations?

**What is compared.** Same tree (`six-lean`, 6 seats, 100bb), same k10 tables, 4 threads each.
Production: the lab's S_4 files at 64M, 128M, 256M and 512M. Vector: snapshots at 5, 15, 30 and
60 minutes of wall time (exports not counted).

## Files

| File | What |
|---|---|
| `vec_lab.rs` | The prototype, one file. Goes into `engine/crates/blueprint/examples/`. No other change to the repository. Don't commit it |
| `spec-k10.json` | The game (`K10_DIR` is filled in by the script). Its `training` block is not used by the vector trainer |
| `run.sh` | Every step, with paths as arguments |
| `read.py` | One line for a `table-match` report |

## Steps

```
run.sh build   ENGINE                             # copies vec_lab.rs in, builds it and `blueprint`
run.sh smoke   ENGINE K10 OUT                     # 2 threads, under 2 minutes, output below
run.sh train   ENGINE K10 OUT 4                   # 1 hour: OUT/vec-s1-{300,900,1800,3600}.bps
run.sh grid    ENGINE K10 OUT S4_64M.bps S4_128M.bps S4_256M.bps S4_512M.bps    # about 40 min, 1 thread
run.sh match   ENGINE K10 OUT 4 200000 S4_64M.bps S4_256M.bps                   # the project's evaluator
run.sh respond ENGINE K10 OUT 300 OUT/vec-s1-3600.bps S4_64M.bps S4_512M.bps    # optional
```

K10 must be the directory the S_4 files were trained with. `vec_lab` stops if a file's game or
bucket tables are not the spec's. If time allows, `WALL=300,900,1800,3600,7200,14400` before
`train` adds later snapshots, and `train ... 4 2` a second training seed (lab files of one recipe
differ by about 0.3 to 0.5 bb/100 from seed to seed, so one seed can't resolve less than that).

Nothing else should run on the machine during `train`: the budget is wall time.

## Expected output of the smoke test (2 threads, x86-64, another program running)

Speeds and strengths will differ a little; what must hold is in the last column.

| Line | Here | Must hold |
|---|---|---|
| train, stage 20 | 136,000 iterations, 6,779 a second, rss 0.78 GB | 4,000 to 12,000 a second |
| train, stage 60 | 377,500 iterations, 6,290 a second, rss 0.81 GB | visited about 4 million |
| eval 60 s among five 20 s | +12.80 +- 0.43 | clearly positive |
| eval 20 s among five of itself | -0.22 +- 0.47 | 0 within 3 SE |
| `table-match`, 60 s among five 20 s | +13.67 +- 2.11, illegal 0, off the tree 0 | agrees with the first eval line within 3 SE |

## Memory

Smoke 0.8 GB. One hour on 4 threads: estimated under 1.5 GB (rows only for decision points
visited, 8 bytes a slot, plus 0.2 GB of bucket rows and 0.32 GB while a file is written).
`grid` maps its files (0.32 GB each). `match` took 1.6 GB for two files.

## Reading it

For each pair take d = (A among five B, minus B among five A) / 2. For each production file, find
the vector budget where d crosses 0, interpolating in the logarithm of time between the two
snapshots around it. **Factor = the production file's own training time / that budget.** Take the
production time from its log (`train_seconds`, 4 threads); S_4's 64M took 3,116 s (12,181
processor seconds). If a file is beaten by the 5-minute snapshot or beats the last one, report a
bound, not a number.

- Factor 4 or more at 512M: worth building into the real trainer.
- 1.5 to 4: worth it only for bigger trees; needs a k200 test first.
- Under 1.5: drop it as a replacement; keep it for best responses and short screens.

**k10 is the hard case for this method.** A k10 row has 10 numbers, so one traversal updates at
most 10 information sets at a decision point; at k200 up to 200, for nearly the same work. A k10
factor is a lower bound for k200 at the same stage only if that ordering, seen early in
training, also holds late. This test doesn't show that.

## Two objections, answered

**Does the discount schedule need the total budget?** No. `--linear 20000,800000` multiplies all
sums by k/(k+1) every 20,000 iterations until iteration 800,000, then never again. A snapshot is
the same file whether or not the run goes on. It is the lab's own shape (40 discounts, ending at
27% of the shortest file); at the 1-hour snapshot it covers about 2 to 3% of the iterations, as
S_4's does at 512M (3.4%). It was not tuned on this test's files.

**Is the production file handicapped?**
- Read rules: none on either side (`table-match`'s default). To try some, add `?read=...` to both.
- Tables and tree: both files must carry the same checksums; checked by `vec_lab`.
- Never-visited and never-averaged sets: both exports follow the same rule (average; if no
  average, the current strategy; if never visited, uniform) and the same rounding.
- Seats: `eval` and `table-match` put the lone file at every seat in turn; both directions are run.
- Bets are always on both files' menu, so nothing is translated.
- Speed: S_4 was trained with the index layout. The dense layout is 1.2 to 1.3 times faster on
  k10 (the project's own benchmark), so divide the factor by 1.25 to compare with production at
  its best. Also check that nothing else ran while S_4 trained: its processor seconds were 3.9
  times its wall seconds, so it had its four cores.

## Threads

Safe for this experiment, not for the repository: threads share the rows without locks, as the
production trainer's do, but with plain loads and stores, so an update can be lost when two
threads write the same row. Measured at 2 threads against 1 at equal processor time (60 s, k10):
-0.65 +- 0.25 bb/100, of which part is explained by 2.3% fewer iterations. Not measured at
4 threads or more. If the 4-thread run loses to a 1-thread run of equal processor time by more
than 2 bb/100, say so and use the 1-thread figure.

## What was seen so far (one thread, small budgets)

On k200 six-lean, against the production trainer (index layout): the vector run that ties 800k
iterations (about 170 processor seconds) needs about 2 to 2.5 s, and the one that ties 3.2M
(about 740 s) about 14 to 20 s. So the factor fell from about 70 to 80 to about 37 to 54 in one
step of 4. This test is there because that fall may go on.
