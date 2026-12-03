# S1a's free check (2 Dec 2026, $0, this container's 4 cores)

The free small check of the memory layout's cloud no-worse run (`../NO_WORSE.md`, "The free
check", where the results are read). Run in a scratch directory (the absolute paths in the
scripts are the container's scratchpad); kept here as run.

| File | What |
| --- | --- |
| `declared.md` | The readings, the candidate and the stop rule, written before any 64M result |
| `declared2.md` | The post-hoc schedules (part 2), the chosen one's remaining readings (part 3), the mean with all-zero snapshots counted as uniform (part 4) and BR6 against every snapshot and against the current strategy (part 5), each written before its reading, with the rule that chose the schedule |
| `index.json`, `dense.json` | The lab specs: `six-lean`, 100bb, k10, the cloud trainer's settings scaled by 1/16; `dense.json` adds a snapshot every 2M from 2M |
| `train.sh`, `train.jsonl` | The three runs to 64M (dense, index I, index A), one after another; their lines. A's first session was stopped at 12,956,388 iterations by the container's 2-hour limit on a background command (it saved on SIGTERM) and resumed by hand with the same command (the `resume` line) |
| `snapmean.rs.txt` | The scratch tool (a `blueprint` example, not committed as code) that writes a dense run's file with the mean of any subset of its snapshots after the flop, as the trainer does; `variants.jsonl` shows that on all 32 it is the trainer's file byte for byte |
| `eval.sh` to `eval5.sh` | The readings of `declared.md` and of parts 2 to 5 (each step skipped if its result is there, so they were run in parts under `timeout`) |
| `steps.jsonl`, `variants.jsonl` | When each reading started; the schedules built |
| `results/` | The arena and LBR6 reports (`arena-*.json`, `lbr6-*.json`), BR6's lines (`br6-*.json`), LBR6-wide-T's reports (`lbr6-widet-*.json`), `compare.py`'s output for each table (`tables-*.out`). The per-deal LBR6 rows and the per-hand table files (14 MB) are not kept; every figure read from them is in `free_check.json` |
| `summarize_free.py`, `free_check.json`, `summary.txt` | Every reading in one JSON and in text: the arena (with sd a deal and the no-worse figure), LBR6 per file and paired by deal (each file minus I, A and C on each seed; pooled over the seeds; the schedules against each other), the tables (per table and pooled, sd a hand), BR6 |

Names: `I` the index run's file, `A` the second index run's, `C` the first plan's candidate
(snapshots 20M to 64M every 4M), `var-<schedule>` the others (`cur` the current strategy
alone, `f32e8` from 32M every 8M, and so on; `all` every 2M from 2M, the trainer's own file;
`f4e4`, from 4M every 4M, the chosen one; `f4e4u` the same with every all-zero snapshot counted as uniform).

Seeds: the registry's `s1a-layout-free-check` (1,301,901 to 1,301,999).
