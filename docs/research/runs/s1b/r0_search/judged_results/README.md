# (b) on R0-P, the judged run's results (11 to 13 Dec 2026)

The judged run of `../PLAN.md` (Amendment 2 and Kevin's decision of 10 Dec), launched from
Kevin's Mac with `../LAUNCH_JUDGED.md`, route B: the build run `s1b-r0s-judged-build`
(c4a-highcpu-64 Spot, launch commit `2396d01c`) and the play run `s1b-r0s-judged`
(c4a-highmem-64 Spot, launch commit `e8f7e623`, with #246). 3,851 of 3,851 shards, none failed;
b, t and p at 30,000 hands at each of the seven training tables. It promotes nothing.

- `report.md`: the launch session's report (phases, summaries, `by_comparison_table`,
  incidents, the build run's recovery, costs, leftovers). Project, bucket and account names left
  out.
- `notes.md`: the launch session's watch notes.
- `sha256.txt`: the sha256 of every downloaded file, as taken on the Mac (paths relative to the
  downloaded folder `s1b-r0s-judged/`). `sha256sum -c` on the unpacked folder passes.
- `build/`: the build run's records (`s1b-r0s-leaf.json`, `s1b-r0s-pfleaf.json`, their `.err`,
  `s1b-r0s-summary.json`, `s1b-r0s-sources.json`, job and bindings). The engine `.so` is left out
  (its sha256 is in `sha256.txt`).
- `results.tar.xz`: the play run's 15,410 downloaded artifacts (each shard's `.json`,
  `.done.json`, `.out`, `.err`; the speed run's records; the play run's summary and sources), as
  `s1b-r0s-judged/results/`. Packed because 15,410 small files are too many for the repository.
- `read.json`: the frozen reader's output, read once by the manager on 13 Dec 2026 on main
  `e8f7e623` (reader sha256 as recorded in `../PLAN.md`):
  `python3 -m tools.s1b_r0s.read --config docs/research/runs/s1b/r0_search/judged.json --results <unpacked>/s1b-r0s-judged/results`

The result and what it means: `docs/research/experiments.md`, "S1b.0: (b) on R0-P, the judged
run, read once" (13 Dec 2026).
