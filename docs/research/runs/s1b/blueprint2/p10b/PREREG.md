# Part 10b: the storage rule's checks on design B's shared storage (pre-registered 15 Dec 2026)

Part 10b of design B (`../INTERFACES.md`, section 3 part 10, and section 7). $0, this
container (4 cores, 15.7 GB, no swap). **Written and committed before any of the checks below
runs.** Before it only deterministic counts ran: the k10 tables' build and design B's size
model (section 9). Nothing here trains on a paid machine or spends anything.

## 1. The rule and the checks

The storage rule (ROADMAP section 13, item 3; CLAUDE.md, "Strategy storage"): any change to how
a strategy is stored passes BR6 and LBR6-wide-T as well as the ordinary matches, plus strategy
equivalence, checkpoint recovery and a test at representative scale where they apply, with the
tolerance of every stochastic test written down before it runs. Design B stores every postflop
decision point's regrets, averages and strategy by storage group (E4a, part 2's rule
`spr13`), so the rule applies. INTERFACES part 10b lists the checks:

| | Check | Kind | Section |
| --- | --- | --- | --- |
| C1 | Strategy equivalence: the permuted-identity tests of parts 3 to 7 (and the parts' tests on built tables) | exact | 2 |
| C2 | Checkpoint recovery: part 3's tests, and a lab run stopped and resumed | exact | 3 |
| C3 | BR6 on the shared file and on two exact files | stochastic, tolerance in section 4 | 4 |
| C4 | LBR6-wide-T on the same three files, paired by deal | stochastic, tolerance in section 5 | 5 |
| C5 | The ordinary matches | L1's (part 10c, PR #258): cited, not run here | 7 |
| C6 | Representative scale: design B built, its dense layout's size, 1M iterations at k10 | measured; memory procedure fixed in section 6 | 6 |

**Verdict.** 10b's checks **pass** when C1, C2, C3 and C4 pass and C6 completes. C6 can also
end **blocked** (design B's run does not fit this container under section 6's procedure): its
measured figures then go to the project owner, and 10b is reported as passing its other checks
with C6 blocked, never as complete. A failure of C1 or C2 is a bug: it is reported with the
failing case and nothing else in 10b is read as passing until it is fixed. A failure of C3 or
C4 is a storage-rule failure of design B's sharing at lab scale and goes to the project owner
with L1's verdict beside it. Every reading is read once, at its fixed size; nothing is rerun
or extended after a miss (no more deals, hands, iterations or seeds), and no group-sequential
looks are used. The storage rule's whole verdict for design B is 10b's checks and L1's
together; `RESULT.md` states both once L1's is in.

## 2. C1: strategy equivalence (exact)

The contract tests of parts 3 to 7 that compare a permuted identity (every decision point its
own group, numbered backwards: mathematically the unshared game) with the unshared game, number
for number, and coarse shared games with the index: every test in

| Part | File |
| --- | --- |
| 0 | `engine/crates/blueprint/tests/bp2_p0_groups.rs` |
| 3 | `engine/crates/blueprint/tests/bp2_p3_dense.rs` |
| 4 | `engine/crates/blueprint/tests/bp2_p4_file.rs` |
| 5 | `engine/crates/blueprint/tests/bp2_p5_play.rs`, `engine/crates/lbr6/tests/bp2_p5_lbr6.rs` |
| 6 | `engine/crates/search/tests/bp2_p6_leaf.rs`, `engine/crates/search/tests/bp2_p6_job.rs` |
| 7 | `engine/crates/search/tests/bp2_p7_read.rs` |
| 9 | `engine/crates/blueprint/tests/bp2_p9_stream.rs` (serialization: the streamed file byte for byte) |
| all | `engine/crates/blueprint/tests/bp2_golden.rs`, `engine/crates/search/tests/bp2_golden.rs` (unshared unchanged) |

run with `cargo test --release --locked -p <crate> --test <file>`, and their tests on built
tables, run with `-- --ignored` and the k10 tables of section 4 (`BLUEPRINT_TABLES`):
`bp2_p3_dense` (the trainer on built tables: a shared run's groups recorded and checked, two
sessions one run, dense equal to the index), `bp2_p9_stream`, and `bp2_p7_read` (the agents'
cells path; `BLUEPRINT_OTHER_TABLES` the k5 tables, `abstraction-build build --buckets 5`).
Part 8's built-table tests (mixed 1,000-bucket tables over k200) are left out: they check bucket
tables, not storage. **C1 passes** when every listed test passes and none is skipped. The whole
suite (`cargo test --release --locked` in `engine/`) also runs on the branch, as CI does.

## 3. C2: checkpoint recovery (exact)

(a) Part 3's tests (in C1's run): `a_shared_dense_run_stopped_and_resumed_is_the_run_in_one_session`,
`a_map_changed_between_stop_and_resume_is_refused`, `a_run_is_resumed_only_with_its_spec_s_share`,
`a_fresh_run_s_record_follows_its_game` and, on built tables,
`the_trainer_records_and_checks_the_groups_on_built_tables`.

