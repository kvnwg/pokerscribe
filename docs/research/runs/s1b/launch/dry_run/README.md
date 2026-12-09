# The launch pipeline's dry runs, at $0 (8 Dec 2026)

`PLAN.md`, "The pipeline". What ran in this container (4 vCPUs, x86_64, 15 GB) and what it
showed. Nothing here measures C: the sizes are a few hands and deals a shard. The runs below
were made with the engine changes that are now PR #228 (`first_deal`, `mcache`) in the tree;
they were moved there on 8 Dec so that this PR touches nothing r0_search's configs pin.

## 1. Every phase on the real engine

`tools/s1b_launch` on the real `search` binary, compare.py, b0_arena.py and the bindings, with a
lab file and k10 in Mark 3's and k200's place, at `--tiny` sizes, the searcher S_pf (every
component: N, M and P). The script is `run.sh` here, the log `run.log`.

- **The lab file.** The registered lab_n (`f9d4ea25...`) isn't in this container, so it was
  trained again from `p_lab/spec.json` (64M, stages 16M, 32M, 64M, 4 threads, 45 minutes). The
  copy is `33513e35...`: the blueprint README says a run on more than one thread isn't
  repeatable to the bit. So the leaf tables can't be checked against the lab's (`3948899e...`).
  Section 3 checks the leaf job against the other route to the same file instead.

**The run at the launch commit** (9febcadb, a clean checkout, 8 Dec, 20:27 to 21:31 UTC; the
log is `run.log` here). The commits after it change only `read.py`'s printed stop lines, their
test, and documents; the readings below were done again at the PR's head (item 4).
1. **Bench** (89 shards, every kind, 20:28 to 20:54): exit 0, complete, no shard failed. The
   leaf job built the leaf (20,000 deals, 504 s wall, 1,125 CPU s, 0.86 GB peak) and the pfleaf
   (20,000 flop deals, 162 s, 324 CPU s, 1.43 GB), each recorded with both digests (section 3's
   table). The sources record holds the search binary's sha256 (`55599cda...`). Every
   condition has a rate and a private peak (0.46 to 1.39 GB a shard here); no shard had a major
   page fault. The reading: exit 0, stops 1, 2 and 4 PASS, **stop 3 STOP**, `verdict: STOP`.
   Stop 3 fired on fish247: C against B0 at -331 ± 11.6 bb/100 over 12 hands (pooled over the
   seven tables -70.3 ± 73.1, z -0.96). At 12 hands a table that SE means nothing; the point is
   that the stop is computed and printed with its figure and bar. At the real bench's 120 hands
   a table it fires by chance about 7% of the time with no edge (`PLAN.md`, "Stops").
2. **Leave-one-out** (100 shards, a new folder with the bench's parts, 20:54 to 21:13): exit 0,
   complete. The leaf tables were put together again from the bench's parts in 4 s with the
   same tables sha256 (`67637840...`); nothing was built. The reading: exit 0; N, M and P each
   **DROP, mixed** (at a few hands C and C-x mostly tie at 0.0 ± 0.0, and KEEP needs every
   figure above 0 in both runs); per-table regressions triggered and pooled on mixed, stations
   and fish247 for M, each "unresolved", none to Kevin. At these sizes none of it says anything
   about N, M or P: it shows the rule and the regressions are read.
3. **Gate** (95 shards: run and repeat, every condition, the reported rows, 21:13 to 21:31).
   The first start was stopped by SIGTERM once 12 shards were done: it exited 75 (stopped, to
   be started again) with 13 done and 9 interrupted. The second start ran the other 82, none
   twice, and exited 0; complete, no shard failed. The leaf tables again came from the bench's
   parts with the same tables sha256. The reading: exit 0, `verdict: FAIL`, as it must be at 12
   hands or deals a condition: every strength condition is under z 2.5 (the arena at z -1.05
   and 1.02, the held-out tables pooled at -1.54 and -1.10 with each table beside them, the
   equilibrium board at 1.60 and -0.53), and every exploiter's Δe + 1.96 SE is above its Te.
   Each exploiter row carries Δe against R0 and against R, the unpaired and paired SEs, Δe on
   A6, the illegal actions on each side (none), the figures by players at the flop and the
   searcher's counts (no fallback in 540 decisions on fcpa6's repeat). The reported rows are
   there: C against R0 at every table, the rake arena (-32.2 ± 80.0 bb/100) and the decision
   speed (9 decisions; median 11 ms, p95 and worst 5,141 ms, no fallback, no deadline
   violation, no major fault).
