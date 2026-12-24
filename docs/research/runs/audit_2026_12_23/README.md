# The engineering audit of 23 December 2026

An independent review of the whole project, asked for by the owner. $0: free machines, our own bots, recorded
hands from a public dataset. Nothing here is part of the engine, and no held-out table was used.

| File | What it is |
| --- | --- |
| `REPORT.md` | The report: what's strong, what's weak, what to stop, the new roadmap, ten decisions |
| `APPENDIX.md` | Every number behind it, the exam's rules, and the roadmap step by step |
| `OUTSIDE_REVIEW.md` | An outside review of the report, and what changed because of it. **It overrules the report where they differ** |
| `specialists/` | The working reports of the audit's lanes and its two reviewers. `programs.tar.xz`: the small programs they wrote, as they ran |
| `programs/` | The programs worth keeping, with their paths set to this folder |
| `sources_as_run.tar.xz` | Every program exactly as it was run, older versions too |
| `results.tar.xz` | The raw outputs. `RESULTS.txt` lists the files |

**Status:** the owner said yes to all ten decisions on 23 December 2026. Number 6 (one test instead of two) is
not carried out, see `OUTSIDE_REVIEW.md`. Two answers came the same evening, both good: search also beats strong
strangers in the lab (`programs/x32/README.md`), and the council passed its test on the full-size file
(`../council_full_size/RESULTS.md`). The trainer's speed test was repeated with two new seeds and holds: 22.9
times (22.6 to 23.5; `../trainer_repeat/RESULTS.md`). The tree for the next full-size file is chosen: MWI
(`../tree_choice/RESULTS.md`).

**How to read a number.** bb/100, one standard error after the ±. M is measured, E is estimated, R is taken from the
project's own records. "Lab" means small files with 10 card groups, or files trained for an hour.

## Programs

They depend on the engine by path. Build each in its own folder with `cargo build --release`.

| Folder | What it does |
| --- | --- |
| `vec/` | The faster trainer as a prototype, and its test against today's trainer (`README.md` there) |
| `x24/` | The council, the thinking step, the opponent readers and their tests. `council.sh`, `hard.sh` and `late.sh` show how to call it. It holds everything of the older programs x14, x16, x18 and x20. Don't reuse its `random_style` (APPENDIX.md, section 4) |
| `x12/`, `x15/` | B0 in one seat, and B0's moves behind the council's gate |
| `x21/`, `x22/` | Bigger trees with the fast trainer: matches, weaker tables, attackers |
| `x32/` | Search against strangers and against copies, with the reading written before the run |
| `search_checks/` | Is a search setting any good? Two checks that take minutes and need no matches |
| `pops/` | The model players. `small-*` and `big-*`: 8 types each, average tables learned from recorded hands. `doubles-*`: a small network and style numbers that copy single players. No hands, names or ids |
| `recorded_hands/` | How those were learned: the public PHH dataset, HandHQ part (MIT licence), 2009 |

The models learned from hands with professionals aren't published here.
