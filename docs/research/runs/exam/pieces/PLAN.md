# The pieces' exam: our best bot with every piece that has passed

**Status, 31 December 2026, 07:00 UTC: being built.** No counted hand is played.

## Questions to the manager

1. **Seeds, please:** a block of 40 for the deals (30 are used, 10 held), and two seeds of weak people (one a test).
2. **A fault for the join on claude/fresh-eyes-1:** the engine refuses `adviser=` beside `gear=` ("adviser= isn't for another searcher on the same strategy"). Tried on f99ab5fcf merged with claude/mixed-pots-1 at e1ce9efb2. `Over::in_another_gear` (`engine/crates/search/src/over.rs`) hands the high gear's name with `adviser=` in it to `other()`, and that says no. In my practice engine the high gear keeps the usual one's adviser, as it keeps `crowd`, and it opens and plays. Whether the agreed move should stand on a river of `step=4` too is for claude/fresh-eyes-1 and claude/mixed-pots-1 to say (its `strong_map/README.md`, "Three things to settle", point 3). I haven't decided it.