4. **The readings again at the PR's head** (8bc5dbf3: `read.py` prints each stop's figure and
   bar). The three readings were done again on the same results with that code: exit 0 each,
   and each reading identical to the run's own.

None of these figures measures C: lab_n and k10 stand in for Mark 3 and k200, and the sizes are
a few hands a shard. What the run shows is that every step runs on the real engine, finishes,
restarts and is read, and that the readings' rules are applied.

## 2. `tools/cloud launch --dry-run` with the settings example

The example (`../cloud-s1b-launch.env.example`) copied with placeholder project, bucket and
account names, `BUDGET_USD=4`, a full-scale bench config (`make_config --phase bench --searcher
S --kept ...` on stand-in records), and stand-in k200 files at their real sizes:
- "bundle ... (build mode, 148 MB): config/bench.json, engine-src.tar.gz,
  python-requirements.txt, run.json, supervisor.py, 213 trainer file(s) under files/", with
  `files/k200/` at 1449675, 14289343 and 123332276 bytes;
- "price $2.3423/h (machine $2.2508, IP $0.0025, disk $0.0890); cap $4.00 buys about 1.7 h";
- the gcloud line: `c4a-highmem-64`, `SPOT`, `--instance-termination-action=STOP`,
  `--max-run-duration=1h42m27s`, `debian-12-arm64`, `boot-disk-size=320GB`,
  `hyperdisk-balanced`, `provisioned-iops=4000`, `provisioned-throughput=1000`.

Nothing was created. The only call that went out was a read of the placeholder bucket's state,
which failed (401) and was shown as an empty bucket.

## 3. The leaf job against `search leaf --work`

The bench builds the leaf tables with the leaf job (`search --config ... --checkpoint-dir`);
r0_search's judged run builds the kept copies with `search leaf --work`. Both call the same
`leaf_job::run_file`, so the same strategy, tables, deals, seed, lanes and part size should give
the same tables. Checked on the same lab file and k10, 20,000 deals each, `search leaf` on two
threads (8 Dec, 20:28 to 20:44 UTC):

| File | Route | Whole-file sha256 | Tables sha256 | Tables bytes |
| --- | --- | --- | --- | --- |
| leaf (seed 7, 16 lanes) | leaf job, the bench above | `f24d9919...` | `67637840...` | 294,393,600 |
| leaf | `search leaf --work` | `2ef64b19...` | `67637840...` | 294,393,600 |
| pfleaf (seed 1,301,558, flop starts, 7 lanes) | leaf job, the bench above | `849d917a...` | `50926071...` | 1,360,303,308 |
| pfleaf | `search leaf --start flop --work` | `965a10cf...` | `50926071...` | 1,360,303,308 |

The tables agree; the whole files differ only in the header's build seconds and strategy path,
which the tables sha256 leaves out (`job.leaf_digests`). Every build of this leaf so far, the
earlier attempts' included, has had its own file sha256 and the same tables sha256. So a kept copy from r0_search
holds the tables this job would build, and the job checks a kept copy by its whole-file sha256
(the file as r0_search kept it) and a build by its tables sha256.

## 4. The gate in two launches, its exploiters read by the rule (9 Dec 2026)

`PLAN.md`, rows q, j, r and s. `run.sh` here, with the same lab file and k10, at a clean local
merge of the q, j, r and s branch (9920d7db, the same tree as the PR's head) with PR #228
(fd92aa1f), not pushed: commit fd5b83f6. The log is `run-q.log` (the two lines before the
restart below: `run-q-first.log`).

- **A restart.** The container restarted during the bench, once one shard was done (00:06 to
  00:14 UTC). `run.sh` was started again on the same folder at 00:15. The job kept the leaf and
  the pfleaf it had built (`"state": "kept"`, with their sha256s) and the shard already done,
  and ran the other 88.
1. **Bench** (89 shards, to 00:31): exit 0, complete. The reading is the 8 Dec one's: stops 1,
   2 and 4 PASS, stop 3 STOP on fish247 (-331 ± 11.6 bb/100; pooled -70.3 ± 73.1). The
   exploiters' figures it gives the gate (the sds of a deal's result in bb/100, from 12 deals):

   | Exploiter | sd on C | sd on R0 | sd paired | ρ | CPU s a deal, C | CPU s a deal, R0 |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | fcpa6 | 528.2 | 275.9 | 494.5 | 0.38 | 22.11 | 0.97 |
   | wide-T (wide-H the same) | 510.7 | 1,215.9 | 1,290.8 | 0.06 | 33.33 | 0.86 |
