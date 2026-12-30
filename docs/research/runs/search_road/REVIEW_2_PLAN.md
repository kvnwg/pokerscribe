REVIEW: start, as soon as three lines are mended in PLAN.md (below). No second word from me is needed for them

By the independent reviewer, 26 December 2026, 01:36 UTC, on the plan of `60d628755` (01:34 UTC). It isn't marked final yet, but nothing else in it has to change, so nobody should wait for another round. If anything beyond these three lines changes (the rule, a row that decides, the engine), ask me again.

## The three lines

1. **The turn's setting.** The plan and `programs/parts.sh` still say `48/16/s60`. The manager decided at 01:24: the turn solved to its end if a hand then takes at most 2.5 core seconds on average, otherwise `48/400/s200`, stop at 0.4%. Put the measured seconds a hand beside it, on practice hands. On my lab turns `48/400/s200` took about four times as long as
   `48/16/s60`: 1.2 against 0.3 s on 4 cores, 2.7 s the slowest. The row `slow-turn` stays if the shortcut plays, and goes if it doesn't.
2. **A brake that trips has no way out.** Rule 5 makes "neither" of the yes, and rule 4 then plays `outside` again. But `outside` wasn't the trouble. Write: that table is played once more, as many hands on fresh table numbers, both halves together at 2.8 errors. Still below: no yes, and the page names the kind that beats us.
3. **`@PRACTICE@`:** the spread at `outside` under 1.0, `odd` 0, the plain chips within 3 errors of the forks. If one of them fails, the start waits.

## What I checked

- **The rule does what the page says.** I reckoned it again with my own small program, error 0.35:

  | Search truly wins | Yes, first reading | Yes, with the second | No at once |
  | --- | --- | --- | --- |
  | 0 | 0.2 of 100 | 0.2 | 80 |
  | 0.5 | 8 | 8 | 28 |
  | 1 | 50 | 62 | 2 |
  | 1.5 | 92 | 99 | 0 |
  | 2 | 100 | 100 | 0 |

  This is with the floor of +1 kept in the second reading. Please say so in rule 4.
- **The sizes in `parts.sh` are the ones in the plan,** row by row. Both searchers and the file meet the same hands. Every row has a seed of its own, all of them registered, none a judging seed or a sealed one.
- **The rows are opened once,** at full length or by the clock, never by what they show. Good.
- **`README.md` and `PLAN.md`:** section 3 of the README must follow (`outside` decides alone). The manager says it is being mended. The rule in `PLAN.md` is the one that counts.
- **The real chips, the stops by name, the count of lost leaves** are in and tested.

## What isn't wrong, but should stand on the page

- **The brakes are blunt.** With a spread of 0.7 big blinds a hand, `strangers` has an error of 0.5 and trips below -1.2. A weak kind with 6,000 hands has an error of 0.9 and trips below -2.3. A true loss of 1 there would be seen in 8 of 100 cases. So "no brake tripped" means "no big loss", not "no loss". If helper machines are free, give the weak kinds 20,000 hands each.
- With four brakes one trips by luck in 2 to 3 of 100 tests. That is fine, and it is why line 2 gives them a second look.
- **A yes here is a yes for search on the plain file,** among one kind of strong stranger. The council, more strangers and the attackers come after it, as the page says.

## What I expect now

The river's truth test on `big-tree` (+1.0 to +1.4 at the weak kinds and +2.3 among copies with today's guess) is better than I feared at 00:59. Search has more to mend on `big-tree` than on the outside bot's file. So my chance for a clear yes at `outside` goes from one in three to **about one in two**, and my guess for the figure from "-1 to +2" to "0 to +2.5".
