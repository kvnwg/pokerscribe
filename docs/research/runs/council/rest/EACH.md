# Four kinds must agree: must each of them be careful, too? ($0, the lab file; the rule stands here before the first counted hand)

**Status, 1 January 2027, 12:20 UTC: answered by the rule below, read once: YES, and a close one.** It wins 1.90 ± 0.51 bb/100 more than both together at the three weak kinds, and loses 1.08 ± 0.57 at the folk, 1.9 errors where 2 would have been a no. It changes no bot: next come the cheats and fcpa6 ([CHEATS.md](CHEATS.md)), and the owner decides with both figures. The idea is 9b of the [council's reader](../../review_2026_12_31/readers/council.md) in the review of 31 December.

**Like you're five:** our robot has four advisers. If it wants to bet another amount than its book says, all four have to nod. And each of them nods only if it is sure, which means: after something is taken off for bad luck with its own made-up deals. So one of four has bad luck quite often, and a good bet isn't made. What if all four still have to nod, but each just says what it thinks?

## The answer (192 evenings, read once, 12:19 UTC)

bb/100 more than both together (`deals=2&margin=0.7`), ± one standard error ([reading.txt](each/reading.txt), rows [`rows.tar.xz`](each/rows.tar.xz)):

| | Three weak kinds | `formula` | `amateur` | `learned` | The folk |
| --- | ---: | ---: | ---: | ---: | ---: |
| **`each=0` on top** | **+1.90 ± 0.51** | +3.33 ± 1.10 | +0.60 ± 0.84 | +1.78 ± 0.64 | **-1.08 ± 0.57** |
| The council without its plan | -44.10 ± 1.80 | -59.04 ± 3.37 | -47.86 ± 3.69 | -25.39 ± 2.03 | -15.06 ± 2.12 |

| `each=0`, by street | Before the flop | Flop | Turn | River |
| --- | ---: | ---: | ---: | ---: |
| Three weak kinds | +0.38 ± 0.26 | +0.75 ± 0.29 | +0.24 ± 0.27 | +0.53 ± 0.23 |

- **By the rule it is a yes:** over 1.5, 3.7 errors over nothing, and behind at the folk by less than 2 errors. **On both lines it is narrow.** The lead is over 1.5 by less than one error, so the true one may well lie under it, and at the folk a little more would have made it a no.
- **The folk are the warning.** The reader's one-bet game had promised +1.8 ± 0.5 from real people; played out they cost 1.1 ± 0.6. The folk were written blind to test the council, from other real people than the two advisers that learned from real hands (the types and the doubles). That would fit a looser agreement: four guesses that are each a bit too sure agree on a move that is wrong for somebody they don't know. This is a guess, not shown.
- It moves otherwise in about 2 of 100 decisions (2.7 at `formula`, 1.9 to 2.0 at the others) and costs no time.
- **Not shown:** that it repeats, on fresh evenings or on the real file, and what a cheat makes of it.

## What changes

One word, `each=0`: where all four kinds must see the gain (today only bets of another size than the file's, `sizes=agree`), nothing is taken off each kind's own figure. Everything else stays: the average still takes off 0.7 of its error, and after the first look a move still goes out if a kind sees it clearly behind. It costs no time. Off unless named, and in no exam (`NOT_IN_AN_EXAM`).

**Where the hope comes from:** the reader's one-bet game (after the flop, one opponent, no later bets, lab file): +2.0 ± 0.3 bb/100 on evenings that hadn't been used, real people +1.8 ± 0.5, nearly all of it at `learned`, nothing at `amateur`.

## Who sits

The council of our best bot, word for word, on the lab file, all forms behind one chair with the same notes, on the ruler of [DARING.md](DARING.md): every form goes its own way through each hand, the folk in the mood of their evening ([MOODS.md](more_planning/MOODS.md)).

| Form | |
| --- | --- |
| **both** (`deals=2&margin=0.7`) | The next exam's, moves at the table, everything is counted against it |
| **`each=0` on top** | The question |
| The council without its plan | Plays on after each priced move, as in DARING.md. No bar |

The luck in the dice got no yes ([LUCK.md](LUCK.md): in between), so no form of it sits here.

**How many:** 48 rounds of four evenings of 300 hands, one each of `formula`, `amateur`, `learned` (people of 1,316,671) and the folk's open people (1,317,841, 849 and 859 in turn), tables 310 to 357, where nobody has played. 192 in all; the number is fixed, the clock decides nothing. Cards 1,323,086 to 089. [day.sh](each/day.sh).

## The rule, read once

1. **Yes** if it wins at least **1.5 bb/100** more than both together in the mean of the three weak kinds, with **2.5 errors**, and isn't behind at the folk by 2 errors.
2. **No** if that lead is under **0.5**, or it is behind at the folk by 2 errors.
3. **In between** it isn't decided, and the manager gets the figures.
4. **A yes changes no bot.** Another size is the cheat's favourite move (7.2 ± 2.5 with the agreement of all four, 15.8 ± 3.8 without: [ALONE.md](../worth_price/ALONE.md)), and this loosens the agreement. So after a yes come the cheats and fcpa6, and the owner decides with both figures.
5. Beside it, no bar: each kind and the folk, by street, how often it moves otherwise.

Reading: `python3 -I each/read.py FOLDER` ([read.py](each/read.py)). It shows no figure before all 192 evenings are there.

**What it can't say:** nothing about cheats. Lab file, five weak ones of one kind at a table.
