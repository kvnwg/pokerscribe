# Which leaf setting plays the lab test

Written on 25 December 2026, 23:55 UTC, before any flop of these seeds was solved. Practice only: no hand is counted here.

- **The judge:** `leaf_ways compare` on the lab file `base.bps` (60 card groups). What a perfect opponent wins from the flop's play, in % of the pot, with all pairs of hands on 490 drawn turn and river cards.
- **The flops:** 24 pots of two from play among copies, 6 for each of the seeds 1,318,921 to 1,318,924.
- **The settings:** cards 98 or 490, partners 2, 8 or 16, classes: the file's own, 60 or 120 or 200 by spread (`s`) or by cards (`c`).
- **The rule:** among the settings with the lowest mean and all those within one error of it (the error of the difference on the same flops), the one that takes the least time. If its time is over 1.5 s a flop on 4 cores, the best one under that.
- **The turn's setting** (`live-turn=`) takes the same classes and partners, with all 48 river cards. It is kept if it gives up no more than the full solve by over 0.5% of the pot on 20 turns (`search quality --checks a --kinds turn2`). Otherwise the turn is solved to the end.