(b) **A lab run stopped and resumed.** S's spec (section 4) on **one thread** (cfr: a run on one
thread is deterministic and resumes bit for bit; several threads never repeat), training seed
1,308,037, to N = 4,000,000 iterations, with `blueprint train`:

- ONE: `blueprint train --spec R.json --dir one --until 4000000`, one session.
- STOPPED, three sessions in one directory: `--until 1000003` (a stop off every boundary of the
  linear weighting's 437,500 iterations); `--until 4000000` stopped by SIGTERM 120 s after it
  starts, wherever it is (the trainer saves on SIGTERM; the iteration it reached is recorded);
  `--until 4000000` to the end.

**C2(b) passes** when `same_run.py one stopped 4000000` holds: the two checkpoints byte for
byte, the two `groups.json` byte for byte, and the two strategy files at 4M with the same
probabilities byte for byte and the same header in every field but `train_seconds` (the wall
clock). C2 passes when (a) and (b) pass.

## 4. C3: BR6 (stochastic)

**The arms.** Three trainings of one configuration, two exact and one shared:

| Arm | What | Training seed |
| --- | --- | --- |
| X1 | six-lean, exact (every decision point its own storage) | 1,308,031 |
| X2 | the same, the second exact run (the reference pair with X1) | 1,308,032 |
| S | six-lean with `"share": "spr13"` (part 2's rule) | 1,308,033 |

- **The configuration**: S1b's lab configuration, `../../p_lab/spec.json` (sha256
  `3c1c7ddbae81f549a9707dc1be5caba3fecf91fcda8b36f5d5298b3ce7dfb5b7`): six-lean, six players,
  100bb, the k10 tables, the cloud trainer's settings scaled by 1/16 (integer regrets, the floor
  -3.1M, linear weighting every 437,500 to 17.5M), no pruning, the dense layout with the full
  average, 4 threads. `specs.py` writes the three specs from it, changing only the seed and,
  for S, `share`. The same configuration as L1's arms (`../l1/PREREG.md`), trained here on
  seeds of their own.
- **Tables**: k10, `abstraction-build build --out /root/abstraction/k10 --buckets 10`, built
  in this container; checksums river dcea9e9f1c2c1500, turn b472b71710cced64, flop
  2e5a07f7749f10bd, the `.abs` files' sha256 those of
  `runs/s0/evaluation/bank_np/results/k10_sha256.txt` (checked).
- **Training**: `blueprint train --spec ARM.json --dir runs/ARM --until 64000000
  --every-minutes 20`, one arm after another, nothing else running. 64M is the lab's read of the
  cloud's 1,024M, the read every earlier storage check used (`phase8b/s1a/NO_WORSE.md`,
  `full_average/RESULT.md`, the E1 and E1b banks). A stop by the container (SIGTERM, a
  restart) resumes from the last checkpoint with the same command and is recorded.
- **Binaries**: `blueprint` and `lbr6` built in release (`--locked`) from this branch at the
  commit that adds this file, before any run; their sha256 in `results/binaries_sha256.txt`.

