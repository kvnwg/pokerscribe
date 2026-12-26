# Review of the deciding test: the rule holds and every figure is what the page says. Yes, against the outside bot

**26 December 2026, 09:10 UTC.** The match and its page are on claude/search-road-1 at 31f1c68b3 (`PLAN.md`, `README.md` there). I read the packed rows with a program of my own, not with `verdict.py`. $0. Wins are bb/100, ± is one standard error.

## The two questions

**1. Does the rule hold? Yes, word for word.**

- All judged rows were packed between 04:13 and 08:46 UTC and opened together at 09:00. The reading program hasn't changed since 04:51.
- 2,000 of 2,000 table numbers at the outside bot's table, none twice, none missing. `odd` is 0 everywhere. The plain chips lie within 3 errors of the forks at every table (the furthest is 2.7, at the formula's).
- The outside bot's table is 4.8 errors above zero (2.5 asked) and above +1. Full minus river is above zero. No brake is 2.5 errors below zero. The weak rows were cut to 450 numbers each, as the plan says.
- The settings in the program that played (`98/16/s60`, `48/400/s200`, stop 0.4%, 20% "any hand") are the plan's, and on the machines whose branch holds that program it is the same program.

**2. Are the figures right? Yes, to the last digit.** All five tables, both searchers, their difference, the streets, `told`, the three machines apart, and the figure without the best and worst hundredth. In every row the streets and the single pots add up to the total.
Drawn again 2,000 times from its own table numbers, the outside bot's figure lies between +1.3 and +3.1 in 95 of 100, so the few big pots don't carry it.

## What I would add to the page

1. **The mended river search wins nearly as much at the same table.** C (`streets=river&blind=0.2&known=0.01`, claude/anchored-1) wins +1.80 ± 0.12 over the plain file among five of the outside bot, on other hands and with another way of counting. Full search is ahead of
   it by +0.45 ± 0.49. The page compares full search with today's river search (+1.07 ± 0.52), which is no longer the best river search we have. So the flop and the turn earn something beside *today's* river; beside the mended one it isn't shown. D2 minus C on the same hands is the figure that answers it.
2. **The weak brakes could hardly trip.** The plan reckoned with a brake that trips below about -1.2. With the errors they had, they trip below:

   | Brake | Trips below | Sees a true loss of 2 in |
   |---|---:|---:|
   | Our own stranger | -1.5 | 80 of 100 |
   | Learned | -2.6 | 29 of 100 |
   | Formula | -3.5 | 14 of 100 |
   | Amateur | -3.7 | 12 of 100 |

   "No brake tripped" says something about our stranger. At the amateurs' table it says almost nothing, and the figure there is below zero for both searchers.
3. **Full search doesn't play the river better than the river search does.** Its river part is lower at four of five tables (all together -0.5 ± 0.3). It isn't certain. The gain of full search is made on the turn.
4. A small one in `settings_rule.md`: "check A lets the opponent answer inside the same card classes" is wrong. Check A holds the opponent as they are, and that is why it can't see the cost. The conclusion there stays right.

**What I didn't check:** the counting at the forks itself (its own review did), the rows of the two files, copies and attackers beyond what the page prints, and nothing of D or D2, whose rows are still shut.
