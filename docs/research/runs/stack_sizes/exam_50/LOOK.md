# The free look at 50 blinds: no

31 December 2026, read once at 07:45 UTC, written 07:46 UTC. Commit `8ceb28037f760e069d645474b102bcdea7a69a92`, five free machines, about an hour each, $0. The plan and the line it was held against stood before the first hand ([`PLAN.md`](PLAN.md), "Before 16 machines").

**Like you're five.** We gave our robot a second book, for tables where everybody has 50 chips. Before a big test we let it play a small one against one kind of weak player. It won less with the new book than with the old one. So the big test isn't played, and the robot keeps its one book.

| Five `formula`, everybody has 50 blinds, 60,000 practice hands | bb/100 |
| --- | ---: |
| **The bot with two books wins this much more than the same bot with one** | **-3.12 ± 1.26** |
| The same in plain chips | -2.13 ± 3.06 |
| The first and the second half of the sessions | -3.59 ± 1.83 and -2.65 ± 1.73 |

**The line was: two errors or more behind, and the exam isn't played. It is 2.5 errors behind.** In both chairs sat the best bot of 30 December, council and thinking on. The file under a second name read exactly 0 and no bot said something else than it played, so nothing speaks against the count itself.

<<<<<<< HEAD
**Added at 20:21 UTC on 31 December: the first suspect below, the thinking on the flop, was wrong.** It was looked for on fresh cards and the answer stands in [`WHY.md`](WHY.md): the bot bets less on the flop with the new book.

=======
>>>>>>> origin/main
**It is the second time.** The free check saw the same table a day earlier with the thinking alone, other cards and other people: -1.36 ± 1.10 ([`../training/free_check/README.md`](../training/free_check/README.md)). My guess for the plan was that the council would make up for that. It doesn't.

## Where it is lost

Afterwards I split the figure by the street on which the two bots first did something else. **Nobody asked this beforehand, so it is a hint and no proof:**

| Street | bb/100 |
| --- | ---: |
| before the flop | -1.00 ± 0.60 |
| **flop** | **-2.54 ± 0.68** |
| turn | +1.11 ± 0.78 |
| river | -0.69 ± 0.51 |

**The flop is where most of it goes.** The new book by itself isn't bad at this table: with the plain file, without thinking, it won there, +2.28 ± 0.36 in the free check. So something goes wrong when the bot thinks with it against players of this kind. On the flop the thinking doesn't reach the end of the hand: it stops early and lets the book play on to say what the rest is worth. That is my first suspect, and it isn't checked. The figure for the flop also holds pots of three or more players, where the bot doesn't think at all and the book or the council moves; how much of it sits there isn't known.

## What follows

- **The exam at 50 blinds isn't played,** and `free50` doesn't go on the shelf. No other limit, gate or bot changes.
- **What stays true:** the book was ahead of our real file among strangers (+1.53 ± 0.56 with the thinking) and at the weak tables taken together (+1.79 ± 0.68). It is one weak kind that refuses it, and the rule has a limit for each kind for just that case.
- **What the look doesn't say:** nothing about `next`, about the other weak kinds, or about another book for 50 blinds. A paid book would meet the same thinking on the flop, so I wouldn't ask for one before the flop is understood.
- **The next step, if the manager wants it,** costs nothing: find out on practice cards where it goes. First pots of two against bigger pots. Then, if it is the thinking, the bot with the new book gets the old book's play for the end of its thinking on the flop, and the other way round. If the engine has no word for that, it needs one first.

The rows are in `look-B-rows/`, one archive a share. `look.py collect` and `look.py read` of the commit above give the same figures again.
