# One bot with both, at the three weak tables: read once (26 December 2026, 09:00 UTC, $0)

## In plain words

Our best bot plays from its file, and a council helps it against weak players. We put full thinking under the council. Among two kinds of weak players that is as good or better. **Among the third kind, the hand-written amateurs, the thinking costs about 3.5 a hundred.** The exam allows a loss of 2 there. So as it stands, this bot would most likely fail the exam at that one table.

## The figures

`big-tree` with the council, and with the council and full search (`both`), one of it among five weak players. By the forks, bb/100. The rule was written before the first hand (`README.md`).

| Kind | Sessions of 300 hands | The council wins more than the file | `both` wins more than the file | **`both` minus the council** | x - 2.5 e | x + 2.5 e | The answer |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `formula` | 95 | +14.78 ± 0.77 | +16.00 ± 0.96 | **+1.23 ± 0.68** | -0.47 | +2.93 | **Not behind** |
| `amateur` | 82 | +13.99 ± 1.13 | +10.52 ± 0.96 | **-3.47 ± 1.03** | -6.05 | -0.89 | **It loses something** |
| `learned` | 100 | +10.88 ± 0.60 | +14.64 ± 0.80 | **+3.76 ± 0.70** | +2.01 | +5.51 | **Not behind, and ahead** |

- The checks hold at each kind: `odd` 0 in both arms, forks and chips 0.2 to 1.3 errors apart, 82 sessions or more without a gap. The 15-minute test of forks against chips passed before the rows were opened.
- The mean of the three: +0.51 ± 0.47.
- **What it means for the exam.** Its row at `amateur` (834 sessions, error about 0.32) needs a lower bound above -2. If tonight's figure is all one knows, it passes with a chance of 2 to 3%. With a good deal of doubt about tonight's figure (a truth that is usually within 2 of zero) 5 to 8%.

## Where it comes from

| `both` minus the council | `formula` | `amateur` | `learned` |
| --- | --- | --- | --- |
| Before the flop | -0.03 ± 0.09 | +0.06 ± 0.04 | -0.01 ± 0.11 |
| Flop | **+2.07 ± 0.37** | -0.21 ± 0.20 | **+2.56 ± 0.32** |
| Turn | +0.24 ± 0.36 | **-1.26 ± 0.48** | **+1.73 ± 0.34** |
| River | -1.06 ± 0.47 | **-2.06 ± 0.71** | -0.53 ± 0.47 |

**The river is negative at all three kinds.** On the flop the thinking wins at two of them.

## The noise and the cost, for the exam's size

| | `formula` | `amateur` | `learned` |
| --- | --- | --- | --- |
| Spread of a hand, `both` minus the council | 1.15 ± 0.10 bb | 1.61 ± 0.25 bb | 1.20 ± 0.12 bb |
| Core seconds a hand, everything | 2.93 | 3.20 | 2.48 |
| Looking less often at small pots, with the best chances: the same error for this share of the thinking | 44% | 79% | 55% |

## What it doesn't say

How the bot does among strangers (`../search_road/`: search alone, +2.25 ± 0.47 among the outside bot), at the exam's own players, or why the amateurs win back so much on the river. That is the next question.

Again: `python3 docs/research/runs/one_bot/read.py FILE` on the packed rows in `rows/KIND/`.
