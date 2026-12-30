# Two ways to play a hand out of one account: what is safe? ($0, on paper)

**Written on 25 December 2026, 18:19 UTC, for "two files" (`../two_files/`), from the same payers' sessions as V2's price. Nothing here was played live, and nothing is adopted.**

**The question.** A second, practised file may play a hand alone, at a small price `c`. The council may open as before, at `P`. Both prices come out of one account. Which pairs keep somebody who knows everything under our bar: at most 5 bb/100 more over 300 hands, upper 95% bound?

**The answer: `c` = 0.035 beside V2's `P` = 0.19, and 0.04 if the second file may be two errors worse than measured.** Prices are blinds a hand for each of five councils, as always. The account is V2's: a credit of 5, never below 0.

| P | Lowest `c` as measured | An open hand is worth two errors more | The second file is worth two errors more | Both are |
| --- | --- | --- | --- | --- |
| 0.17, 0.18 | none | none | none | none |
| **0.19** | **0.035** | none | 0.04 | none |
| 0.20 to 0.22 | 0.035 | none | 0.04 | none |
| 0.23 | 0.035 | 0.04 | 0.04 | 0.045 |
| 0.24 and more | 0.035 | 0.035 | 0.04 | 0.04 |

Strikes put in, a hand more than from five plain files: `trap6` +0.623 ± 0.077 at open councils (V1b's), `off6` +0.137 ± 0.014 at the practised file a10.

**How far the bound moves** (bb/100; in the middle, and the upper bound):

| Pair | In the middle | Upper bound | Open hand two errors more | Second file two errors more | Both |
| --- | --- | --- | --- | --- | --- |
| P 0.19, c 0.035 | +3.6 | **+4.8** | +7.4 | +5.1 | +7.5 |
| P 0.19, c 0.04 | +3.6 | **+4.7** | +7.3 | +4.8 | +7.4 |
| P 0.20, c 0.04 | +3.5 | +4.2 | +6.6 | +4.7 | +6.7 |
| P 0.24, c 0.04 | +3.4 | +4.0 | +4.4 | +4.7 | +4.7 |

## What it says

1. **The two dangers don't add up.** A blind spent on one kind of hand is gone for the other. So the second file takes nothing from the council's price, as long as `c` is right: P stays at 0.19.
2. **`c` has a floor of its own, about a quarter of what the second file gives away a hand.** Below it the attacker leaves the council alone and strikes the second file in more than a quarter of all hands. Other files, at P 0.19: 0.05 a hand needs 0.02, 0.10 needs 0.03, 0.15 needs 0.035, 0.20 needs 0.05, 0.30 needs 0.075.
3. **V2's own price holds with full freedom too:** +3.4 in the middle and +4.2 at the upper bound without a second file, below the +4.6 of the worst fixed plan.
4. **The weak spot is the council's strike, not the file's.** If the +0.623 is two errors too low, the bound goes above +7 at P 0.19, with or without a second file. That was so before: the two-errors-more case is a harder test than our bar, which holds one 95% bound.

## Three things that "two files" has to get right

1. **`c` counts for a hand that is charged, and so must the strike.** The +0.137 is an average over all hands dealt. If the second file only starts, and is only charged, in one hand of three (when everybody still in is unlike us), the attacker chooses those hands, and the same gain falls on a third of them: about +0.41 a charged hand, so `c` would be about 0.10. **Either charge every hand that starts with the gate open, as the council does now, or measure the strike a charged hand.**
2. **The council's strike has to be measured on top of the second file.** If the council opens in a hand that the second file plays, +0.623 is not the right figure, because it was measured over the plain file. If the two add up (+0.76), P has to be 0.22 or 0.23, with `c` 0.055 or 0.035.
3. **One bookkeeping.** Gifts are booked against the plain file. A second file that plays more hands makes other players show other cards, so what gets booked may change. The payers' sessions here sat with councils that never opened.

## How it was worked out

- The attacker pays like one of three payers (`trap6`, and the bookkeeper with M = 0.5 and 1; 600 sessions each), and uses the account in one of four ways: open hands first, only those, only the second file, or the second file in the last 30 hands.
- Beside that, **full freedom**: at every hand the best way of paying and the best way of striking, or none, given the account and the hands left. In a small case it equals an exact sum to the last digit (`tools/council/tests/test_planner.py`). The bound is the highest of all of these, with the errors of both strikes and of what paying costs pushed the attacker's way.
- `c` in steps of 0.005, P in steps of 0.01. Program: `read.py modes`; output: `reading-modes.txt`.
