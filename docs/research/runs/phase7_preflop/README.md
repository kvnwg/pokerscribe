# Preflop search of off-menu raises: the plan (pre-registered, not run)

Written 29 Nov 2026, before any run of it. Nothing here has been run on the cloud or on it512M,
and there is no result. The code is in `engine/crates/search` (design: the crate README,
"Preflop search"), off by default (`Settings::preflop` is `None`). Everything is offline and
against agents we own (rule 4).

It was written while the Phase 7 run was in progress and revised the same day, still before any
run of it, once that run's results were on main (`experiments.md`, "Phase 7: the gate run"):
only its sizes and costs, from that run's measured speeds (a match deal took 0.58 s, not the
0.24 s estimated, and LBR `b56_14` against search 0.28 hours for 10,000 hands, not about 2.8),
and G2's hands, which the cheaper LBR allows. That run is the motivation too: LBR `b56_14`
still won +236.5 ± 30.4 bb/100 against search, and before the flop the agent maps off-menu
raises to menu sizes.

## What is compared

- **A**: the Phase 7 gate agent (`runs/phase7/phase7.json`: `leaf_choice` both, `play` average,
  the same caps, it512M, the turn leaf tables of seed 7) with `--preflop on` at the defaults:
  trigger 0.2 (relative, on the pot fraction), target 1% of the pot at the root, at most 400
  iterations, the opponent's and A's continuations both chosen at the flop starts. Its preflop
  leaf tables are built from it512M: 16M deals, seed 8000, 16 lanes, flop starts
  (`search leaf --start flop`).
- **B**: the same agent with the preflop search off, which is the Phase 7 gate agent itself, as
  run (off
  by default changes nothing: `tests/preflop.rs`, and the same hashes of leaf tables, blueprint
  readings and 48 agent decisions on main and on this branch, checked 29 Nov 2026).
- 200 big blinds, heads-up, both agents on the same machine and the same blueprint.

If the agent changes before the launch (a bug fix), A and B follow it as fixed. Nothing in the search is changed or tuned after this plan's job starts; a bug means
the plan is played again from the bench with the same seeds, and both versions are logged.

## Why not head to head, and why not against the blueprint

A only searches after an opponent's preflop raise far from the menu. B and the blueprint raise
only on the menu before the flop (and so does A: its own raises in a preflop solve are the
menu's). So A against B, A against the blueprint and B against the blueprint never trigger the
preflop search: A and B would play every deal the same, a difference of exactly 0. The effect
shows only against an opponent that raises off the menu, so the plan has two:

- **`Rescaled`** (`engine/crates/search/src/paired.rs`): the blueprint with every preflop raise
  that isn't all in made `scale` times as large beyond the call (within the legal range, all in
  at most), and the blueprint after the flop. At scale 4 an open to 2.5 big blinds becomes 7, a
  3-bet from 2.5 to 8 becomes 24.5; an open to 2 becomes 5, which is on the menu (no search
  there). Its ranges are the blueprint's, so it is not a strong opponent: it tests whether A
  answers sizes the menu doesn't have better than B's mapping does. Scale 4 is judged; 2 and 8
  are reported.
- **LBR `b56_14`** (56 sizes from the preflop on): most of its preflop raises are off the menu.
  `fcpa14` is left out: its preflop raises (the pot and all in) are on the menu, so A and B
  play the same against it and it would measure nothing.

## The paired match

