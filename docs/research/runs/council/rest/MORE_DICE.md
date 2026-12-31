# Should the judge throw its own dice twice as often? ($0, the lab file; the rule stands here before the first counted hand)

**Status, 31 December 2026, 07:30 UTC: the plan. No counted hand has been played.**

**Like you're five:** before our robot dares a move of its own, it tries the move out in its head on a pile of made-up deals. If the pile is small, luck decides too much, so it is careful and often stays with the book. What if the pile is twice as big? And would it win the same by just being a little less careful, which costs no time?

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
