# The dry runs (22 and 23 Dec 2026, $0; their figures decide nothing)

## 23 Dec: both runs of the plan on the 4,096M file

In one session's container (4 cores, x86-64, Rust 1.97.0), by `../lab.sh dry-run`: a six-lean file trained for
1M iterations at k10 stands in for R4 and one trained for 64M for R+ (the lab's files, not Mark 3's). Dry-run
seeds 1,316,474 to 1,316,480.

**1. End to end, both jobs.** Each ran as `tools/cloud` starts it, from a `git archive` copy of the engine.
- **Run 1** built the leaf tables (1,000 turn starts, 2,000 deals, 67 s), kept them under the name run 2 asks for,
  and read their values back: median 0.884, no turn start below 0.
- **Run 2** got the strategy, R+'s file, the tables and their record as `REUSE_ARTIFACTS` would put them there.
  It checked the sha256s and the table's header, linked the tables instead of building them, and played 36 of 36
  shards with no failure: tables with B0, arena, wide-T and fcpa6 against S_off, R4 and R+, speed runs.
- `read.py` read them and gave no outcome, as it must at this size.

**2. Today's leaf builder writes what the judged run's wrote.** The same lab table built with the judged run's
code (`d0a6d568`) and with today's: 73,598,400 of 73,598,400 values equal; the headers differ in the build time
only.

**3. The look at a table's values catches what it is meant to.** `tools/s1b_sc/leaf_build.py` measures, at a
sample of turn starts, how closely the values follow the strength of the hands:

| Lab table | Median | Caught by `prepare.py table` |
| --- | --- | --- |
| sound (two files) | 0.908 and 0.884 | passes |
| seats swapped | -0.908 | yes |
| every value the same | 0 | yes |
| values moved to the next turn start | 0.906 | **no**: only the header's list of turn starts guards against that |

**4. A few hands would not catch it.** S_off with the seats-swapped table against its blueprint, 240 hands at each
of the seven tuning tables (seeds 1,316,463 to 1,316,469): **+5.6 ± 11.2** bb/100, with
a difference in 76 of the 1,680. No visible loss, from a table that is wrong everywhere; a reading sharp enough to show
one takes tens of thousands of hands. So the stop between the runs reads the values, not play.

**5. The launcher.** `tools/cloud launch --dry-run` with both settings examples, placeholder account names and
stand-in k200 files at their real sizes. Nothing was created.

| | Run 1, `s1b-sc-leaf` | Run 2, `s1b-sc` |
| --- | --- | --- |
| Machine | `c4a-highcpu-64`, `SPOT`, 320 GB `hyperdisk-balanced` | `c4a-highmem-64`, `SPOT`, 320 GB `hyperdisk-balanced` |
| Price | $1.5374/h | $2.3423/h |
| Cap | $10.00 buys about 6.5 h (`--max-run-duration=6h30m15s`) | $28.00 buys about 12.0 h (`11h57m13s`) |

**6. The reader.** It was relabelled for R4. On the free check's shards it gives the same 14 figures and the same
outcome as the reader of 22 Dec.

**What none of this exercises.** The real sizes: a 118 GB table, its upload, and its copy from the bucket to run
2's machine. The judged build and play did all three on R+'s file. What is new at that size is that the
table goes up once: the judged build sent it twice, and the fix (#246) came after it.

## 22 Dec: the plan on R+ (kept as a record)

The one job of that plan ran end to end on the same lab file, 36 of 36 shards. It would have replayed 14 shards of
the judged S to show that today's code plays as the judged build did. That was shown here on a small file: S
against R+ at the seven tuning tables, 42 hands each, with the judged run's code and with today's, 294 of 294 hands
equal, 33 of them with a difference between S and R+. The plan on R4 has no S and pairs nothing with the judged
shards, so it has no such replay.
