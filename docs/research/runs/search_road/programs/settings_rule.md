# Which leaf setting plays the lab test

Written on 25 December 2026, 23:52 UTC, and changed on 26 December, 00:08 UTC, when word came that `big-tree` itself can be used here. Both times before any flop of these seeds was solved. Practice only: no hand is counted here.

- **The judge:** `leaf_ways compare`. What a perfect opponent wins from the flop's play, in % of the pot, with all pairs of hands on 490 drawn turn and river cards.
- **The file:** `big-tree` in its small form, if it has arrived by 00:45 UTC, else the lab file `base.bps`. The other one explains.
- **The flops:** pots of two from play among copies, 6 for each seed. `big-tree`: 1,318,922 to 1,318,925. `base`: 1,318,921.
- **The settings:** cards 98 or 490, partners 2, 8 or 16, classes: the file's own, 60 or 120 or 200 by spread (`s`) or by cards (`c`).
- **The rule:** among the settings with the lowest mean and all those within one error of it (the error of the difference on the same flops), the one that takes the least time. If its time is over 1.5 s a flop on 4 cores, the best one under that.
- **The turn's setting** (`live-turn=`) takes the same classes and partners, with all 48 river cards. It is kept if it gives up no more than the full solve by over 0.5% of the pot on 20 turns (`search quality --checks a --kinds turn2`). Otherwise the turn is solved to the end.

## The turn's rule, changed at 01:24 and settled at 01:40 UTC, before the first counted hand

**The last rule above is dropped.** The independent reviewer showed that its judge can't see what the shortcut costs: check A lets the opponent answer inside the same card classes. A strict judge on 6 turns of another file (`REVIEW_1.md` on `claude/weak-seats-1`) gives, in % of the pot: the full solve 0.6, `48/400/s200` 1.1 ± 0.2, `48/16/s60` 1.4 ± 0.2, the file 8.9 ± 1.5.

- **01:24, the manager's new rule:** the turn is solved to its end (stop 2%) if a hand then takes at most 2.5 core seconds on average in the practice just run. Otherwise it takes `48/400/s200` with the stop at 0.4%, the finest shortcut. No further turns are judged for it.
- **What the practice said:** 2.49 core seconds a hand for the turn to its end (140 hands of `big-tree` among copies, seed 1,318,951, a machine busy with other work), 1.22 for `48/16/s60` on the same hands. By the letter that is a pass by a hair. My machine was busy, so the figure is a rough one, and the hands are few.
- **01:40, the manager's word after timing it again:** `48/400/s200` takes 1.76 core seconds a hand, `48/16/s60` 1.52 (38 hands of the same seed, a free machine). **`48/400/s200` plays.** It isn't what the letter of the 01:24 rule gives; it is the cheaper of the two, so that 40,000 hands fit into the night. The row `slow-turn` plays both on the same hands and says what was given up.

No counted hand had been played, and no win or loss was looked at for this choice. The flop's setting followed the rule as written: `98/16/s60`, stop 0.4%.
