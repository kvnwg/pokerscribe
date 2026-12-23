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

## Changes from the pre-registration

All made before any error of the sample was read (only seconds and iteration counts had been
looked at), and recorded in the pre-registration or the commits:

- **Amendment 1** (`PREREG.md`, section 13, commit 0774760): turn references stop at 2,000
  iterations (was 20,000) and three-way rivers at 32M (was 128M). Stage 1's first hour showed
  full-range turns running for hours a spot. Each spot still states its exact teacher error, so
  the caps can only leave more spots unresolved, never fake a resolution. One spot measured
  before it with a reference past the new caps was measured again under them.
- **Reading the candidates** (commit 8adb376): the first launch ran out of memory (three
  processes each holding all 1.2 GB of candidates); the reader now keeps each stratum's first
  spots in the order as it streams. Checked: the pilot's spot list came out byte for byte the
  same.
- **Shards**: the turn strata run in two shards of 2 threads, like the rivers (amendment 1); the
  merge runs fill any failed spot's place. Every solve gives the same answer on any number of
  threads, so the figures don't depend on the split.
- **Seen early, first run**: at 23:36 UTC on 18 Dec, checking the turn shards' logs (which print
  each spot's losses as it ends), I saw the lines of six turn spots before the stage ended. That
  run is set aside (amendment 2); nothing in the design was changed after it.
- **Amendment 2** (`PREREG.md`, section 14): the seed clash with S0.4; the block moved to
  1,316,401 to 1,316,440 and the training, the harvests and stage 1 ran again on it.

## Status (22 Dec 2026): rerun on the new seeds

The first run's seeds clashed with S0.4's (`PREREG.md`, section 14): everything it produced is
in `set_aside/`, never read again. The lab training, the harvests and stage 1 run again on
1,316,401 to 1,316,407, in one chain.

**A gap in stage 1**: it started on 22 Dec at 18:32 UTC, and the container was suspended about
three minutes later (last spot written 18:35:28; booted again 23 Dec, 03:12). Five of the 198
spots were done. Cause: the session waited on a scheduled message with no background task open.
The candidates, the lab file and the tables were checked (line counts, sha256s) and the five
spots kept; the missing spots were started at 03:12 with the same command and seeds (`run.sh
stage 1`, which skips the spots in its outputs). Each spot is solved on its own and none was cut
short into a result, so the gap costs time, not figures.

## Reproduce

`run.sh` in this directory: `tables`, `train`, `harvest`, `pilot`, `stage N`, `summary N`.
`results-stageN.jsonl` holds every spot's measurement (`bank::errors::SpotErrors`), `summary-stageN.txt`
and `.json` the summary, `stageN.log` the run's log; `harvest/` the five harvests' counts by
stratum; `pilot/times.txt` the pilot's seconds.
