# The dry runs (22 and 23 Dec 2026, $0; their figures decide nothing)

## 23 Dec, second time: both ways, after `REVIEW_2.md`

In one session's container (4 cores, x86-64, Rust 1.97.0), by `../lab.sh dry-run`. A six-lean file trained for 1M iterations
at k10 stands in for R4 and one trained for 64M for R+ (the lab's files, not Mark 3's). Dry-run seeds 1,316,474 to
1,316,480.

**1. End to end, all four configs' jobs**, each started as `tools/cloud` starts it, from a `git archive` copy of the engine,
with only the files its `REUSE_ARTIFACTS` names moved across. No shard failed. The outcome is "not read" everywhere, as it must be at this size.

| Way | Job | What ran | `read.py` |
| --- | --- | --- | --- |
| (A) | `leaf-build` | leaf tables, 2,000 deals; the look: median 0.884, none of 1,000 starts at or below 0 | |
| | `strength-r4` | 28 of 28 shards: tables with B0, arena, speed | read alone, and with the next |
| | `exploiters-r4` | 8 of 8 shards: both LBR6 kinds against S_off, R4 and R+ | `--strength`: both runs as one, 22 figures |
| (B) | `leaf-build` on R+'s stand-in | in place of the judged run's build | |
| | `strength-rplus` | 35 of 35 shards: the same as (A)'s without B0, and 14 of S | S_off beside the judged S and B0, deck by deck |

**2. (B) meets shards that another build wrote.** `old_shards.py` played 28 small shards of S and of B0 on R+'s stand-in
with the judged run's own code and bindings (`d0a6d568`) and packed them as the judged archive is packed. (B)'s job, on today's
code, then played the same 14 shards of S: 14 of 14 equal value by value, 84 hands, 9 of them with a difference between S and its blueprint. On the **real** archive, 14 of its shards given to the reader as
replays give back the judged run's +8.72 ± 1.23 (S minus R+) and -14.63 ± 1.13 (R+ minus B0); a test keeps that.

**3. The look at the table goes through every lane, and the bar holds in each** (`lanes.py`, `lanes.txt`). On two sound lab
tables, 45,999 turn starts in 16 lanes: medians 0.909 and 0.884; at or below 0 in 113 and 63 of 735,984; in the worst
lane 3 of the 1,000 sampled starts. The look itself, one lane a start, found none. So the 99% bar stays.

**4. The review's damaged tables**, by its own script, unchanged (`../review_2/stop_blind_spots.py`):

| Table | Median | Above 0 | Before | Now |
| --- | --- | --- | --- | --- |
| Sound | +0.96 | 1.000 | table ready | table ready |
| Built with other bucket tables of the same sizes | +0.96 | 1.000 | table ready | **STOP** |
| Lanes 1 to 15 all zero | +0.96, now +0.00 | 1.000, now 0.063 | table ready | **STOP** |
| One part of 256 starts with the seats swapped | +0.96 | 0.995 | table ready | **STOP** |
| Two parts swapped | +0.96 | 0.989 | STOP | STOP |
| Every start swapped | -0.96 | 0.000 | STOP | STOP |

**5. The k200 tables.** Built again here from their recipe, the three files have the sha256s of the judged build's record;
`prepare.py sources` says `sources match` on them and `OTHER k200 TABLES` on files of the same sizes.

**6. The launcher.** `tools/cloud launch --dry-run` with the four settings files `prepare.py settings` wrote, placeholder
account names and stand-in k200 files at their real sizes. Nothing was created. All `SPOT`, 320 GB
`hyperdisk-balanced`.

| Run | Machine | Price | Proposed cap | `--max-run-duration` |
| --- | --- | --- | --- | --- |
| `s1b-sc-leaf` | `c4a-highcpu-64` | $1.5374/h | $10 | `6h30m15s` |
| `s1b-sc-strength` | `c4a-highmem-64` | $2.3423/h | $15 | `6h24m13s` |
| `s1b-sc-exploiters` | `c4a-highmem-64` | $2.3423/h | $17 | `7h15m27s` |
| `s1b-sc-rplus` | `c4a-highmem-64` | $2.3423/h | $15 | `6h24m13s` |

**7. The reader.** On the free check's shards it gives the same figures as the reader of 22 Dec: all 16 that don't need
the judged S.

**What none of this exercises.** The real sizes: a 118 GB table, its upload, and its copy from the bucket to a play
machine. The judged build and play did all three on R+'s file. What is new at that size is that the table goes up once:
the judged build sent it twice, and the fix (#246) came after it.

## 23 Dec, first time: the two-run plan on the 4,096M file (kept as a record)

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
