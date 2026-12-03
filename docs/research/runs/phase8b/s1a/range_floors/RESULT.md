# Range floors: built, and the lab count (2 Dec 2026)

ROADMAP 4.1 item 3 (`docs/research/IDEAS.md` B1), Manager Fred's #29. $0, this container (4
cores). The floor is built off by default, and nothing was played with it on: Kevin's rule of 2
Dec 2026 is that strategy-changing settings wait for gate approval. This run measures ranges and
times solves. It plays no strategy with a floor.

## What was built

A floor `f` mixes `f` of an opponent's range at the start of the street just played back in, by
mass, over the combos the board doesn't block: `w <- (1 - f) w + f (|w| / |w0|) w0`. Before the
flop, `w0` is every combo at weight 1. After it, `w0` is the floored range at the last street's
start. No real hand reaches weight 0, and the total mass is unchanged. Only opponents are
floored. After the flop the opponent's range is pruned first, by the solve's own rule. Then it is
floored, and the solve takes it whole (Manager Fred, 2 Dec 2026). The code is in
`engine/crates/search/src/floor.rs`, with the search README's "Range floors" paragraph.

1. The heads-up agent: `Settings::range_floor`, `--range-floor F|off`. It floors at the
   flop, the turn and the river, and at the preflop search's root.
2. The table preflop search: `TablePreflopSettings::range_floor`, at its root.
3. Six-max: `table::RangeFloor` with `replay_with` and `ranges_at_with`. This is the primitive
   for S4, which stays paused.

Off, every range and solve is what it was, bit for bit.

## The lab count

`search table-ranges` (`engine/crates/search/src/range_check.rs`) ran on the free check's index
file I (k10 `six-lean`, 100 big blinds, 64M iterations; `../free_check`).
- 2,000 hands per bot, on the same deals for each bot (seed 1).
- One seat is an arena bot and the other five are the blueprint. The bot's seat and the button
  go round the table.
- Every seat's range is replayed from the betting, with the blueprint as the model for everyone,
  as a search reads its opponents.
- A look is each seat still in at the start of a street someone acts on.

Files: `run.sh`, `lab.json`, `summarize.py`.

**The bot's real hand, no floor** (looks, then the share at weight 0, then the share out of the
solve, which means under 0.1% of the range's largest weight, or at 0):

| Bot | Flop | Turn | River |
| --- | --- | --- | --- |
| random | 871: 34.0%, 62.7% | 574: 36.9%, 69.0% | 378: 40.2%, 76.7% |
| minraise | 897: 43.7%, 70.2% | 624: 46.5%, 75.0% | 423: 47.0%, 79.9% |
| raise | 793: 39.2%, 70.1% | 366: 42.1%, 73.5% | 128: 45.3%, 67.2% |
| call | 1,901: 31.6%, 60.5% | 1,893: 40.2%, 69.6% | 1,872: 44.7%, 77.6% |
| tag | 147: 1.4%, 4.1% | 91: 0.0%, 3.3% | 47: 0.0%, 6.4% |
| mixed | 651: 26.4%, 51.5% | 437: 33.2%, 58.1% | 281: 40.2%, 69.0% |
| blueprint (control) | 302: 0.0%, 0.3% | 204: 0.0%, 0.5% | 130: 0.0%, 0.8% |

**The blueprint's seats** (the same hands): the real hand was never at weight 0, and it was out
of the solve in 0.0% to 0.3% of looks.

**With a floor** (0.005, 0.02 or 0.05), no real hand was ever at weight 0 or out of the solve.
This holds by construction, and the tests check it.

The floor lifts the real hand only a little. The share of the range's weight on combos lighter
than the real hand goes from 0.103 to 0.107 (random, the flop, 0.02). The hand is in the solve
at a small weight, which is what the floor is for: the search answers a range that holds the
hand, without believing it.

## Solve time (safeguard 1)

The timing spots are pots of two at the turn and the river of these hands: up to 4 per bot and
street, which gives 18 distinct turns and 22 distinct rivers.
- Each spot was solved from the street's start with the search's defaults (the turn on 4
  threads). The turn and the river need no leaf tables.
- Each spot was solved with no floor and with each floor. With a floor, the opponent's range is
  floored and taken whole, and the searcher's is pruned as before.

| | No floor | Floor 0.005 | 0.02 | 0.05 |
| --- | --- | --- | --- | --- |
| Turn: opponent combos, median | 277 | 1,128 | 1,128 | 1,128 |
| Turn: ms, median and max | 1,079; 6,422 | 3,101; 8,471 | 3,103; 8,122 | 3,190; 8,403 |
| Turn: time over no floor, median spot (range); all spots | | 2.70 (1.16 to 3.78); 1.75 | 2.69 (1.02 to 4.03); 1.74 | 2.64 (1.18 to 4.25); 1.78 |
| River: opponent combos, median | 274.5 | 1,081 | 1,081 | 1,081 |
| River: ms, median and max | 28; 85 | 81; 196 | 79; 145 | 77; 156 |
| River: time over no floor, median spot (range); all spots | | 2.59 (1.66 to 4.31); 2.37 | 2.43 (1.54 to 4.20); 2.29 | 2.57 (1.60 to 3.85); 2.28 |

The flop was not timed. Its solve needs a table file's leaf tables, and there are none in this
container.

**Trade-offs** (ROADMAP section 7, safeguard 1):

| Trade-off | Cost | Evidence | For |
| --- | --- | --- | --- |
| The prune exemption: a floored opponent's range is solved whole | The turn takes 1.75 times as long over all spots and 2.7 times at the median spot (a small pruned range). The river takes 2.3 times as long. The longest floored turn was 8.5 s against 6.4 s without, on 4 threads. Strength is unchanged; the cost is time | This lab count | Manager Fred chose it (2 Dec); listed for Kevin |
| The floor against opponents on the model | Unknown. A floor gives the opponent hands the blueprint never plays that way, so against the blueprint itself it can only cost | None yet. The floor stays off until judged at the gate Kevin approves | Kevin |

## The Slumbot count, for later

This needs three things:
- **The file.** Phase 6's 512M heads-up file (`it512M`, 0.50 GB) and its 200-bucket tables. The
  leaf tables are not needed. The file is not in this container. It is on Kevin's Mac if the
  Phase 6 disk clean-up spared it, or in the project bucket the Slumbot run read it from (not
  checked from here).
- **The hands.** `docs/research/runs/phase7_slumbot/results/slumbot/hands.tar.xz` has 42,000
  hands with Slumbot's cards on every hand (`bot_hole_cards`), folds included.
- **A replay command**, about half a day of work and $0. It rebuilds each hand from the log and
  replays Slumbot's range at each street's start with the blueprint's probabilities, with no
  floor and with each floor, then counts as above. It should replay only Slumbot's side: the
  agent's own range follows its solves and would need the leaf tables. It takes minutes of CPU
  on the Mac.
