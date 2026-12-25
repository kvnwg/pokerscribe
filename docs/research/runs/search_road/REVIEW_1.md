SEARCH REVIEW 1: FIRST WARNING (23:41 UTC): don't start the lab match with `live=98/2/c200`. It is far too few draws for 200 classes. Take `98/8/s60` or `490/8/s200` until the full review is here

Interim, by the independent reviewer. The values themselves are right and nothing peeks. The full page follows by 01:15 UTC. ± is one standard error.

**The fault:** `programs/match.sh`, the crate's page and the tests use `98/2/c200` as the setting. With 98 cards and 2 partners a hand, each of the 200 x 200 cells gets about 4 draws, and 3 made-up ones are added to
them. So nearly half of a cell is made up and the rest is luck. The solver then plays against that luck.

What a perfect opponent wins, in % of the pot, judged with **every** turn and river card (2,352) and every pair of hands. Another lab file than the helper's (20 card groups), so far only two flops of reraised pots, both the same way round:

| Leaf values | A perfect opponent wins | Seconds, 4 cores |
| --- | --- | --- |
| The best there is with such leaves | 0.3 | |
| `98/8/s60` | 1.9 ± 0.3 | 0.19 |
| `490/8/s200` | 1.6 ± 0.0 | 0.77 |
| `98/8` with the file's own groups | 3.1 ± 0.2 | 0.17 |
| `98/8/c200` | 4.5 ± 0.2 | 0.35 |
| **`98/2/c200`, the match's setting** | **6.7 ± 0.3** | 0.34 |
| The file, no search | 10.3 ± 4.9 | |

The setting in the match throws away about half of what search can win there, and it isn't even faster than `98/8/s60`. More flops and more settings are running.
