# Should the judge throw its own dice twice as often? ($0, the lab file; the rule stands here before the first counted hand)

**Answer, 31 December 2026, 16:10 UTC, read once: no, the dice aren't worth their time. Being a little less careful is.** `margin=0.7` goes on, for no time at all.

**Like you're five:** before our robot dares a move of its own, it tries the move out in its head on a pile of made-up deals. If the pile is small, luck decides too much, so it is careful and often stays with the book. What if the pile is twice as big? And would it win the same by just being a little less careful, which costs no time?

## The answer

bb/100 more than today's plan `12:2`, 152 evenings of 300 hands on the lab file, 38 of each kind:

| | Three weak kinds | `formula` | `amateur` | `learned` | The folk | ms a move |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `deals=2` (twice the dice) | **+5.6 ± 1.2** | +5.4 ± 2.8 | +7.9 ± 1.5 | +3.5 ± 1.4 | +0.7 ± 1.1 | 360 |
| **`margin=0.7`** (less careful) | **+6.4 ± 0.8** | +11.5 ± 1.9 | +3.3 ± 1.1 | +4.4 ± 1.0 | +0.3 ± 0.9 | 184 |
| `deals=2` over `margin=0.7` | **-0.8 ± 1.0** | -6.1 ± 2.1 | +4.6 ± 1.6 | -0.9 ± 1.6 | +0.4 ± 1.1 | |

`12:2` itself takes 184 ms.

**The folk in the mood of their evening** (added 1 January 2027, 02:35 UTC). The ruler had asked our players made of real people as if every hand were the first of their evening ([MOODS.md](more_planning/MOODS.md)). Their 38 evenings are priced anew from the same rows, no move changes, and the three kinds came out as before to the last digit:

| bb/100 more than `12:2` at the folk | As it stood | In their moods |
| --- | ---: | ---: |
| `deals=2` | +0.7 ± 1.1 | -0.1 ± 1.3 |
| `margin=0.7` | +0.3 ± 0.9 | +0.9 ± 0.8 |
| `deals=2` over `margin=0.7` | +0.4 ± 1.1 | -1.0 ± 1.1 |
| B, no plan | -7.8 ± 1.6 | -8.8 ± 1.4 |
| B with `deals=2` | -9.7 ± 1.6 | -10.5 ± 1.5 |

**No decision changes:** `deals=2` is still not behind at the folk by 2 errors (line 1), line 2 doesn't ask them, and `margin=0.7` stays the candidate. Rows: [folk_in_moods.tar.xz](more_dice/folk_in_moods.tar.xz).

1. **Line 1: the lead holds.** `deals=2` is over 3 bb/100 with 4.9 errors, and not behind at the folk.
2. **Line 2: the dice aren't worth their time.** They don't win more than `margin=0.7`, which passes line 1 by itself, with 8.2 errors. So as far as these evenings can tell, what won last night was the daring.
3. **So `margin=0.7` is the candidate**, and no more than that. Mixed tables, the cheats and the real file come next. The real file has its own page, [MORE_DICE_REAL.md](MORE_DICE_REAL.md).

**Beside it, no bar:**

- **Where it comes from.** `margin=0.7`: +3.9 ± 0.4 before the flop, +1.6 ± 0.3 on the flop, +0.3 ± 0.3 on the turn, +0.6 ± 0.4 on the river. It moves otherwise in 7 to 8 of 100 open decisions. Three fifths of the mean come from `formula` alone, most of that before the flop (+7.3 ± 1.0 there); at the other two kinds it is worth +3 to +4. The dice win more on the flop (+2.5 ± 0.6) and less before it (+1.6 ± 0.6).
- **Without a plan** twice the dice win too: B with `deals=2` is 3.9 ± 1.0 ahead of B, and 19.8 ± 1.7 behind `12:2`.
- **0.7 isn't tuned.** It is only what twice the dice make of one error. Whether 0.5 or 0.85 would be better, nobody has asked.

The evenings were cut off once by a restart of the container (about 15:50 UTC). The four in play were begun anew, the finished ones kept. Rows: [rows.tar.xz](more_dice/rows.tar.xz), everything that was read: [reading.txt](more_dice/reading.txt).

## Where the question comes from

In [MORE_PLANNING.md](MORE_PLANNING.md) one form sat along without a bar: `deals=2` with today's plan `12:2`. It won 5.1 ± 1.2 bb/100 more than `12:2` in the mean of the three weak kinds, 4 errors, for twice the time (335 instead of 172 ms a move). It was one of four forms looked at and had no rule, so that figure is a lead and no result.

**Twice the deals do two things at once.** The council sees more exactly which move is better. And because it takes one error off what a move seems to win, and the error becomes smaller, it also dares more moves. The second costs no time at all: `margin=0.7` takes 0.7 errors off, which is what twice the deals make of one.

## Who sits

B's council with `trust=10:0.15`, on the ruler of the last night ([more_price.rs](more_planning/more_price.rs), unchanged: all behind one chair, `12:2` moves, each different move is played out on the same 200 deals, B's council plays on).

| Form | Why |
| --- | --- |
| `12:2` | Today's plan |
| **`deals=2` with `12:2`** | The lead |
| `margin=0.7` with `12:2` | The same daring without the deals: what is left for the dice themselves |
| B, and B with `deals=2` | Does it need the plan at all? Beside it, no bar |

**How many:** 19 rounds of eight evenings of 300 hands, two each of `formula`, `amateur`, `learned` and the folk (1,317,841, 849 and 859 in turn): 38 of each. The number is fixed, the clock decides nothing. Cards 1,321,909 to 1,321,912, and tables of players that didn't sit in the last night (sessions 100 to 137). [day.sh](more_dice/day.sh).

## The rule, read once, on these evenings alone

1. **The lead holds** if `deals=2` wins at least **3 bb/100** more than `12:2` in the mean of the three weak kinds, with **2.5 errors**, and isn't behind it at the folk by 2 errors. If not, it is over, and `12:2` stays as it is.
2. **If it holds, the dice are worth their time** only if `deals=2` also wins more than `margin=0.7`, by 2 errors in the same mean. If not, what wins is the daring, and `margin=0.7` is the form to go on with, if it passes line 1 by itself.
3. **Going on means** a candidate, not a change of the bot: then come mixed tables, the cheats (daring more is what cheats live on) and the real file, each with a rule of its own.
4. **Beside it, no bar:** the folk, by street, ms a move, B with `deals=2`.

What it can't say: the same as last night's (lab file, five weak ones of one kind, right to the first order).
