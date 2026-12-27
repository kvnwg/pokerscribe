# The exam after `five`'s: today's best bot with every small part that has passed its own test

**Status, 27 December 2026, 04:15 UTC: being prepared, nothing counted is played.** The kit, its reader, the deal and their tests are written. **The sizes and chances below are too good: practice hands show that this ruler can't see the guess** ([why](#the-ruler-is-too-coarse-for-last-cards)). A finer one is being built from a program that we have. $0. It starts only by the manager's word.

**Like you're five.** Our best bot gets a few small improvements. Each one passed a little test of its own. This exam asks: with all of them in at once, is the bot really better, and does nothing break? The improvements are small, so we don't let two bots play side by side and compare their money. We put both in one chair and look only at the moments where they disagree.

## What sits in it

**Who:** the winner of `five`'s exam, plus each part below that has passed by then. If `five` fails, the same on `big-tree` with `D`'s thinking. **Against:** today's best at that moment, which is the same bot without the parts.

| Part | In the settings | Its own test | State, 03:30 UTC |
| --- | --- | --- | --- |
| **The council's guess** of the others' hands, on the last card | `guess=yes` | +0.24 ± 0.03 at five weak kinds (about +0.13 ± 0.04 at the exam's three), +0.00 ± 0.03 among strong strangers | **Passed, its safety test too** (`claude/cheaper-safety-1`, 03:11 UTC) |
| **`B`, the leaning search,** on the last card or on every street | `leaning=river` or `every` | +0.31 ± 0.09 over today's rule at the outside bot | **Off until it holds against today's best** under the council: no weak kind 2 errors behind, no attacker wins more (the manager, 03:21 UTC). Playing at `claude/anchored-1`. [Why](#a-question-before-b-goes-in-it-may-lose-at-the-weak-tables) |
| **`five`'s own mend** for very big raises | `mend=SHA256` | `big-tree`'s was worth +0.11 ± 0.03 among the outside bot | About 05:00 UTC (`claude/trainer-average-1`). If its file can't leave that machine: `mend=no` |

**On the day no code changes:** one command writes the choice and everything that follows from it, a second deals the parts out, and both files are one commit:

```text
python3 docs/research/runs/exam/thinker/kit/next_version.py choose base=five guess=yes leaning=no mend=no
python3 docs/research/runs/exam/thinker/kit/deal_next.py
```

Until then the kit refuses every counted hand (`"open"` in `kit/settings-NEXT.json` isn't empty).

## The rule: not one word is new

The owner's nine lines for bots that think (`PLAN.md`, "The rule") stand as they are: 2.5 errors in test 1 and again in test 2 on fresh cards, among strong files (with the strangers alone at least 2) or at the weak tables; no weak kind over 2, strong files in both seatings within 0.75, fcpa6 within 5, wide-T within 20, errors included; the exam's look at itself.

**Every limit holds against three bots,** as in `D`'s and `five`'s exams: today's best, the same bot without its thinking, and the fixed file R+. Otherwise three small steps down would pass one after the other.

## How the lead is measured: both in one chair

- **At each hand's start a coin says which of the two plays.** Both are asked at every decision and both keep their notes. Only where they differ is the move priced, by playing the hand on. Where they agree nothing is counted, so there is no luck in it.
- **The exam tests this new ruler on itself** (`check-direct`): it measures something that is there for certain, `D`'s thinking over no thinking, in one chair and beside it by the two counts of before. Both have to agree within 3 errors, and the first has to see it. If not, the exam says nothing.
- **Not in one chair:** the other seating (one strong file among five of ours) and the attackers. The engine can't do it there, so they are counted as before.

## The sizes, and the chances

`python3 next_sizes.py`, 10,000 made-up exams a cell. In brackets: how often there is a clear win among strong files / at the weak tables / how often no limit breaks.

**Provisional until this morning's practice hands are in:** they say how far one hand is off when both bots sit in one chair, and how many seconds it takes.

**`B` is off for now** (the manager, 03:21 UTC). So the first table is the one that counts: 50,000 hands at each strong table, 400,000 at each weak one (`amateur` twice as many), 50,000 in the other seating, about 15 hours on 16 machines.

| In the new version | Worth what the tests said | Only as sure as those tests are | Half of it | Nothing |
| --- | --- | --- | --- | --- |
| **The guess alone** | 57 (0 / 66 / 87) | **52** (1 / 59 / 87) | 4 (0 / 5 / 86) | 0 |
| The mend alone | 56 (6 / 60 / 91) | **54** (8 / 56 / 91) | 3 (0 / 4 / 89) | 0 |
| **The guess and the mend** | 89 (5 / 97 / 92) | **82** (7 / 88 / 92) | 17 (0 / 19 / 89) | 0 |

- **The guess alone is a coin toss.** It is worth +0.13 at the exam's three weak kinds, and the error of one test is 0.04. For 8 times in 10 it would take about +0.15 there.
- **With the mend it is worth playing, if `five`'s mend is as good as `big-tree`'s was.** `five`'s own isn't measured yet. Under the council `big-tree`'s even looked a little behind at `amateur` (-0.60 ± 0.48). If it brings nothing at the weak tables (under about +0.03), this is a coin toss again.
- **If only the guess passes, something has to come with it:** at least +0.05 at the weak tables, or about +0.2 among strong files, strangers included. `B` would be such a thing if it holds against today's best.
- **Why the weak tables get the hands:** the guess speaks only on last cards where the council is open. Among strong files it almost never moves, so 50,000 hands are enough to hold the limits there.
- **One no in ten is only luck in the other seating.** 100,000 hands there would turn 82 into 87 and cost two more hours. The practice says whether that is needed: both bots play the same cards there, and that may take most of the luck out by itself.

**If `B` comes in,** the sizes change with the choice, by the same command: 200,000 hands at every strong and weak table, about 13 hours.

| In the new version | Worth what the tests said | Only as sure as those tests are | Half of it | Nothing |
| --- | --- | --- | --- | --- |
| The guess and `B`, if `B` is worth +0.31 everywhere | 93 (69 / 83 / 99) | **92** | 12 | 0 |
| All three, `B` worth +0.31 everywhere | 99 (92 / 94 / 99) | **98** | 25 | 0 |
| The guess and `B`, if it loses at the weak tables as feared below | 3 (3 / 0 / 95) | **16** | 3 | 0 |

**A bot that is no better never got a yes, in 10,000 tries of each.**

## The ruler is too coarse for last cards

**Found on practice hands, 27 December, 04:00 UTC** (2,400 hands at `amateur`, the guess alone in the new version; only the spread was read). One hand is off by about 2.6 big blinds, where the table above counted with 0.5. **One big pot on one last card makes 99% of it.** `D`'s own rows, read yesterday, say the same: on the last card one hand is off by 1.6 to 4.2 big blinds at the weak tables and by 1.0 among strong files.

- **Why:** the exam prices a move by playing the hand on against the cards that the other really holds. On the last card that is the whole pot or nothing.
- **Why I had it wrong:** the guess's own test doesn't play on. It works the last card out over all hands of both, so its hand is off by 0.05 to 0.2 only. I took the noise of its turn rows for the exam's.
- **What it means:** by this ruler the guess alone gets through about never, and with the mend hardly more. Four hundred thousand hands a table don't help, it would take tens of millions.
- **What I do now:** let the exam price last cards of two players the way the guess's and `B`'s own tests did (`exam::truth`, `council_river`), and everything before the last card as today. The rule and the limits don't change, only the ruler. If it holds its checks, the exam sees +0.13, in fewer hands than planned.

## May `five`'s rows serve again?

| Where | Answer |
| --- | --- |
| **For the win** | **No.** The lead over today's best comes from fresh cards alone |
| **For the limits against today's best** | **No.** Fresh cards too |
| **For the limits against the bot without thinking and against R+** | **Yes, as a known distance:** how far today's best stood over those two, with its error added. `D`'s exam did the same with the exam of 25 December |

**Is that the same luck twice?** Yes, in one small way, and it can't make a win. If `five` got past a limit by luck, that luck is still in the distance here. A weak kind that truly stands at -2 gets past one exam 2.5 times in 100; with fresh rows it would have to be lucky a second time. But whatever the new parts themselves break is measured fresh, against today's best. Playing the distance again would cost about as much as this whole exam.

## A question before `B` goes in: it may lose at the weak tables

**Answered by the manager, 03:21 UTC: `B` stays off until `claude/anchored-1` shows that it holds against today's best, `known=0.01` included, under the council.** `river d` and `every d` play at the three weak tables now.

`B` (the leaning search on the last card) was held against the plain file and against the older river search. **What it would replace is another one:** today's best bot already plays the last card by `known=0.01` (`C`'s rule). Both were held against the same older search, on rivers of their own, so one can be taken from the other (`runs/anchored`, `results/judge-known.txt` and `results/choose-ab.txt`; bb/100, no council on top):

| Five of | `C` over the older search | `B` over the older search | **So `B` over `C`, about** |
| --- | ---: | ---: | ---: |
| The outside bot | | | +0.31 ± 0.09 (on the same rivers) |
| Our own small stranger | +2.08 ± 0.21 | +1.79 ± 0.21 | -0.29 ± 0.30 |
| Copies | -0.33 ± 0.30 | +2.36 ± 0.22 | +2.69 ± 0.37 |
| `formula` | +1.15 ± 0.29 | +0.38 ± 0.34 | -0.77 ± 0.45 |
| `amateur` | +2.72 ± 0.36 | +0.38 ± 0.40 | **-2.34 ± 0.54** |
| `learned` | +0.42 ± 0.21 | -0.16 ± 0.29 | -0.58 ± 0.36 |
| **The three weak tables** | | | **-1.23 ± 0.26** |

- **What speaks against reading too much into it:** other cards, and no council. In our bot the council plays most of those rivers itself (it is open on 83 to 86 of 100 at `formula` and `amateur`, 44 at `learned`), so what is left of it may be a quarter.
- **What can settle it for nothing:** `claude/anchored-1` plays `C` beside `B` on the same rivers at the five other tables now, so `B` less `C` is in those rows. And its program can play `ARMS="river d"` at `amateur` under the council: what would really change in our bot. Its rule for "every street" asks about weak tables too, but against `B` on the river, not against today's best.

## Questions to the manager. Nothing is built on them

1. **The mend sits in the new version alone.** In `D`'s exam the thinking had to win by itself. Here a good mend could carry a `B` that does a little harm, about 0.1 at the most, because the mend isn't worth more. The page prints the lead by street, and the mend speaks before the flop alone, so it would be seen, but no line of the rule asks for it. Is seeing it enough?
2. **The error of 0.09 "on one machine" came from another ruler:** the truth test, which works every last card out over all hands of both. The exam plays hands on, so its error at that table is larger (the sizes count with that).

## What it could cost us (quality safeguard 1)

| Choice | Possible cost, bb/100 | Who would see it |
| --- | --- | --- |
| All parts at once: one that harms a little can hide behind one that helps | About as much as the best part brings, 0.1 to 0.3 | Partly the table by street. Each part's own test |
| A part worth nothing gets in because the others win | 0, and some seconds a move | Nobody needs to |
| Parts that each passed alone may disturb each other | Unknown, small | This exam: it plays them together |
| A true loss of up to about 1 at one weak kind can pass | That much there | The limit of 2 with the error in it |
| **Holes that only the new thinking opens** | **Unknown** | The hole finder on this very bot, before it is adopted. The page says "not to be adopted yet" until then |

**What each part meets:** strong files with four other ways of betting or sorting cards, one of them somebody else's bot; three kinds of weak players, new ones every 300 hands; two attackers with bets off the menu. No real people.

## Seeds

Deals 1,320,021 to 1,320,060, weak players 1,316,731 and 1,316,732, registered as `exam-next-version` in `docs/research/seeds.json`. Practice: 1,318,966 to 1,318,969, never counted.
