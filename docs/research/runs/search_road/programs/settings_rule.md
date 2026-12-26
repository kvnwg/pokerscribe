# Which leaf setting plays the lab test

Written on 25 December 2026, 23:52 UTC, and changed on 26 December, 00:08 UTC, when word came that `big-tree` itself can be used here. Both times before any flop of these seeds was solved. Practice only: no hand is counted here.

- **The judge:** `leaf_ways compare`. What a perfect opponent wins from the flop's play, in % of the pot, with all pairs of hands on 490 drawn turn and river cards.
- **The file:** `big-tree` in its small form, if it has arrived by 00:45 UTC, else the lab file `base.bps`. The other one explains.
- **The flops:** pots of two from play among copies, 6 for each seed. `big-tree`: 1,318,922 to 1,318,925. `base`: 1,318,921.
- **The settings:** cards 98 or 490, partners 2, 8 or 16, classes: the file's own, 60 or 120 or 200 by spread (`s`) or by cards (`c`).
- **The rule:** among the settings with the lowest mean and all those within one error of it (the error of the difference on the same flops), the one that takes the least time. If its time is over 1.5 s a flop on 4 cores, the best one under that.
- **The turn's setting** (`live-turn=`) takes the same classes and partners, with all 48 river cards. It is kept if it gives up no more than the full solve by over 0.5% of the pot on 20 turns (`search quality --checks a --kinds turn2`). Otherwise the turn is solved to the end.