**The reading.** `blueprint respond --strategy runs/ARM/strategy-64000000.bps --out ...
--iterations 256000000 --threads 4 --seed 1308034 --value-hands 1000000 --value-seed
1308035` on each of X1, X2 and S (for S the exact responder of part 4: the responding seat
trained on exact decision points, the fixed seats read from the shared file). BR6(F) is its
`bb_per_100`, SE(F) its `std_err` (the valuation's).

**C3's rule**: let H be the exact arm with the larger BR6. **C3 passes** when
BR6(S) - BR6(H) <= 2.5 sqrt(SE(S)^2 + SE(H)^2) (about 4.2 bb/100 at SEs of 1.2): BR6 finds no
more against the shared file than against the more exploitable of two exact runs, beyond 2.5
SE. One-sided, since a shared file BR6 exploits less passes the no-worse question; it is the
full-average check's bar (`full_average/declared.md`) read against the reference pair as
`full_average/RESULT.md` proposed, and L1's BR6 flag (`../l1/PREREG.md`, section 6), here judged.

Reported beside it, deciding nothing: S - X1, S - X2 and X1 - X2, each with its bar, the
full-average check's two-sided form (|S - X1| and |S - X2| both within their bars); a **flag**
when |X1 - X2| exceeds its bar (the reference pair disagreeing beyond the valuation's SE means
BR6's own training noise is not small here, and C3's reading is weaker than assumed); the E1b
bank's BR6 on the same configuration (six runs, +5.15 to +6.20, `bank_np/results/br6-*.json`)
as context.

## 5. C4: LBR6-wide-T (stochastic)

**The reading.** `lbr6 --against blueprint:runs/ARM/strategy-64000000.bps --settings wide-t
--deals 6000 --seed 1308036 --threads 4 --load map --out ... --deal-rows ...` on X1, X2 and S:
the same 6,000 deals for the three, paired by deal. Per deal, bb/100 on **all-in equity**
(`all_in_equity` over `hands`), which decides; A6 (`a6`) and actual chips beside it.

**C4's rule**: let H be the exact arm LBR6 wins more against (the larger mean, all-in equity).
d_i = (S's figure on deal i) - (H's figure on deal i); x and SE the mean of d and its standard
error over the 6,000 deals. **C4 fails when x >= 2.5 SE**, and passes otherwise: LBR6-wide-T
wins no more against the shared file than against the more exploitable of two exact runs,
beyond 2.5 paired SE. This is the rule `full_average/RESULT.md` proposed ("no further from
either than the two are from each other, plus 2.5 paired SE"), as L1 reads it.

Reported beside it, deciding nothing: S - X1, S - X2 and X1 - X2 paired by deal, on all-in
equity, A6 and actual chips; each file's own figure; the same rule on A6; and **the
INTERFACES form**: the same rule on the first 3,000 deals (`lbr6`'s deals are fixed by the seed
and their number, so the first 3,000 of a 6,000-deal run are the deals a 3,000-deal run plays).

## 6. C6: representative scale (measured)

Design B: `six-bp2-b`, six players, 100bb, `"share": "spr13"`, the k10 tables, `limp` its menu's
(`sb`).

(a) **The game and its groups**: `BP2_FULL_B=1 cargo test --release --locked -p abstract_game
--test bp2_p2_groups -- --ignored` (part 2's pinned counts and fingerprint for design B),
with its peak memory.

(b) **The dense layout's size**: `blueprint size --stack 100 --menu six-bp2-b --buckets 10
--players 6 --share spr13`, counted before this file (section 9): 738,108,681 slots, 343,377,196
information sets in 16,544,238 groups (preflop 1,119,024, flop 381,768, turn 3,433,254, river
11,611,192), the dense arrays 9.25 GB, the checkpoint 8.86 GB, the strategy file 1.48 GB; the
count's own peak 6.64 GB (the full tree and its groups).

(c) **Memory before training**: `p10b_scale` (`engine/crates/blueprint/examples/p10b_scale.rs`)
opens the run as `blueprint train` does (tables, game and groups, dense layout, the solver's
arrays allocated and not written) and prints the resident memory and its peak, then stops.
Spec: `p_lab/spec.json`'s training settings with `menu` `six-bp2-b`, `share` `spr13`,
training seed 1,308,038. Measured under `memwatch.py` (VmRSS and VmHWM every 2 s, and the
kernel's peak at exit).

(d) **The decision.** With B the peak measured in (c) and A the model's dense arrays (9.25 GB),
the projection is P(T) = B + A + 0.25 GB x T + 0.5 GB (T threads' traversal buffers, and the
checkpoint writer and the streamed export's window). The limit is L = 14.5 GB (the container's
15.7 GB less what the rest of the container holds). The training runs on the largest T of 4, 3,
2, 1 with P(T) <= L, with huge pages as `blueprint train` asks. If none fits, it runs once more
on 4 threads with the arrays on 4 KiB pages (`--huge-pages off`): then only the pages training
writes become resident, so it measures what 1M iterations need rather than the whole arrays.
Every C6 run ((c) and (e)) is watched: `memwatch.py` sends SIGTERM when the resident memory
passes L (the trainer then saves and stops) and SIGKILL at L + 0.5 GB, so the container itself
is never run out of memory. If the training is stopped, **C6 is blocked** and the measured
figures go to the project owner: no smaller game, fewer buckets or fewer iterations is tried in
its place (that would be a trade-off under safeguard 1).

(e) **The training**: `p10b_scale --spec B.json --dir runs/B --until 1000000 --threads T
[--huge-pages off] --every-minutes 20`: one session of 1M iterations, its checkpoint, then the
strategy file written block by block (`blueprint::export_streamed`, part 9's export, which
holds a block and a window, not the file). Reported: iterations a second, peak and final
resident memory (and VmHWM in time, so the training's peak and the export's are told apart),
the checkpoint's size and save time, the export's seconds, information sets visited.

**C6 completes** when (a) passes and (e) reaches 1M iterations, saves its checkpoint and writes
its strategy file, whose checksum `blueprint info` and a full load (`StrategyFile::load`
through `blueprint info`) accept. Memory against the model is reported, not judged: a flag
when the training's peak exceeds (B + A) x 1.10 with huge pages (the model then understates
design B's memory).

## 7. C5: the ordinary matches (L1's)

The ordinary matches of the storage rule for design B are L1's (part 10c, `../l1/PREREG.md`):
the seven tuning tables against two exact runs, LBR6 fcpa6 and LBR6-wide-T, at 64M and 256M,
with BR6 and the arena reported. 10b does not run them again; `RESULT.md` cites L1's verdict
once it is merged.

## 8. Seeds

Allocation `s1b-bp2-p10b`, 1,308,031 to 1,308,045 (`docs/research/seeds.json`, milestone
S1b-2, as L1's `s1b-bp2-l1`; `python tools/seeds.py check 1308031 1308045 --use s1b-bp2-p10b`).

| Seeds | Use |
| --- | --- |
| 1,308,031; 1,308,032; 1,308,033 | training of X1; of X2; of S |
| 1,308,034; 1,308,035 | BR6: the response's training; its valuation hands (all three files) |
| 1,308,036 | LBR6-wide-T's deals (all three files, paired by deal) |
| 1,308,037 | C2(b)'s lab run (ONE and STOPPED alike) |
| 1,308,038 | C6's training |
| 1,308,039 | the dry run (section 10); never read |
| 1,308,040 to 1,308,045 | held: only to rerun a step that could not complete (a crash or a stop, never a result), and the PR says which |

## 9. What ran before this file

- The k10 tables' build (deterministic; checksums and sha256 as in section 4).
- `blueprint size` for design B (deterministic, section 6(b)); its output is kept as
  `results/size_b_k10.json` with its memory line.
- `p10b_scale` was compiled, not run.

## 10. The dry run (after this file, never read)

`run.sh WORK dry`: X1, X2 and S to 300,000 iterations, BR6 at 2M iterations valued on 20,000
hands, LBR6-wide-T on 12 deals, C2(b) to 300,000 iterations (stops at 100,003 and after 10 s),
and C6's (c) and (e) on six-lean shared instead of design B ((e) to 50,000 iterations on 4
threads), all on the dry seed 1,308,039; C1 and C6(a) are not part of it. Its only
use is to check that the scripts run and `summarize.py` reads every output. Its results stay
in the scratch directory and are not committed or read.

## 11. Order, time, files

Order: C1 (about 30 min), C2(b) (two runs of about 11 min), C6 (a), (c), (d), (e) (under an
hour), the three arms (about 45 min each), BR6 on each (about 30 min each), LBR6-wide-T on each
(about 15 min each). About 6 hours at $0. `summarize.py` (which computes sections 3 to 6's rules from `results/`) is
committed before the first BR6 or LBR6 reading completes. A container restart resumes: `run.sh`
skips every step whose result is there, and the trainings resume from their checkpoints.

| File | What |
| --- | --- |
| `PREREG.md` | This file |
| `specs.py` | Writes X1.json, X2.json, S.json, R.json (C2's) and B.json (C6's) from `p_lab/spec.json` |
| `run.sh` | Runs every step (and the dry run) |
| `memwatch.py` | Runs a command and records its memory (VmRSS and VmHWM, the kernel's peak at exit), with the optional guard of section 6(d) |
| `same_run.py` | C2(b)'s comparison |
| `summarize.py` | Every figure, rule and flag of sections 3 to 6 and the verdict, from `results/` |
| `results/` | What the run writes: specs, binaries' sha256, test logs, training lines, memory, every reading (LBR6 deal rows gzipped), `summary.txt` and `summary.json` |
| `RESULT.md` | The result, written after the readings |

## 12. Differences from INTERFACES part 10b, raised once

1. **The configuration** is `p_lab/spec.json`, not `phase8b/s1a/lab_dense_spec.json`: that file
   holds the cloud's own schedule, a snapshot-mean dense block and pruning, as L1's
   pre-registration explains (its section 8, item 1). `p_lab/spec.json` is the 1/16 schedule the
   description names, with the full average and no pruning, as S1b trains.
2. **LBR6-wide-T reads 6,000 deals a run**, not 3,000: the manager's decision of 3 Dec 2026 for
   plans pre-registered from then on (`EVALUATION.md`, 7.2), as L1. The INTERFACES form (3,000
   deals) is computed on the first 3,000 and reported, so either can be read without another run.
3. **The deciding LBR6 figure is all-in equity**, A6 beside it, as L1 and every S1b lab check
   since the P check (A6's validation did not cover a shared file).
4. **The references are trained here** (X1, X2): `NO_WORSE.md`'s I and A are index runs with
   pruning and their files are not kept, and L1's E1 and E2 are in L1's container.
5. **C6's memory procedure adds one step** to INTERFACES' (fewer threads, then report): a run on
   4 KiB pages under a guard, which keeps the test as specified (same game, buckets and
   iterations) and measures what it writes. The model (section 6(b)) puts the whole arrays and
   the tree at about 15.9 GB, over this container.
