# Limp review, design lane (items 7 to 10)

$0, one cloud session's container. Read `PREREG.md` first.

| File | What |
| --- | --- |
| `PREREG.md` | The pre-registration (methods, the benchmark, seeds), and amendment 1 |
| `FALLBACK.md` | Item 7: Mark 3's 2,048M and 4,096M, and the repeat's plan for Kevin |
| `BENCH.md` | Item 8: training two arms at once or one after the other, and the cost |
| `DESIGN_DRAFT.md` | Item 8: the full-scale design, a draft until the other lanes report |
| `ALTERNATIVES.md` | Item 9: fixing the weakness, and better uses of the budget |
| `fallback.py`, `cost.py` | The arithmetic, from published figures; outputs in `results/` |
| `bench.py`, `analyze_bench.py` | The benchmark and its reading; `results/bench.jsonl`, `results/bench.txt` |

Item 10 (`SYNTHESIS.md`) comes when the manager says the lanes are in.

Rerun the benchmark: build `blueprint` and `abstraction-build` (`cargo build --release -p
blueprint -p abstraction` in `engine/`), `abstraction-build build --out K10 --buckets 10`, then
`python3 bench.py --k10 K10 --work WORK phase1`, `phase2`, and `python3 analyze_bench.py`.
About 1.5 hours on 4 cores. Four-thread training is not bit for bit reproducible, so the speeds
differ in detail.
