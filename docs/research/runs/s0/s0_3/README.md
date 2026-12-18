# S0.3: the spot bank grown and the three abstraction errors (18 Dec 2026, $0)

RESULT_PLAIN

Pre-registered in `PREREG.md` (committed at cf19d8f, before any error of the sample was
measured). Everything ran in one container (4 cores, 15 GB); no cloud spend.

## What was measured

Three abstractions of the six-max blueprints after the flop, each as the EV loss at the
decision of a "student" solve that changes that one abstraction from the reference, everything
else held fixed (`ROADMAP.md`, S0.3; `PREREG.md`, section 7; `engine/crates/bank/src/errors.rs`):

- **Card buckets**: the hands of both players tied by their k200 bucket (Route L's tables, byte
  for byte) at every decision of the current street; later rounds exact.
- **Bet menu**: the street solved with `six-lean` at every decision, exact hands.
- **Off-tree translation**: where the hero faces a bet off `six-lean`, the hand solved again with
  the bet replaced by the menu size(s) the blueprint reads it as, the answer moved back to the
  real bet; Route L's reading rule (`never-all-in+near-all-in`) and Mark 3's.

Each is scored against the bank's reference for the spot (exact `subgame` on two-player turns
and rivers, the multiway solver on three-way rivers, rich menus), which states its own teacher
error and value drift: a loss under the larger of the teacher error and twice the drift is "not
resolved".

The spots: a lab blueprint of Route L's game (six-lean, merged limps, 100bb, lab buckets: Route
L's files are not reachable here) played the training set's bots in S0's five lineups, 200,000
hands each; one in ten of its turn and river decisions became candidates, and every decision was
counted by stratum (street, players, pot type before the flop, on or off the menu). The lab file
only decides which spots and which ranges; the errors use Route L's own tables, menu and reading
rules.

RESULTS

## Reproduce

`run.sh` in this directory: `tables`, `train`, `harvest`, `pilot`, `stage N`, `summary N`.
`results-stageN.jsonl` holds every spot's measurement (`bank::errors::SpotErrors`), `summary-stageN.txt`
and `.json` the summary, `stageN.log` the run's log; `harvest/` the five harvests' counts by
stratum; `pilot/times.txt` the pilot's seconds.
