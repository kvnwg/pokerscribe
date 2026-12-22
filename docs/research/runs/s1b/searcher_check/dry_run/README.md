# The dry run (22 Dec 2026, $0; its figures decide nothing)

In one session's container (4 cores, Rust 1.97.0), by `../lab.sh dry-run` on a six-lean file trained
for 1M iterations at k10 (seed 1,316,474; 1M, k10 and the two lab seeds are the lab's, not Mark 3's).

**1. End to end.** The job ran as `tools/cloud` starts it: from a `git archive` copy of the engine, with
the strategy, the kept leaf tables and their record put in its folder as `REUSE_ARTIFACTS` would. All
its steps ran: sources, strategy, leaf tables linked (sha256 checked, not built), bindings built, then
36 of 36 shards (tables, arena, wide-T, fcpa6, speed run), no failure. `read.py` read them.
What it did not exercise: at this size no arm reached a searched decision in the arena or the speed
run (0 searched, 0 timed), and `e` with the judged archive has no lab file to replay. The free check
covers the first (`../free_check/`); the tests cover the second on stand-ins.

**2. S plays as the judged build played it.** On the same small file, S against R+ at the seven tuning
tables, 42 hands each, with the judged run's own code (engine and `tools/` of `d0a6d568`) and with
today's: every saved value (`resampled`, `diffs`, `decks`) is equal, 294 of 294 hands, 33 of them with a
difference between S and R+. So the run's 14 replays on Mark 3 are expected to pass. The two runs
differ in machine (this container is x86-64, the judged run's was Arm) and compiler, which only the
replays themselves can check.

**3. The launcher.** `tools/cloud launch --dry-run` with `../cloud-s1b-sc.env.example`, placeholder
account names and stand-in k200 files at their real sizes: the config, the engine source and 3 bucket
files bundled; "price $2.3423/h (machine $2.2508, IP $0.0025, disk $0.0890); cap $28.00 buys about
12.0 h"; `c4a-highmem-64`, `SPOT`, `--max-run-duration=11h57m13s`, 320 GB `hyperdisk-balanced`.
Nothing was created.
