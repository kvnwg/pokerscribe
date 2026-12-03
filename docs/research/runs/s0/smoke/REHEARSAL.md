# The smoke test's dress rehearsal (3 Dec 2026)

**A rehearsal of the harness, not S1b's free check.** It ran `tools/smoke_test.py` once on
today's tree, to show the harness works end to end on the real trainer and to give its numbers a
first reading. The free check runs on S1b's tree, once Kevin has decided limps and pruning
(`PREREG.md`). Nothing here is judged. $0, this container (4 cores, 15 GB).

```
python tools/smoke_test.py run --spec docs/research/runs/s0/smoke/rehearsal_spec.json \
    --tables <k10 lab tables> --limp menu --layout dense \
    --pruning '{"warmup": 8750000, "threshold": -3000000.0, "probability": 0.95}' \
    --out <empty directory> --label "rehearsal on today's tree (limps off, dense, plain pruning)"
```

- The tree: `six-lean`, six players, 100 big blinds, the menu's own limps (A, as today), the
  dense layout with the full average (#145), Pluribus's pruning at lab scale.
- The tables: k10, built here with `abstraction-build` (49 s).
- Commit ca3752d, `blueprint` sha256 b4feb442e94f (in `rehearsal/meta.json`). 25 minutes in all,
  exit 0, no flags.
- Raw files in `rehearsal/` (the trainer's lines, the stages, `size`, `bench`, the recovery's
  three runs and reading), with `report.md` and `report.json`. The checkpoints and strategy files
  are not kept. `python tools/smoke_test.py report --out docs/research/runs/s0/smoke/rehearsal`
  makes the same report again from them (checked).

## The numbers

**1. Convergence** (the change of the average strategy at each doubling, lab scale):

| Stage | Change | Factor |
| ---: | ---: | ---: |
| 2M | 0.1559 | |
| 4M | 0.1331 | 0.854 |
| 8M | 0.1127 | 0.847 |
| 16M | 0.0978 | 0.868 |

It falls at every doubling. The stop rule (0.08) isn't met by 16M; at the last factor it would
be about 2 doublings on (64M), a lab figure only. An earlier start of the same rehearsal, stopped
during its 16M session to rerun on the final harness, read 0.1563, 0.1324 and 0.1127 at 2M, 4M
and 8M: four threads don't repeat to the bit, but the curve does.

Training: 16M iterations in 593 s, 26,981 a second on 4 threads (saves included), 5 sessions.

**2. Memory against `blueprint size`'s model:**

| | Measured (GB) | Model (GB) | Share |
| --- | ---: | ---: | ---: |
| Base (the process at its start) | 0.61 | | |
| Resident at a session's end | 2.45 | 2.70 | 0.91 |
| Peak, exports included | 3.35 | 3.63 | 0.92 |

Both are inside the model (the bar is 1.10 times). At k200 the model gives 35.46 GB of arrays
and 53.0 GB at an export's peak.

**3. Checkpoint recovery** (one thread, to 2M, stages at 0.5M, 1M and 2M): run B was stopped by
SIGTERM at 551,572 iterations and resumed there. **Exact**: the checkpoint, the three stage
files and the change readings equal run A's, which trained straight through. The negative
control (a copy of B at the stop, resumed on two threads) differs from A, as it must, so the
comparison can see a difference.

**4. The full run's cost, projected** (a hypothesis; S1b's calibration measures it):

- The bench on the same k10 tables: this tree 34,066 iterations a second against 23,640 for
  Mark 3's algorithm (`reference_spec.json`: the index layout), 1.44 times. Each side's two
  runs: 34,803 and 33,329; 25,317 and 21,962.
- Mark 3 met the stop rule at 1,024M iterations after 3,725 s on 64 threads at k200 (274,923 a
  second), so this tree at about 396,000 a second: **0.72 hours, 46 core-hours, about $1.09**
  on a c4a-highcpu-64 Spot machine (128 GB, which holds the 53.0 GB peak). The low and central
  cases are the same here: the tree has the same information sets as `six-lean`.
- Not counted: boot, the build and the tables (about 0.3 h in Phase 8), the exports and change
  measures, checkpoint saves, the doubling curve's matches and the gate.

**5. Against the current best: TODO**, not run (it depends on the limp choice). Its inputs are
listed in the report and in `PREREG.md`.

## What the rehearsal shows about the harness and the plan

- The harness works on the real trainer: every reading came out, the report recomputes from
  the raw files, and the recovery's control shows the comparison isn't blind.
- The speed ratio is uncertain. On k10 tables over the bench's first 80 s, dense is 1.44 times
  the index; at k200 on the cloud machine it was 1.92 times over 1M to 64M (2.35, 2.02, 1.72 by
  segment, `runs/phase8b/s1a/full_average/BENCH_RESULT.md`). Lab buckets change the ratio, and
  the reference's two bench runs differ by 15%, so the projection's speed is rough both ways.
- Saves are slow on this container's disk: the longest took 28.2 s for a 1.9 GB checkpoint. At
  k200 the dense checkpoint is 35.3 GB, and the cloud bench measured 41 to 45 s, over the
  30-second Spot warning (already a plan item for S1b).
- One export took 5.6 s (the 2M stage) against 0.8 to 0.9 s for the others: once, not a trend.
- Everyone's limps don't fit this container with the dense layout at k10 (15.32 GB of arrays);
  the harness refuses that run before it trains. `PREREG.md`, "Memory", lists the ways round it.
