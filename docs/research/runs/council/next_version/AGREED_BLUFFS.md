# Why does the next council give chips away to amateurs, and a cure ($0)

25 December 2026, 11:41 to 12:46 UTC. **An exploratory look: the cure was made after seeing where the chips go, so fresh cards have to decide.** The council's rented job (`council_1/`) does that on the real file. Nothing is adopted here.

## The answer

**Give the next council back the bluffs on which all four kinds of model agree.** It wins **+2.5 ± 0.8 bb/100** more with them than without, at each of the three weak kinds, and most at the amateurs, where it was weak.

bb/100, every changed move priced against the very players at the table, the same seats, players and cards for all:

| | Amateur (160 sessions) | Formula (80) | Learned (80) | The mean of the three |
| --- | --- | --- | --- | --- |
| Today's council over the plain file | +18.3 ± 1.9 | +15.2 ± 2.3 | +13.5 ± 2.1 | |
| The next one (V1: average, no extra bluffs) minus today's | +0.4 ± 2.9 | +13.6 ± 4.2 | +11.5 ± 2.6 | +8.5 ± 1.9 |
| **The new form (V1b: average, extra bluffs only if all agree) minus V1** | **+3.6 ± 1.2** | +2.5 ± 1.8 | +1.6 ± 1.0 | **+2.5 ± 0.8** |
| **V1b minus today's** | +4.0 ± 2.8 | +16.1 ± 4.1 | +13.1 ± 2.7 | **+11.0 ± 1.9** |
| Average with every extra bluff, minus today's (fails its safety test) | +4.8 ± 2.8 | +21.5 ± 4.6 | +11.6 ± 3.2 | +12.6 ± 2.1 |

In plain chips V1b minus V1 is +1.4 ± 0.9, V1b minus today's +9.4 ± 2.7.

## Where the chips go

What the changed moves are worth at the amateurs, bb/100 over the plain file (how often a session in brackets):

| Kind of changed move | Today's council | V1 |
| --- | --- | --- |
| Folds after the flop | +5.7 ± 1.0 | **+10.5 ± 1.5** |
| Bluffs after the flop, before it | **+1.1 ± 0.4, +0.5 ± 0.2** | none, by its own rule |
| Bets and raises with a good hand before the flop | **+1.4 ± 0.3** (0.6) | +0.1 ± 0.7 |
| Stays in before the flop where the file folds | about 0 | **-1.2 ± 0.3** (4.5) |

- **V1 gives up bluffs that pay.** Today's council makes an extra bluff only if all four kinds see a gain, and those bluffs win. V1 makes none at all, because the average's own extra bluffs can be milked by somebody who waits for them (`../room_safety/README.md`).
- **Before the flop the average's extra hands look bad by their own price.** So a second form was tried on the same cards.

## The second form fails, and why my guess was wrong

All kinds must agree before the flop, the average decides after it, and extra bluffs need all of them (`agree=before&bluffs=agree`, price 0.15). Read at 12:46 UTC, minus the others on the same 320 sessions:

| Priced | Amateur | Formula | Learned | The mean of the three |
| --- | --- | --- | --- | --- |
| Minus today's council | -4.1 ± 2.1 | +11.4 ± 3.3 | +5.2 ± 2.3 | +4.2 ± 1.5 |
| **Minus V1b** | **-8.1 ± 2.0** | -4.6 ± 2.7 | **-7.9 ± 1.8** | **-6.9 ± 1.3** |

**It is clearly worse, at the amateurs too.** I had read the price of a move alone. A call before the flop that loses 0.3 by itself brings the council into pots where its later moves win more than that, and the table above books those gains under the later moves. So a table of moves shows where chips are won, but not what happens if one kind of move is taken away. That has to be played.

## What it means for the fourth exam

The exam refuses a version that is behind by 2 or more at one weak kind, its error included. V1 stood at -2.1 ± 2.1 at the amateurs (`EXAM_KINDS.md`) and would pass with a chance of about one in four. With both looks together V1 is there at -1.2 ± 1.7 and **V1b at about +2.4 ± 2.1**, which the exam would pass with a chance of about 0.9 (its other lines aren't in doubt).

**What isn't known yet:** V1b's own safe price (0.15 is V1's), and whether somebody who waits for bluffs wins more from it. Both are asked in `council_1/`, on the real file.

## How it was made

`council`'s program `room`, as in `../room/README.md`, with all four kinds of model in the council, as the exam seats it: `room --file 'K-3600.bps?tables=k200&map=1' --table KIND --tables 1316681 --seed CARDS --hands 300 --price 60`, arms `salt=1&home=seat&credit=7.5` with `pays=0.06` (today's), `pays=0.15&agree=off&bluffs=off` (V1), `pays=0.15&agree=off` and `pays=0.15&agree=off&bluffs=agree` (V1b).
The file is the lab file with 200 card groups in today's tree (the audit's X25, seed 2). Cards 1,318,431 (amateur), 1,318,432 (formula) and 1,318,433 (learned), players 1,316,681 of the exam's tuning range. The word `bluffs=agree` came first in a scratch copy of the program; it is in the repository with the rented job's kit. There an agreed bluff is weighed by the kind that sees the least, as here.
