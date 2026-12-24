# Limp review, design lane (items 7 to 10)

$0, one cloud session's container. Read `PREREG.md` first.

| File | What |
| --- | --- |
| `PREREG.md` | The pre-registration (methods, the benchmark, seeds), amendments 1 and 2 |
| `FALLBACK.md` | Item 7: Mark 3's 2,048M and 4,096M, and the repeat's plan for Kevin |
| `BENCH.md` | Item 8: training two arms at once or one after the other, and the cost |
| `DESIGN_DRAFT.md` | Item 8: the full-scale design, a draft until the other lanes report |
| `ALTERNATIVES.md` | Item 9: fixing the weakness, and better uses of the budget |
| `fallback.py`, `cost.py` | The arithmetic, from published figures; outputs in `results/` |
| `bench.py`, `analyze_bench.py` | The benchmark and its reading; `results/bench.jsonl`, `results/bench.txt` |
| `x4_split.py` | Item 9, step 2: Route L's x4 split by where the files part and who limped; not run yet (below) |
| `SYNTHESIS.md` | Item 10, closed on 24 December; the answer is in `../README.md`. As written on 23 December: the recommendation against S1b's base (Mark 3's 4,096M), with the remedies screen (item 5) folded in; which tree each outcome of the remedies' next rung would pick, written before it was read; the pre-registered design and its price; the router and Route L's file as options that need no training. Still open: the rung, item 1 at 512M, the x4 split. Start here |
| `synthesis.py` | Item 10's arithmetic: pass probabilities at the formal sizes, costs at measured rates; `results/synthesis.txt`; tested by `app/tests/test_limp_synthesis.py` |
| `results/sizes_k200.md`, `turn_starts.rs` | The trees' slots at 200 buckets and their two-player turn starts (for time, memory and leaf tables), and the counting helper |

Where `SYNTHESIS.md` differs from `DESIGN_DRAFT.md`, `ALTERNATIVES.md` or `FALLBACK.md`, it
supersedes them (its section 14 lists the changes).

Rerun the benchmark: build `blueprint` and `abstraction-build` (`cargo build --release -p
blueprint -p abstraction` in `engine/`), `abstraction-build build --out K10 --buckets 10`, then
`python3 bench.py --k10 K10 --work WORK phase1`, `phase2`, and `python3 analyze_bench.py`.
About 1.5 hours on 4 cores. Four-thread training is not bit for bit reproducible, so the speeds
differ in detail.

## The x4 split (`x4_split.py`)

**Not run, and not on Kevin's Mac**: it doesn't have the disk for both full-scale files and the
shards. It is priced as an add-on to a later paid reading (`SYNTHESIS.md`, section 7.4), about
$0.40 to $0.60. The commands below are the same on any machine with the files.

The script's notes give the input format in full. In short, from the repository's root, with
the app's virtual environment and the engine bindings built (`./setup_mac.sh`):

```
P=docs/research/runs/s1b/limp_review/design
.venv/bin/python -I $P/x4_split.py --selftest              # seconds, no files needed
.venv/bin/python -I $P/x4_split.py --selftest-replay       # seconds, compare.py round trip
# the shards: Route L's x condition, <results>/s1b-bp2-s4096-x-<table>-<k>.json, 1,400 files
.venv/bin/python -I $P/x4_split.py replay --strategies DIR --tables K200 --out ROWS --limit 60 ONE_SHARD.json
.venv/bin/python -I $P/x4_split.py replay --strategies DIR --tables K200 --out ROWS --jobs 8 RESULTS_DIR
.venv/bin/python -I $P/x4_split.py summarize --json $P/results/x4_split.json --text $P/results/x4_split.txt ROWS
```

`DIR` holds `strategy-4096000000.bps` (Mark 3's 4,096M) and `route-l-4096000000.bps` (L4096);
`K200` the k200 tables. The `--limit 60` run times one shard (its rows are never counted as
done). The full replay is resumable: run it again and finished shards are skipped. Every
replayed hand must reproduce both recorded results exactly; the summary counts any that don't.
Commit the two `results/x4_split.*` files; the rows (about 0.4 GB) stay on the machine.

How long: the replay plays each hand once (twice where the files part), against 12 plays for
the run itself, and skips hands whose recorded figure is exactly 0. Here, on lab files, it
ran about 50 hands a second a process; the full-scale files are larger and memory-mapped, so
the `--limit 60` run gives the real rate. At 20 to 50 hands a second on 8 processes, the
840,000 hands take about 0.6 to 1.5 hours.

Tested here (`app/tests/test_x4_split.py`): the rules on synthetic rows; a compare.py round trip
with rule-engine variants; and, by hand, a 240-hand round trip with two lab blueprint files
(S and L2 at 16M), every hand reproduced exactly. Those test figures were not read.
