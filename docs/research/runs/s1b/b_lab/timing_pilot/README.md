# (b)'s timing pilot: the files

The S4/S5 worker's timing pilot for (b), 3 and 4 Dec 2026, $0, on a 4-core container, never
pooled. The figures and what `../PREREG.md` fixed from them are in `../PREREG.md`, "Sizes";
`summary.json` (from `summary.py`) holds the tables' and the arena's figures.

| File | What it is |
| --- | --- |
| `pilot.sh` | the first script: LBR6-wide-T against S (20 deals, seed 1,301,518), then the tables and the arena, which failed (`failed/failed1`, `failed/failed2`) |
| `lbr6.json`, `.out`, `.err`, `.time` | LBR6 against S, from `pilot.sh`, valid |
| `pilot2.sh` | the tables (120 hands each, seed 1,301,516, one `--jobs 1` process a table, four at a time) and the arena (50 deals, seed 1,301,517, `--threads 4`) |
| `table-<table>.json`, `.out`, `.err`, `.time` | each table's saved hands, printout, stderr and CPU time (bash `time`: wall, user, sys) |
| `arena.json`, `.out`, `.err`, `.time` | the arena's report, its line (the searcher's counts are in `other_seats`), stderr and time |
| `summary.py`, `summary.json` | core-seconds a hand and a deal, each table's "replayed 6 times" difference and per-hand sd, the pooled sd, the arena's sd per deal |
| `steps.jsonl` | when each step started, and the restart |
| `failed/` | the attempts that failed, kept as they were |

What failed, and why:
- `failed1`: the tables ran from an old checkout whose `simulate.py` didn't know `search6:`.
  The arena was given `blueprint:` names, which `table-match` doesn't take; it takes file names
  with `--map on`.
- `failed2`: `compare.py --jobs 4` hung. A forked worker waits forever at search6's first
  search, because rayon's thread pool isn't copied by a fork (fixed in #180).
- `failed3`: a container restart at about 23:55 stopped `pilot2.sh` in its first four tables,
  with no output yet. It was rerun from the start.

The paths in the scripts are the worker's container's (`.../scratchpad/s1b_lab`). Binaries,
bindings and files are as `../PREREG.md` lists them.