2. **Leave-one-out** (100 shards, to 00:54): exit 0, read exit 0.
3. **The rule.** C1's, C2's and the whole gate's configs were each made with `--exploiters
   cheapest --sd-from` the bench's reading. Each records the rule and the same costs of the
   exploiter condition (both runs) at those sds and rates: unpaired 2,312.6 CPU hours, j
   2,758.9, r 1,302.4, **s 1,134.0**, so s. (Sds from 12 deals and lab_n's rates at k10: the
   hours say nothing about the real gate's cost. j costs more than the registered sizes here
   because the paired sd for wide-T came out at 1,290.8, against 783 in the planning figures.)
   The plan:
   - fcpa6: β 1 and C and R0 on the same 12 deals. R0's extra deals wouldn't pay at ρ 0.38
     and R0's low cost a deal, so s is j (sized 34,436 deals on each side).
   - wide-T and wide-H: β 0.0247, C on 12 deals and R0 on 18 (sized 12,722 and 176,419). At
     `--tiny`, R0 plays one shard more than C where its sizing says more.
4. **C1** (71 shards: the strength readings and the reported rows, to 01:07): exit 0, complete.
   Read alone: `verdict: FAIL`, as at 12 hands it must be. A real C2 is launched only on NEXT.
   This one ran anyway, to check it.
5. **C2** (32 shards, the exploiters): stopped by SIGTERM once 12 shards were done. It exited
   75 at 01:12, with 16 started, 12 done and 4 interrupted. The second start ran the other 20,
   none twice, and exited 0 at 01:22.
6. **C1 with C2, read as one gate**: exit 0, `verdict: FAIL`, parts strength and exploiters.
   The strength readings are the 8 Dec ones on the same deals: z -1.05, 1.60 and -1.54 (arena,
   equilibrium board, held-out tables) in the run, 1.02, -0.53 and -1.10 in the repeat. Every
   exploiter row is read under s (`"reading": "control"`), its estimate beside the unpaired
   and paired figures and A6's:

   | Row | Δe | SE | C deals | R0 deals | a | b | Te | Passes |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
   | run, fcpa6 | -138.8 | 179.0 | 12 | 12 | 1 | 0 | 10 | no |
   | run, wide-T | -233.4 | 157.2 | 12 | 18 | 0.675 | 0.325 | 20 | no |
   | run, wide-H | -200.8 | 374.7 | 12 | 18 | 0.675 | 0.325 | 20 | no |
   | repeat, fcpa6 | -54.8 | 51.8 | 12 | 12 | 1 | 0 | 10 | no |
   | repeat, wide-T | 88.0 | 172.9 | 12 | 18 | 0.675 | 0.325 | 20 | no |
   | repeat, wide-H | -416.3 | 245.9 | 12 | 18 | 0.675 | 0.325 | 20 | no |

   On fcpa6, β 1 makes a 1 and b 0: the paired reading. On the run's wide-T row the unpaired
   SE was 201.1 and the paired 159.7. No row passes: at 12 deals every Δe + 1.96 SE is above
   its Te.
7. **The whole gate in one launch** (`--part all`, 103 shards, to 01:43): exit 0, complete,
   `verdict: FAIL`. `same_results.py`: the parts ran the whole gate's 103 shards, none missing
   and none extra. The 138 result files (60 comparisons, 64 LBR6, 8 table matches, 6 B0 arena)
   are the same once the timings are left out, and so are the two readings, once the decision
   speed is left out as well.

**A fix to the check.** As first run (the log), the comparison listed the 32 exploiter shards'
LBR6 reports as differing. Their deal rows (`.csv`) were the same byte for byte. The reports
differed only in `stats.local_ms_by_opponents`, LBR6's milliseconds of local best response by
the number of opponents: a timing field the pattern missed (`_ms$` doesn't match `_ms_` inside
a key). `same_results.py` now leaves it out with the other timings. Run again on the same
folders, both forms exit 0: "differing: none" and "readings ...: the same".

None of these figures measures C either. What the run shows is that the rule picks a reading
from the bench's figures and records it, that both parts and the whole gate play the plan it
gives, that C2 restarts, and that read.py reads s on the real engine's deal rows, with the same
result whether the gate runs as two launches or one.

## What these don't cover

The rented machine's image (aarch64, tools/cloud's bootstrap, the real memory and disk, Mark 3
at k200, the kept tables' 119 GB): `PLAN.md`, "Still needing the rented machine's image", and D0.
