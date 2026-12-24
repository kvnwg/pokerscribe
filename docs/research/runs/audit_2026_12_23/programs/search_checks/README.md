# Two quick checks of a searcher, and a reference solver

From the search lane of the audit of 23 December 2026 (`../../specialists/search.md`, section 6). They ask whether a search
setting is any good **before** anybody pays for matches: minutes on one core, and no luck of the cards. The multiway fault of 13
December would have been seen at once.

| Program | What it answers |
| --- | --- |
| `river_spots.rs` | Real rivers with three players, from play of a lab file among chosen bots. How much does each setting's played move give up against a best reply to a converged solve, in % of the pot and big blinds a round? |
| `range_miss.rs` | How well does search guess the others' cards? The weight it gives the real hand, against a blind guess, in bits (below 0 is worse than blind), for the flop, turn and river, with shares of a blind guess mixed in. Also how often the real hand is left out of the solve |
| `vec_river.rs` | The solver the first one uses as its reference, on made-up spots |

They were written for the audit, so they aren't tested code: they call the engine's own search, menus and range code directly.

## How to run them

Copy the three files into `engine/crates/search/examples/` and build:

```
cargo build --release -p search --example river_spots --example range_miss --example vec_river
```

`BP` is a strategy file, `CARDS` the folder of its card tables. The commands of the audit:

```
range_miss --bp BP --tables CARDS --secs 9 --seed 2 --seats "bp,bp,bp,bp,bp;station,station,station,station,station;station,nit,tag,lag,maniac"
river_spots --bp BP --tables CARDS --iters 128 --cap 320 --per 6 --budgets 4096,32768 --seats station,station,station,station,station --secs 270 --seed 3
```

Seats: `bp` (the file itself), `station`, `nit`, `tag`, `lag`, `maniac`, `fish247`. Never the held-out bots.

## What they printed

`outputs/`: `range_miss.txt` (the table "How it reads opponents' cards" in `../../APPENDIX.md`, section 6), `river_among_stations.txt` (the
table "What the played move gives up", 15 spots) and `river_among_stations_first.txt` (an earlier run of 18 spots, which played rows the
solve never met at random). The file was a weak lab file: 10 card groups, 2 million iterations of today's trainer.

On 24 December both were built again on that day's `main` and run for a minute each on the same file. They show the same
picture: 48 ± 12% of the pot given up by the judged setting, 7.8 ± 2.8% with the fix, 2.0 ± 0.6% with 32,768 iterations.

## What is missing

- The flop and the turn with three or more players have no check: there is no cheap converged reference.
- 15 spots rank settings. They don't size a gain.
