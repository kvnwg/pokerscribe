# Route L's free check, at $0 (PLAN.md, section 8)

The free check before Route L's paid run: a lab six-lean blueprint with merged limps (Vlm) and
its control with the limps kept apart (C), both trained afresh to 1,024M iterations on the lab
abstraction (k10, four threads, dense layout, full average, no pruning), then compared as
section 8 writes it, items (i) to (vi). Run in one cloud session's container at $0 under the lab
procedure (crossover `RUNNER.md`): one training after the other, a background keepalive while
they run, checkpoints every 15 minutes so a container restart resumes.

## Training

- `specs/Vlm.json`, `specs/C.json`: the crossover's `Vlm_a` and `C_a` specs
  (`../../crossover/specs/`, PR #240) with fresh seeds, 1,302,939 (Vlm) and 1,302,940 (C)
  (`docs/research/seeds.json`, `s1b-blueprint2-route-l`). Nothing else differs.
- `train.sh RUN 1024000000`: trains through the stages 16M, 32M, ..., 1,024M, keeps each stage's
  strategy file, and writes `results/RUN/train.jsonl` (one line a stage: seconds, sha256 of the
  strategy and checkpoint) and `results/RUN/mem.jsonl` (resident memory every 30 s).
- `train_both.sh`: Vlm, then C. Idempotent: after a restart, rebuild the binaries and tables
  below and run it again; each training resumes from its checkpoint.
- **Since 15 Dec, about 05:30 UTC, C trains in a second container** (the manager's runner,
  branch `claude/s1b-route-l-fc-c`: this folder's `train.sh` on the same build, spec and
  tables), so the two arms train at once. `train_both.sh` was stopped after Vlm's start; here a
  restart runs `bash train.sh Vlm 1024000000` alone. Equal iterations, not equal seconds, are
  what the readings compare, so the two machines don't matter to them; C's results and files
  are checked against this folder's pins before any reading (PR #261).
- **Kevin's decision of 15 Dec: the training on cloud machines** (`LAUNCH_CLOUD.md`,
  `plan.json` amendments 1 and 2, `cloud/`): by the project's CPU quota, one c4a-highcpu-64 Spot
  machine at a time (path S, the default), two at once (P, with a quota of 136) or two
  c4a-highcpu-32 at once (P32); threads the machine's vCPUs, the same for both arms; their stage
  files carried back encrypted by `cloud/relay.py` and checked by `cloud/accept.py`; the readings then run here on them (`FC=/root/fc-cloud
  REC=results/cloud`). Both arms come from the cloud or both from the containers, never one of
  each; the containers' trainings go on as the fallback until the cloud files are in.

Binaries, built from main at c4d6f3c40d656078033db94e1980185df9027bea
(`cargo build --release --locked -p blueprint -p lbr6 -p abstraction --bins`; the bindings with
`PYO3_BUILD_EXTENSION_MODULE=1 cargo build --release --locked -p py --features python`):

| File | sha256 |
|---|---|
| `blueprint` | `7d1665643172e9a1485633e27702df4b3880e99f990bceb899223d8942c72608` |
| `lbr6` | `26d758c7fdef528768993d3b12a5d2978cae1de40dd84db102dd5a316e05dcd8` |
| `abstraction-build` | `1162c71691e1003f95365d76d2591c8c4221a434e0ae9588ace06d2250c643bd` |
| `pokerscribe_engine.abi3.so` | `5da487438ea5c14fcac0375970494e54b3ac59b235b14728bd4c465c6f3babf5` |

The k10 tables, built with that `abstraction-build` as the crossover built them, match the
crossover's `plan.json` sha256s: flop `222620ba...2c2565`, turn `3e4caf69...74e333`, river
`db7e6243...ce36`. `blueprint size` of both specs matches the crossover's `size_k10.jsonl`
(only the seconds differ).

## Readings

Pre-registered in `plan.json` (15 Dec 2026, Vlm still training and C not started), run once by
`readings.sh` after both trainings, read once by `summarize.py`, logged in
`docs/research/experiments.md`. Seeds `s1b-blueprint2-route-l`. The held-out tables are not
played.

