# A3: faster subgame solves, scripts and results

Item A3 of `docs/research/IDEAS.md` (1 Dec 2026). The write-up is in
`docs/research/experiments.md`, "A3: faster subgame solves". Everything here ran in a cloud
container (4 vCPU, Intel Xeon at 2.1 GHz) at $0.

Three switches of `subgame`, each off by default and each in its own pull request, stacked:

| Part | Switch | Example that measures it |
| --- | --- | --- |
| (b) the update rule | `SolveConfig::method`, `--method dcfr+`, `pcfr+`, `pdcfr+` | `engine/crates/subgame/examples/methods.rs` |
| (a) f32 storage (and the `[action][combo]` layout under it, not a switch: the same answers) | `SolveConfig::precision`, `--precision f32` | the same, `--precision f32` |
| (c) warm starts | `cfr::solve_warm` with a `WarmStart` | `engine/crates/subgame/examples/warm.rs` |

The measurements were made with one build of the last branch, which has all three, against
a build of main; both with A1's release profile (`lto = "fat"`, `codegen-units = 1`, set
here through `CARGO_PROFILE_RELEASE_LTO=fat CARGO_PROFILE_RELEASE_CODEGEN_UNITS=1`).

## Scripts

1. `spots.sh DIR`: the search's timing spots (`runs/phase9/measure`), as A1 used them.
2. `measure.sh`, with `MAIN` (main's `fingerprint` example, A1's
   `engine/crates/subgame/examples/fingerprint.rs`), `A3` (the A3 build's release directory)
   and `SPOTS` set:
   - speed in ABBA order: main, every rule with f64 and with f32, the same again, main;
     the 40 answer-key spots to 0.2% (4 threads, the median of 3 solves each), and the
     search's spots at the search's own settings (turns to 2% with 300 iterations at most
     on 4 threads, rivers to 0.5% with 1,000 at most on 1 thread);
   - iterations to the target with the average checked after every iteration (`--exact`);
   - warm starts, each way of starting, on the answer keys after a change of IP's sizes
     and after an added size, and on the search's turn spots.
3. `summary.py`: the tables of the write-up from `results/`.
4. `memory.sh` (same `A3` and `SPOTS`): the peak memory of one solve with f64 and with f32
   storage, two rounds, in `results/memory.tsv`.

## Results

`results/`: every file `measure.sh` and `memory.sh` wrote. In each, `fingerprint` is FNV-1a over every bit
of the answer (iterations, exploitability, values, trace, every probability), and NashConv
is twice the exploitability (two players, zero-sum).

## The no-worse check (pre-registered, not run)

`no_worse_slot.json` is A3's no-worse check as a slot of the Phase 7 checks job
(`tools/slumbot/job.py`, its `no_worse` step; `runs/phase7_slumbot/README.md`, check 6): the
gate agent with DCFR+ and f32 storage against the gate agent, Part B's design, its own seeds
in a 69xx block. A test (`tools/slumbot/tests/test_job.py`) keeps it as planned. Its size at
200bb and what that costs: `experiments.md`, "The no-worse step in the checks job". Nothing
is launched without Kevin's go-ahead and cap.
