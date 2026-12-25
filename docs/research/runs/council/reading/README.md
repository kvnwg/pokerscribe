# Reading weak players better

**Not final. Only the bits of the known ones are there, 25 December 2026, 02:55 UTC.** `PLAN.md` has what was fixed beforehand. $0.

## Bits of the known ones

How many bits a decision each loses against the truth, the player's own strategy. The three weak kinds together, 40 sessions a kind, the notes after 30, 100 and 300 hands taken together. Fewer is better. `known.txt` has every measure, kind and number of hands.

| Bits lost | Chips (`../room`) | A: the move | B: with the cards known | C: both | D: B against a bet | E: B after the flop | F: B by the pot |
| --- | --- | --- | --- | --- | --- | --- | --- |
| The truth | +259 | 0 | 0 | 0 | 0 | 0 | 0 |
| The right maker, other people | +207 | 0.028 | 0.126 | 0.263 | 0.146 | 0.087 | 0.117 |
| Our four kinds, their average | +102 | 0.068 | 0.316 | 0.594 | 0.365 | 0.295 | 0.349 |
| The pot, weighed by fit | +71 | 0.060 | 0.290 | 0.547 | 0.332 | 0.315 | 0.367 |
| **The pot less the average** | -30 | -0.008 ± 0.002 | -0.026 ± 0.003 | -0.047 ± 0.006 | -0.033 ± 0.004 | +0.020 ± 0.005 | +0.019 ± 0.007 |

**Over all decisions the pot foretells better than the average, and still wins less.** Only after the flop, or weighed by the size of the pot, does it foretell worse. Most decisions are before the flop and small. The chips are won on the flop and later.

**By the rule written beforehand the measure is F**, the bits with the cards known, each decision counted by the size of the pot. E, only after the flop, just misses: at the learned kind it puts the pot before the average by 0.013 ± 0.006, and more than two errors aren't allowed.

**One thing can still change that.** The pot also plays in another way than the average, not only with other beliefs. A control at the table tells the two apart (`PLAN.md`). It is being played.