| Item | What | Size, seed | Stop before Route L if |
|---|---|---|---|
| (i) | Vlm against C at the seven tables (`compare.py`, "replayed 6 times", each deck one unit), with each file's off-tree share by street | 60,000 hands a table, table i on 1,302,941 + i | pooled z < -2; a table's z < -3; a street where Vlm's off-tree share is above C's at z > 3 (two proportions) |
| (ii) | LBR6-fcpa6 against both, one exploiter (its preflop is C's): De = against Vlm minus against C, all-in equity, deal by deal | 20,000 deals, 1,302,948 | De + 1.96 SE > 10 bb/100; an illegal action |
| (iii) | The arena: Vlm at one seat among five C (`blueprint table-match`) | 3,000,000 deals, 1,302,949 | reported (an illegal action stops) |
| (iv) | BR6 against each file, every seat at once (256M iterations, the lab's budget), valued seat by seat | training 1,302,950; 1,000,000 hands a seat on 1,302,951 + seat | reported only (different menus) |
| (v) | Search on the merged base: the turn-start leaf tables on Vlm (20,000 deals, 16 lanes); S against Vlm at the seven tables on (i)'s decks; S at one seat among five Vlm for the searcher's counts | leaf 1,302,957; 3,000 hands a table on 1,302,941 + i; 1,000 deals on 1,302,949 | a step fails (build, crash); S's pooled z < -2; a decision of S's the engine could not replay; an unsolved or unmet decision; an illegal action |
| (vi) | Coverage: the diagnosis's spots (606 preflop, 364 after the flop, hands the seven tables reached) read by each file and its uniform twin; the share each plays uniformly on limp lines and in pots of four or more | none | on either group, Vlm's share at least 0.05 above C's with McNemar's z at least 2 |

- **Binaries.** Items (i) to (iv) and (vi) use the trainings' build (c4d6f3c, the table above).
  Item (v) uses a build of this branch at 7b86c0f, which has the leaf walk's fix for merged
  limps (b8e0e03): `search` `fe820e25...b3aa3`, the bindings `013984c1...b35d32` (`plan.json`
  has the full sha256s and the commands). `readings.sh` checks every binary, the k10 tables,
  the strategy files (against `train.jsonl`'s records) and the tools (`plan.json`,
  `tools_sha256`) before it plays. Item (v)'s searcher is from before #264 (pot-unit leaf
  values), which S1b's searcher will have: (v) checks that search works through merged limp
  lines, not the leaf values S1b will use (the review's M10).
- **The checkout the readings run from.** After the pin, Route L's reader `tools/s1b_bp2/read.py`
  changed for the review's S1 and M6 (illegal-action counts, a report at each doubling);
  `summarize.py` uses only its `PAIRED_KEYS` and `cluster`, which did not change. The
  pre-registration stays as it is: the readings and `summarize.py` run from a worktree at
  60fd112, the newest commit whose tools are `plan.json`'s, with `REC` naming this checkout's
  records, and their outputs are copied back here:
  `git worktree add --detach /root/fc-tools 60fd112`, then
  `REC=<this folder>/results bash /root/fc-tools/docs/research/runs/s1b/blueprint2/route_l/free_check/readings.sh`
  (with `FC=/root/fc-cloud` and `REC=<this folder>/results/cloud` for the cloud's files), then
  `cp -r /root/fc-tools/docs/research/runs/s1b/blueprint2/route_l/free_check/results/readings <this folder>/results/`.
- **S** is the lab searcher of `../../../b_lab/PREREG_N.md` on Vlm:
  `search6:Vlm?tables=K10&read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=Vlm.leaf&map=1`.
  The searcher's counts come from a small arena run because `compare.py` doesn't report them;
  `compare.py --save` now keeps the Rust strategies' counts by name (`agent_by_name`), so a
  decision of S's the engine could not replay is told apart from one of the base's.
- **Coverage (vi)** follows the diagnosis's lab stand-in (`../../../r0_search/DIAGNOSIS.md`,
  "The lab stand-in"): `spots.py --from` rereads each spot on the file's own tree, and
  `untrained.py`'s rule (the file's probabilities within 0.001 of its uniform twin's at every
  action) marks a spot played uniformly. `coverage.py` takes the two groups: limp lines (a call
  before any raise on the line as Vlm's tree reads it) and the bet spots with four or more
  players in. A spot off either tree is left out of both shares and counted. The rereads pair
  by position (a hand may keep several lines with the same decision); `untrained.py`'s
  by-group figures, which pair by hand and decision, are reported beside them.
- **Order and time.** (i) to (vi) in order, one step at a time on the four cores, each step's
  seconds and peak memory (the process group's proportional set size, so a mapped file shared
  by the workers counts once) in `results/readings/steps.jsonl`; about 10 to 12 container-hours
  (most of it LBR6, BR6 and S). A restart runs `readings.sh` again: the finished steps are kept.
  Amendment 3 (15 Dec, before any reading) lets a second $0 container take item (v):
  `ONLY=v` there, `ONLY="i ii iii iv vi"` here, the same commands, sizes, seeds, builds and
  threads, the results put together before `summarize.py` reads them once
  (`LAUNCH_CLOUD.md`, "Two containers"). At the rates the lab runs measured, (v) is about 3.5
  of roughly 7 hours (S at the seven tables about 3.2: 21,000 hands at 2.2 core-seconds,
  `../../../b_lab/PREREG_N.md`) and the rest about 3.3 (BR6 about 1.7, T about 1,
  the arena 0.35, LBR6 0.05, coverage 0.1), so two containers take about 4 hours.
  Amendment 4 (16 Dec, after the stop at 02:17 UTC and before any reading): S at the stations
  table ran out of memory (4 workers, each keeping 1,024 multiway rounds of about 7 MB), so the
  searcher's name gains `mcache=32` (32 rounds; the same play bit for bit, the search crate's
  `tests/six_multi.rs`), measured at $0 to play a whole table at a peak of 11.6 GB of 15.7. An S
  table saved before it is played again (S at mixed), its first result kept beside it unread, so
  the seven tables carry one searcher name; the steps after it run as before.
  Amendment 5 (16 Dec, 18:25 UTC: after the reading of 11:31 UTC stopped on item (v), `unmet`
  17, and after diagnostic (c), `diag/`; before any rerun; Kevin's decision (c1)): item (v)'s
  searcher is S_off, `iters=400/300/1000&min=32&multi=off` (the blueprint plays every pot of
  three or more players; `mcache=` goes with the multiway search), on fresh seeds: the seven
  tables on 1,316,021 + i, the counts on 1,316,028 (`seeds.json`,
  `s1b-route-l-free-check-amendment5`). The leaf tables are built again here from the plan's
  seed. Item (v)'s stopped results and `summary.json` are kept beside, renamed
  `NAME.before-amendment5.EXT`, unread; `readings.sh ONLY=v` plays item (v) again in this
  container, then `summarize.py` reads all six once. Every size, build and stop rule is as
  before; with `multi=off` the multiway and `unmet` counts are 0 by construction, so the
  rerun's information is S_off minus Vlm at the seven tables.
- **Dry run.** `DRY=1` on stand-ins (the 16M and 32M Vlm stages; two six-test files trained 2M
  iterations for BR6, since a full-size BR6 beside the training would not fit in memory), small
  sizes, results outside the repository, nothing judged.
