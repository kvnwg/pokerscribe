# More deals where they are cheap ($0, the lab file; the rule stands here before the first counted hand)

**Status, 1 January 2027, 03:25 UTC: the plan.** No hand of it has been played, and nobody has seen a figure of the evenings that it joins ([EACH.md](EACH.md)). It comes out of [LUCK.md](LUCK.md); the manager said yes at 03:14 UTC. Since 12:46 UTC on 1 January two evenings play at a time and not four, because the cheats against `each=0` ([CHEATS.md](CHEATS.md)) have the other two cores. During the first eight evenings builds and practice ran beside them, so their times a decision are a little too long, for every form alike.

**Like you're five:** our robot tries its moves out in its head on a pile of made-up deals. Before the flop a pile takes long, because the whole hand is still to come. On the river it takes no time at all. But it has always made all piles the same size. Now it makes them bigger, the later it is in the hand. And when everybody has pushed all their chips in, it looks at forty boards instead of one, for nearly nothing.

## What changes

Two words, both off unless named and in no exam (`NOT_IN_AN_EXAM`):

- **`streets=2:4:10`:** two, four and ten times the deals on the flop, the turn and the river, on top of `deals=`. With `deals=2` that is 384, 768 and 1,920 deals a kind in place of 192. Before the flop nothing changes. The plan for later moves is asked with as many deals as ever, and as careful in blinds as the move itself.
- **`boards=40`:** where everybody is all in before the river, a play-out counts the mean of forty boards (with one card to come, of every card) in place of the one that was dealt. That holds for the moves that are tried, and for what they bring against copies of our file, not for the moves asked about on the way.

Reckoned from 645 saved spots: about 26% less error of a move's gain, for about 21% more time. Whether that wins anything is the question here.

## Who sits

The council of our best bot, word for word, on the lab file, all forms behind one chair with the same notes, on the ruler of [EACH.md](EACH.md): every form goes its own way through each hand, the folk in the mood of their evening.

| Form | |
| --- | --- |
| **both** (`deals=2&margin=0.7`) | The next exam's, moves at the table, everything is counted against it |
| **`streets=2:4:10&boards=40` on top** | The question |
| The council without its plan | Plays on after each priced move. No bar |

**The same 192 evenings as EACH.md,** the same cards, players and tables (1,323,086 to 089, tables 310 to 357), 48 of each kind, in a run of its own: the move at the table is the same form's, so the evenings are the same hands. [day.sh](streets/day.sh).

## The rule, read once

1. **Yes** if it wins at least **1.5 bb/100** more than both together in the mean of the three weak kinds, with **2.5 errors**.
2. **No** if that lead and two errors on top are under **0.5**.
3. **In between** it isn't decided, and the manager gets the figures.
4. **The folk in their moods stand beside it,** a look and no part of the rule.
5. **If this and EACH.md both get a yes,** the two together play one more set, on fresh evenings with a rule written before.
6. **A yes changes no bot.** Less error also lets bolder moves through, so the cheats come next: the disguised one, the one who comes back under a new name ([latecomers](../latecomers/README.md)), and fcpa6 as always. The owner decides with all of it.
7. Beside it, no bar: each kind, by street, how often it moves otherwise, and **the time a decision: the middle one, 95 of 100 and the slowest.** Nothing is dropped for time, but the owner is told.

Reading: `python3 -I streets/read.py FOLDER` ([read.py](streets/read.py)). It shows no figure before all 192 evenings are there.

## Trade-offs

- **The numbers 2, 4 and 10 are reckoned from time alone,** not tried against others. Nobody knows whether 4 on the flop, where most of the luck costs something, would be better: about +90 ms more a flop decision for each 96 deals.
- One word less would say less: if the form wins, nobody knows which of the two did it. By the reckoning the boards do all of it before the flop and the deals nearly all of it after.

**What it can't say:** nothing about cheats. Lab file, five weak ones of one kind at a table. The one-bet game behind it says about +2 at the three kinds and little at real people: a guess.
