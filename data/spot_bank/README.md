# The spot bank

Decisions where our agents are known to go wrong, each with a reference solve and an EV-loss
tolerance (ROADMAP S0.3, S0-min item 4). The code is `engine/crates/bank` (its README has the
design and the commands); how the bank's method was built, what it holds and what it misses are
in `docs/research/runs/s0/spot_bank.md`. Since 3 Dec 2026 the spots are Mark 3's, harvested and
built on Kevin's Mac (`docs/research/runs/s0/mac_mark3/RESULT.md`, section 3); the lab
stand-in's bank they replaced is at commit b69963b. The tests in `engine/crates/bank/tests/bank.rs` read every
file here.

## Files

- `<id>.json`, one spot each (`bank::Spot`). The id is the class, the street and the players
  in the hand (`r2`, `t2`, `r3`), then the harvest's seed, hand and the length of the history.
- `index.json`: the command that made the bank, each stratum (class, street and players) with
  its quota, candidates solved, how many were over the tolerance or marginal and how many were
  kept, with every recorded loss; and a line for each spot (its id, class, street, players,
  solver, iterations, seconds, pot, teacher error, tolerance, value drift, recorded loss over
  the pot and in big blinds, the reference's own loss, hands and the share pruned), in the order
  the build kept them.

## A spot

- `table`: stacks, blinds, ante and button; `actions`: every action of the hand in tokens
  (`f`, `x`, `c`, `r<to>`); `board`; `hero`, the seat to act.
- `ranges`: for each seat still in the hand, every hand it can hold with its weight, the chance
  its strategy took each of its actions with that hand, scaled to a top of 1. The strategies are
  known exactly (the agent's file and the arena's bots), so the ranges are exact.
- `class`: `all-in-read`, `off-tree` or `limp-read` (G4's mistakes), with a `note`.
- `source`: the agent (here Mark 3, the six-max 1,024M file), the bots in the other seats, the
  harvest's seed and hand.
- `recorded`: the agent's play at the decision for each hand of the hero's range.
- `reference`: the solver, its menu, iterations and seconds, the pot in big blinds, NashConv
  (in big blinds and over the pot: the teacher error), the tolerance (the larger of 0.5% of the
  pot and twice the teacher error), the value drift, the actions at the decision, and for each
  hand its chance at the decision, its value for every action and the reference's own play.

Amounts in a spot's history are chips with a big blind of 100; values in the reference are big
blinds.

## Rebuilding

Spots are made by `bank harvest` then `bank build` (the bank README); the build writes the
spot files and `index.json` into its output folder, which then replaces this one's (this README
apart). A new agent version is checked with `bank check --agent SPEC`, which exits with 1
when a spot's loss is over its tolerance.
