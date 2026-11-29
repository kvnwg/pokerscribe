# Preflop search of off-menu raises: the checks (pre-registered, not run)

Written 29 Nov 2026, before any run of them. Nothing here has been run on the cloud or on
it512M, and there is no result. The code is in `engine/crates/search` (design: the crate README,
"Preflop search"), off by default (`Settings::preflop` is `None`). Everything is offline and
against agents we own (rule 4).

**How it is judged is Kevin's decision** (29 Nov 2026, from the Phase 7 - 8 session's proposal),
pre-registered here as he made it. The checks are run by the Phase 7 - 8 session's
`tools/cloud` job and checker (the `preflop` slot of its checks run); this file is what that job
and checker are held to. Why now: in the Phase 7 gate run (`experiments.md`, "Phase 7: the gate
run") LBR `b56_14` still won +236.5 ± 30.4 bb/100 against search, and before the flop the agent
maps off-menu raises to menu sizes.

## The agents

- **A**: the Phase 7 gate agent (`runs/phase7/phase7.json`: `leaf_choice` both, `play` average,
  the same caps, it512M, the turn leaf tables of seed 7) with the preflop search on, at its
  defaults: trigger 0.2 (relative, on the pot fraction), target 1% of the pot at the root, at
  most 400 iterations, both players choosing at the flop starts. Its preflop leaf tables are
  built from it512M: 16M deals, seed 7, 16 lanes, the flop starts (`search leaf --start flop`).
- **B**: the Phase 7 gate agent as run, the preflop search off.
- **Switching it on**: `--preflop on` on any `search` command that plays the search agent
  (`match`, `lbr`, `bench`, and the Slumbot session's `serve` if it reads the agent's options
  the same way), with the preflop leaf tables next to the strategy file
  (`<strategy file>.pfleaf`). The tables are built by `search leaf --strategy F --tables DIR
  --start flop --deals 16000000 --seed 7 --lanes 16`, or by the leaf job's config with `"start":
  "flop"` (`search --config ... --checkpoint-dir ...`). With `--preflop on` and no tables, the
  agent refuses to load (an error naming the file), so a run can't pass for one with the search
  on when it played without it; and since the `search` binary ignores options it doesn't know,
  any other option starting with `--preflop` (such as `--preflop-search`) is refused. Off is the
  default; `--preflop off` says so.

## The checks (Kevin's decision)

1. **No harm**: A against the blueprint reproduces the gate's chunk 1 (seed 7601, 2,000 deals,
   `runs/phase7/results/match-01.json`) bit for bit: the same results on every figure the
   report gives. The blueprint raises only on the menu before the flop, so A never searches
   there and must play exactly as B did; any difference means the option changes play where it
   shouldn't (or the build or the machine doesn't reproduce Phase 7), and the checks stop.
2. **LBR with off-menu bets**: LBR `b56_14` (56 sizes from the preflop on) against A and against
   B on the same seeds, so each hand is the same deal for both: 20,000 hands each, 20 runs of
   1,000, seeds 7401 to 7420. The measure is LBR's result against A minus its result against B,
   hand by hand (`search compare`), pooled over the runs with equal weights. **Passes when
   z <= -2.5** (LBR wins less against A by at least 2.5 SE).
3. **The same on fresh seeds**: 20,000 more hands each, seeds 7421 to 7440, read alone (not
   pooled with check 2), **z <= -2.5**.

If all three pass, the preflop search is **switched on for the Slumbot match** (the agent there
gets `--preflop on`). If any fails, it stays off and the Slumbot match plays without it. Nothing
in the search is changed or tuned after the checks start; a bug means they are played again from
the start with the same seeds, and both versions are logged.

- **Seeds**: 7401 to 7410 are the seeds of Phase 7's LBR `b56_14` runs (10,000 hands against
  search and the blueprint, reported there); nothing in the preflop search was tuned on them,
  and the checks play LBR against both A and B on every seed. 7411 to 7440 haven't been used.
- **What check 2 can see**: in Phase 7, LBR `b56_14`'s paired difference between search and the
  blueprint had an SE of ±33.9 bb/100 at 10,000 hands, so 20,000 gives about ±24, and a fall of
  about 60 bb/100 shows at 2.5 SE. A and B are paired more tightly than search and the
  blueprint were (they play the same hand whenever LBR's preflop raise is on the menu, or it
  calls or folds), by an amount the run measures.
- **Reported, not judged**: LBR's win rate against each agent, A's preflop solves in the LBR runs
  (how many, re-solves, iterations, exploitability, times: the LBR summary's `solves.preflop`),
  and check 1's timings.

## Costs (the preflop checks only)

From the Phase 7 run's measured speeds on one c4a-highcpu-64 Spot (`runs/phase7/results/`,
about $1.45 an hour; $1.476 used here): a match deal 0.58 to 0.59 s, LBR `b56_14` against search
0.28 hours for 10,000 hands, the turn leaf build about 2.4 hours. A's LBR runs ask A's answer to
each of LBR's preflop sizes, each off-menu one a preflop solve; preflop lines are cached, but LBR
reaches a few thousand, so LBR against A is taken as up to 3 times LBR against B.

| Step | Hours |
| --- | ---: |
| The preflop leaf tables (1.29 times the turn build, the ratio on the test blueprint; 1.93 GB) | 3.1 |
| Check 1: 2,000 deals against the blueprint | 0.33 |
| Check 2: LBR, 20,000 hands against A (up to 1.7) and against B (0.56) | up to 2.2 |
| Check 3: the same on fresh seeds | up to 2.2 |
| **The preflop checks** | **up to 7.8 hours, about $11.6** |

The machine's start, the turn tables from the bucket and the upload are shared with the rest of
the Phase 7 - 8 job, whose cap is set there. If check 1 fails, checks 2 and 3 aren't played.
Memory: the Phase 7 run's 40.3 GB, plus the preflop tables (1.93 GB) and the preflop solve cache
(at most about 4 GB).

## An option, noted (not run, not costed)

A paired match was proposed first and is kept only as an option, outside Kevin's decision: A and
B each play the same deals, with the same draws, against `Rescaled` 4 (the blueprint with its
preflop raises made 4 times as large beyond the call, an opponent we own), and A minus B deal by
deal is the measure (`search pair --strategy F --rescale 4 --deals N --seed S`;
`engine/crates/search/src/paired.rs`). It would measure the search against an opponent that
raises off the menu with the blueprint's ranges, where LBR measures what a best response can
still take. It needs its own plan if it is ever run. `search bench --preflop on --rescale 4`
times the preflop search against that opponent (against the blueprint it never searches).