`search pair`: each deal (nine cards from the seed and the deal's number) is played four times,
A and then B, each once on the button and once in the big blind against the same opponent, the
cards staying with the seats; every draw comes from the deal, the seat and the decision's number
in the hand, so A and B see the same draws and play the same hand until A searches. A deal's
result is each agent's sum over its two hands in big blinds, scored as the arena's plain figure
(a hand all in before the river by its all-in equity over the boards to come, sampled before the
flop). The measure is **A minus B, deal by deal**, in bb/100 a hand, with its SE from the
deal-by-deal differences. On the deals where the opponent raised on the menu the difference is
exactly 0, which is what makes the pairing tight; `deals_played_differently` counts the others.

AIVAT is not used here: the paired driver doesn't have it, and the difference's variance comes
only from the deals that differ. Adding AIVAT to the paired match would be new code with its own
checks; if Kevin wants it, this plan is revised before the launch, not after.

## The runs, in order (one job, one machine)

| Run | Size | Seeds | Use |
| --- | --- | --- | --- |
| Preflop leaf tables | 16M deals, 16 lanes, flop starts | 8000 | A's flop-start values |
| Decision time (the bench: A against `Rescaled` 4, 4 threads, one decision at a time) | 200 hands | 8091 | per street p50, p95, slowest; the bound check |
| Identity check (`--rescale 1`) | 1,000 deals | 8001 | must give 0 deals played differently |
| Pilot (`--rescale 4`) | 2,000 deals | 8101 | the sd a deal of A minus B, for N; never pooled |
| **Gate G1** (`--rescale 4`) | N deals, chunks of 2,000 | 8201, 8202, ... (chunk k: 8200 + k) | **the paired match** |
| Scale 2 and scale 8 | 2,000 deals each, 1 chunk | 8231 and 8241 | reported |
| **Gate G2**: LBR `b56_14` against A and against B | 28,000 hands each, 28 runs of 1,000 | 8301 to 8328, the same for both | **LBR with off-menu bets** |
| Repeat on fresh seeds (only after G1 and G2 pass) | G1: N deals; G2: 28,000 hands each | G1: 8501, 8502, ...; G2: 8601 to 8628 | for adopting it |

- **The bench and its bound**: the bench plays A against `Rescaled` 4 (`search bench --rescale
  4`), since against the blueprint it would never search before the flop. The bound for the
  preflop is the same rule as Phase 7's: twice the worst case at the cap on this container's
  CPU, rounded up. The largest preflop tree measured here (an open to 6 big blinds, 390 nodes)
  costs about 20 ms an iteration on 4 threads with both players choosing, 8 s at 400 iterations,
  so **preflop 20 s**. The flop, turn and river keep Phase 7's bounds (40 s, 65 s, 2 s): after a
  searched preflop the flop's tree is the same size, only its ranges change. If a street is
  over, the job ends after the bench and plays no match.
- **The identity check**: at scale 1 `Rescaled` is the blueprint, so every deal must give A and
  B the same result. Any deal played differently stops the job: the off switch, the cache or the
  draws would be wrong, and the cause is found before anything else is run.
- **N** = (2.5 x sd / 10)^2 deals, sd the pilot's sd a deal of A minus B in bb/100: the deals
  that see an edge of 10 bb/100 at 2.5 SE. Rounded up to a multiple of 2,000, at least 4,000,
  at most 40,000. Above sd 800 the cap binds and the edge seen at 2.5 SE is 2.5 x sd / 200
  bb/100. N and the seeds are written down before the gate match is played.
- **Chunks** are pooled with the mean weighted by deals and SE = sqrt(sum((n x se)^2)) / sum(n).
- **LBR, paired**: the same seeds against A and B, so each hand is the same deal; the
  difference is LBR's result against A minus its result against B, hand by hand (`search
  compare`), pooled over the 28 runs with equal weights.

## The pass rules

- **G1**: the pooled gate match has z = (A minus B) / SE >= 2.5. Read on the gate match alone:
  no extra deals, no other seeds, no pooling with the pilot, the other scales or the repeat.
- **G2**: LBR `b56_14` wins less against A than against B by at least 2.5 SE of the paired
  difference: z = (LBR against B minus LBR against A) / SE >= 2.5.
- **For adopting it** (CLAUDE.md, ground rules): G1 and G2 both pass, and then both pass again
  on the fresh seeds of the repeat, each read alone. Only then may the default become on, as a
  new agent version with this entry's numbers; anything less leaves it off. The job plays the
  repeat only after G1 and G2 pass.
- **Reported, not judged**: scales 2 and 8 (A minus B with their SE), A's and B's own win rates
  against each opponent, LBR's win rate against each agent, the preflop solves (how many, how
  often per hand, re-solves, iterations, exploitability, the share of flop starts valued from the
  tables rather than checked down, solve times), and the decision times in the match and LBR.

## What each gate can see

- **G1**: at 2.5 SE an edge of 10 bb/100 for N below the cap, 2.5 x sd / 200 at the cap. The
  Phase 7 pilot's plain sd was 994 a deal (search against the blueprint). A minus B is 0 on the
  deals where the opponent raised on the menu (or not at all) and noisy on the others, so its sd
  is likely 0.6 to 1 times that (600 to 994), and N 24,000 to the cap of 40,000 (at sd 994, an
  edge of 12.4 bb/100 seen at 2.5 SE).
- **G2**: in Phase 7 LBR `b56_14`'s paired difference between search and the blueprint had an
  SE of ±33.9 bb/100 at 10,000 hands, so 28,000 gives about ±20 and a fall of about 51 bb/100
  shows at 2.5 SE; A and B are paired more tightly than search and the blueprint (they play
  the same hand whenever LBR's preflop raise is on the menu, or it calls or folds), by an amount
  the run measures. For scale: LBR `b56_14` won +423.4 against it512M and +236.5 against search.

## Sizes and costs

The machine and the speeds are the Phase 7 run's, measured (`runs/phase7/results/summary.json`,
`experiments.md`, "Phase 7: the gate run"): one c4a-highcpu-64 Spot ($24.72 for 17 hours, about
$1.45 an hour; the figures below use the planned $1.476); a match deal (two hands, one searching
seat each) 0.58 to 0.59 s; the bench 0.22 hours; LBR against search 0.28 hours for 10,000 hands
of `b56_14` (1.03 for `fcpa14`); the turn leaf build about 2.4 hours (the 17 hours less the
timed steps, the start and the upload). Peak memory 40.3 GB.

- **A paired deal** is four hands with one searching seat each: two match deals, 1.17 s, so a
  chunk of 2,000 deals is about 0.65 hours. A's preflop solves add little: a preflop line is
  solved once and cached (`Rescaled` reaches a few hundred preflop lines, each 0.1 to 4 s on one
  thread), and `Rescaled`'s larger raises end more hands before the flop.
- **LBR against A** asks A's answer to each of its preflop sizes, each off-menu one a preflop
  solve; those are cached too, but LBR reaches more lines (a few thousand). Taken as up to 3
  times LBR against B: 0.78 hours for B and up to 2.4 for A at 28,000 hands.
- **The preflop leaf build** walks the turn starts under each flop start too, so it is at least
  the turn build's work: 1.29 times the turn build on the test blueprint here, so about 3.1
  hours (1.93 GB at 16 lanes). It could be more at 200 big blinds.

| Step | Hours | Cost |
| --- | ---: | ---: |
| Start: the machine, the Rust build | 0.25 | |
| The turn leaf tables: Phase 7's, from the bucket (rebuilt: 2.4 h) | 0.1 | |
| The preflop leaf tables | 3.1 | |
| Bench (200 hands) | 0.25 | |
| Identity check (1,000 deals) | 0.33 | |
| Pilot (2,000 deals) | 0.65 | |
| Gate G1, N from 4,000 to 40,000 | 1.3 to 13.0 | |
| Scales 2 and 8, 2,000 deals each | 1.3 | |
| Gate G2: LBR `b56_14`, 28,000 hands against A and against B | up to 3.2 | |
| Upload at the end | 0.08 | |
| **In all, without the repeat** | **10.6 to 22.3** | **$15.6 to $32.9** |
| The repeat (G1 at N, G2 again), only after a pass | 4.5 to 16.2 | $6.6 to $23.9 |
| **In all, with the repeat** | **15.1 to 38.5** | **$22.2 to $56.8** |
| **Cap (`BUDGET_USD`)** | | **$60** |

- **Likely**: N from 24,000 to 40,000 (above): 17.1 to 22.3 hours ($25.2 to $32.9) without the
  repeat, 28.1 to 38.5 hours ($41.5 to $56.8) with it.
- **A cheaper choice for Kevin, before the launch**: G1 sized for an edge of 20 bb/100 instead
  of 10 (N = (2.5 x sd / 20)^2, the same floor, step and cap): N about 6,000 to 16,000 at the
  sds above, 2.0 to 5.2 hours a G1, so 16.4 to 22.9 hours and $24.2 to $33.8 with the repeat. An
  edge of 10 bb/100 is Phase 7's rule, so it is the plan here.
- **Other savings**: without scales 2 and 8, 1.3 hours ($1.9) less. B's LBR could come from the
  Phase 7 run's files if A were played on its seeds (7401 to 7410, 10,000 hands): 0.28 hours
  less, but tied to that run's files and its smaller size, so not taken.
- **Memory**: the Phase 7 run's 40.3 GB, plus the preflop tables (1.93 GB) and the preflop solve
  cache (4,096 solves of at most about 1 MB, so at most about 4 GB): under 50 GB of the 128.
- **These are estimates**: the leaf build's ratio is from the test blueprint, and LBR against A
  is a guess bounded at 3 times. The cap stops the run without changing the plan: the results
  so far are kept and it goes on after a resume.

## To be built before the launch (not built here)

- **The job**: `plan_job.rs` plays the Phase 7 plan only. This plan needs its steps (the preflop
  leaf build, the bench with `--rescale`, `search pair` in chunks, LBR with `--preflop on`, the
  repeat) as a `tools/cloud` job, and a checker of its arithmetic from the downloaded results
  (as `runs/phase7/gate.py`), with a test that its seeds and caps match this file. Every command
  it needs exists (`search leaf --start flop`, `bench --rescale`, `pair`, `lbr`, `compare`).
- **The go-ahead**: Kevin approves the plan, the cap and G1's edge (10 or 20 bb/100).
