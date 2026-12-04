# (b)'s budgets at lab scale: the calibration's files

The S4/S5 worker's timing calibration of Mark 4 (`search6`) on the purified lab R0, 3 Dec 2026,
$0, on a 4-core container with nothing else running. `PLAN.md` is the plan, fixed before
step 1 ran, with the amendments dated before the runs they cover. `RESULTS.md` holds the
results and the decision rule's outcome. `../PREREG.md` says what (b) took from them.

## Files

| File | What it is |
| --- | --- |
| `PLAN.md`, `RESULTS.md` | the plan and the results |
| `calib.sh` | steps 1 and 3 and the probe: records `set.json` (60 deals, seed 900) once, then `search table-latency run` with the options given |
| `calib3b.sh` | step 3b: the same on `set901.json` (300 deals, seed 901) |
| `summary.py` | the solving decisions (over 50 ms) by street and pot type, from a run's `--ms-out` |
| `set.json`, `set901.json` (and `.err`) | the recorded decision sets |
| `step1`, `step3`, `step3b`, `probe_t20`: `.json`, `.ms.json`, `.err`, `.out` | each run's report, its decisions' times, its stderr and its summary (step 1's summary is in `RESULTS.md`) |
| `runs.jsonl` | each run's full agent name and wall time |
| `lbr6_timing/` | the LBR6-wide-T timing runs against the chosen name (below) |

The paths inside the scripts and reports are the worker's container's
(`.../scratchpad/s1b_lab`: `lab_r0.bps`, its `.leaf`, and `bin/`). The bucket tables are k10
(`/root/abstraction/k10`).

## Binaries

- The latency runs used the `search` binary `ed42c913...` (from 0eb230f, PR #172's branch,
  whose code is main's d99725d).
- The LBR6 timing runs used the following builds, and every one plays the same:
  - `dry30`: the same `ed42c913...`;
  - `dry30b`: a build of the `solves` fix, before its comments were trimmed (`1b2f9fcd...`,
    from a281204);
  - `dry3c`: the fix's commit f3421cc (PR #177), `1b6b7ba1...`, which `../PREREG.md` fixes;
  - `dry3f`: `1b2f9fcd...` again, on the same 3 deals as `dry3c`.

## LBR6 timing (`lbr6_timing/`)

```
search lbr6 --against "search6:lab_r0.bps?read=never-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096" \
  --settings wide-t --players 6 --deals 30 --seed 902 --threads 1 --tables /root/abstraction/k10 --out dry30.json
```

The 3-deal runs (`dry3c`, `dry3f`) are the same command with `--deals 3`. Seed 902 is outside
S1b's range, and these runs are never pooled.

- `dry30` and `dry30b` give the same results to the last digit (bb/100 by every measure, by
  seat and by players at the flop). Every count but `solves` matches.
- `solves` goes from 65 to 622. The first build counted only the solves a decision ran
  itself, and missed those that LBR6's range questions run (PR #177).
- `dry30b`: 145 s for 30 deals (180 hands) on one thread, 4.8 s a deal. It ran 20.7 solves and
  38.5 searcher decisions a deal, 4.47 of them searched. There were 15 multiway decisions,
  `past_leaf` 7 (0.61% of decisions), and no fallback, unsolved, work-capped or clock-stopped
  decision.
- `dry3c` and `dry3f` agree in every figure and count.

The bb/100 figures in these runs are timing by-products, not readings.
