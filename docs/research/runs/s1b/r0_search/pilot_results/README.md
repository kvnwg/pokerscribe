# (b) on R0, the pilot's results (9 Dec 2026)

The pilot of `../PLAN.md`, run `s1b-r0s-pilot` on a c4a-highmem-64 (Spot) from Kevin's Mac with
`../LAUNCH.md`, launch commit `0cd5baa8`: 155 of 155 shards, no retry, no restart, about $1.87 of
its $4.80 cap. Its figures are never pooled or read as a result (PLAN.md, "The pilot"); they size
and cost the judged run.

The downloaded folder came to main with the manager's PR #235:

- `report.md`: the launch session's report (phases, summary fields, `by_comparison_table`,
  incidents, leftovers).
- `notes.md`, `recover.log`: the watch notes and the recovery loop's log.
- `sha256.txt`: the sha256 of every downloaded file, as taken on the Mac (paths shortened to
  `~/s1b-r0s/...`).
- `results/`: the 630 downloaded `s1b-r0s-*` artifacts (each shard's `.json`, `.done.json`,
  `.out`, `.err`; the builds' and the speed run's records; `s1b-r0s-summary.json`;
  `s1b-r0s-sources.json`, what the machine checked: `pilot.json`'s sources, Mark 3's sha256;
  `tools/s1b_r0s`'s pilot test pins that record by its sha256). The leaf tables themselves were
  deleted with the machine's disk, as planned.

Added with the judged run's PR:

- `read.json`: the reader's output, once:
  `python3 -m tools.s1b_r0s.read --config docs/research/runs/s1b/r0_search/pilot.json --results docs/research/runs/s1b/r0_search/pilot_results/results --pilot --judged docs/research/runs/s1b/r0_search/judged.json --price 2.3423 --boot-hours 0.077`
  (`--boot-hours`: the machine created at 04:55:50 UTC, the leaf running about 05:01). Its
  `pilot` block holds the [P] values by the rule as first written (N_T 7,800), the projection,
  the two caps and the odds; its figures for G, H and P are there because the reader prints
  them, not for reading.

What the read gives, and the size Amendment 2 sets for a clear answer (30,000 hands a table):
`../PLAN.md`, "The pilot's read" and "Amendment 2".
