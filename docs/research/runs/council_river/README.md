# River search that asks the council what the others hold

**The answer: not played yet.** This page is the plan, written on 26 December 2026 before any counted row. $0, offline, our own programs only. It adopts nothing and changes no bot.

## Like you're five

On the last card, our bot can stop and think the hand through anew. To do that it has to guess which cards the other player has. Today it guesses: "you play like me, or maybe you have just anything". Weak players don't play like us, so the guess is wrong, and a wrong guess spoils the thinking.

But our bot has a second helper, the council. It has watched this player all evening and knows how several kinds of weak players play. So we ask the council what the other one is likely to hold, and think with that. Only against somebody the council is sure about. Against everybody else nothing changes.

## Why

From the river's truth test with `big-tree` itself in the seat (`../search_next/river/truth/BIG_TREE_RESULTS.md`, on main since 26 December), in bb/100:

| Five of | Today's river search over the plain file | If it knew the others' true chances of every hand | So the wrong guess costs | A third of it, the bar |
| --- | --- | --- | --- | --- |
| `learned` | +1.35 ± 0.27 | +2.47 ± 0.28 | 1.12 ± 0.13 | 0.4 |
| `formula` | +1.36 ± 0.33 | +5.49 ± 0.39 | 4.13 ± 0.33 | 1.4 |
| `amateur` | +0.99 ± 0.54 | +6.31 ± 0.61 | 5.32 ± 0.39 | 1.8 |
| itself | +2.29 ± 0.30 | +3.22 ± 0.33 | 0.93 ± 0.10 | |

Three better guesses were tried on 24 December and failed by far (`../search_next/river/better/RESULTS.md`). None of them knew anything about the players at the table. The council does.

## How it is built, all from parts that exist

| Part | From | New |
| --- | --- | --- |
| When to trust it | The council's own safety: surely unlike us, by the notes and by this hand, and the player's account covers the hand's price | nothing |
| What the other one holds | The council's models, 12 of each kind, those that fit the notes best. Each says for all 1,326 hands how likely it is to have played the hand as we saw it | `Council::hands_at` hands these numbers out. Until now the council drew single hands from them |
| Putting the kinds together | | `Mix`: every kind counts the same (`equal`), or by how well it foretold this player (`posterior`). Perhaps with today's blind share on top (`+0.2`) |
| The thinking | Today's river search. It could already start from given hands: the truth test uses that | nothing |
| Who decides | The council's own move stands where it differs from the file's. Elsewhere search plays | `Way` in `engine/crates/search/src/council_river.rs` |

**It is off.** No agent's name asks for it, so every bot plays exactly as before. If the test says yes, it gets a name of its own.

**The price.** A hand in which the council is open is already charged to the player's account, whether the council changes a move or not. So nothing new is charged. But somebody who only acts weak may win more from an open hand than before, because now more of our moves lean on what the models say. That has to be measured before anybody proposes this for a real bot (below, "If it passes").

## The simplest first test

The truth test's instrument, with the council behind the chair (`engine/crates/exam/examples/council_river.rs`):

- The plain file plays sessions of 300 hands against five weak players. A council behind its chair sees what the seat sees, and keeps its notes and accounts as it would at a table.
- Every river of two that the seat reaches is then worked out over all hands of both, once for every way to play it. So the difference between two ways has no luck of the cards in it.
- The real chances of the weak player come from asking it 64 times with each hand. Search that "knows the truth" is told another set of 64 draws than the one it is scored on.

| Way | What plays the river |
| --- | --- |
| `file`, `guess`, `truth` | the plain file; today's search; search that knows the true hands. As in the old test |
| `X-open` | search with the models' hands where the council is open, today's search elsewhere |
| `council+guess` | the council, and today's search where it would play as the file: what we could already build today |
| `council+X` | the same, but with the models' hands where the council is open |
| `truth-open`, `council+truth` | the ceiling for both |

**The council** is today's (`pays=0.06`, credit 7.5). The kinds of model that are related to the table's players sit out, as in all our honest tests: G at `formula`, R at `amateur`, T and D at `learned`.

**The file in the seat** is our best bot's own, `big-tree` (small form, sha256 `05a2ae68...`, all numbers the same), with its 200 card groups. (Until 01:55 UTC this page said "the lab file": `big-tree` came to this machine at 01:58, before any row.)

**Checked first, with no new figure (26 December, 03:52 UTC): it is the same instrument.** The program played the old test's first 600 hands again (`formula`, cards 1,318,641, 30 hands a table number, players of 1,316,700) and was held against the old rows (`../search_next/river/truth/lines/big-tree-formula.jsonl.gz` on main). All 36 rivers are there. `file` is the same to the last digit at all 36, `guess` and `truth` at 34. The other two are apart by at most 0.3 chips of a pot of 250 and 682, and both have lines rarer than 2 in 1,000: those the file plays on in every way, and with more ways fewer lines are that rare.

**What the check found:** the old rows had `big-tree` in the seat without `read=never-all-in+near-all-in`, the way our best bot reads bets that its tree doesn't know (`READ` in `tools/exam/make_config.py`). With that reading the same 600 hands reach 39 rivers instead of 36, and 10 of the 36 have another value, most by less than 2 chips, one by 670 (today's search in a pot of 18,702). So the figures of the table above are for the file with the plain reading. The runs here use the bot's own reading (`READING` in `run.sh`), so their bar is worked out from their own rows, not from that table.

### The rule, read once

One way of putting the kinds together is chosen on practice sessions, which don't count. **How it is chosen (written at 03:53 UTC, before any practice row was looked at):** 60 sessions at each of the three tables, four ways: `equal`, `posterior`, and both with today's blind share (`+0.2`). The one with the largest `council+X` minus `council+guess` in the mean of the three tables plays. If `equal`, the simplest, is within one error of it on the same sessions, `equal` plays. The number of sessions that count is set from the practice's spreads, not from its averages, and written here before the first one.

**What the practice said (26 December, 05:22 UTC; sessions 900 to 959 at each table, cards 1,319,200, none of it counts):**

| Hands from | At `formula` | At `amateur` | At `learned` | Mean of the three | More than `equal`, same sessions |
| --- | --- | --- | --- | --- | --- |
| `equal` | -0.14 ± 0.28 | +0.35 ± 0.21 | -0.10 ± 0.10 | +0.04 ± 0.12 | |
| `posterior` | -0.21 ± 0.31 | +0.45 ± 0.26 | +0.13 ± 0.08 | +0.12 ± 0.14 | +0.08 ± 0.06 |
| `equal+0.2` | -0.13 ± 0.18 | +0.24 ± 0.22 | +0.08 ± 0.07 | +0.06 ± 0.10 | +0.03 ± 0.05 |
| `posterior+0.2` | -0.24 ± 0.21 | +0.27 ± 0.24 | +0.19 ± 0.07 | +0.07 ± 0.11 | +0.03 ± 0.07 |
| the true hands (the ceiling) | +0.89 ± 0.40 | +1.87 ± 0.23 | +0.26 ± 0.07 | | |

(`council+X` minus `council+guess`.) **`posterior` plays:** it has the largest mean, and `equal` is 1.3 errors behind, more than one.

**How many sessions count: 200 at each table, 700 to 899, and no more after that.** From the practice's spreads that gives an error of about 0.21 at `formula` and 0.17 at `amateur` for point 1, and 0.08 for the mean in point 2, so point 2 can see a gain from about 0.2 bb/100. A smaller one wouldn't be worth the work. The practice makes me expect a no at `formula` (`posterior-open` minus `guess` +0.07 ± 0.40). It is played all the same: 60 practice sessions are no answer, and the rule was written for these.

Then, on fresh sessions and cards:

1. **The old bar for a better guess, at `formula` and at `amateur`:** `X-open` minus `guess`, less a third of `truth` minus `guess`, is at least 2 errors above zero.
2. **It has to help the bot we really have, the one with the council:** `council+X` minus `council+guess`, the mean of the three tables, is at least 2.5 errors above zero, and at no single table 2.5 errors below.

| Answer | What follows |
| --- | --- |
| Both hold | It goes on: the steps below |
| Only 1 | The hands are better, but the council already wins what they are worth. It stops |
| Only 2 | It helps less than hoped for. The manager decides whether that is worth the next step |
| Neither | It stops, with this fact |
| More than 1 river in 100 at a table can't be worked out | No answer |

`run.sh` plays it, `read.py rule FOLDER X` works it out (tests: `tools/council/tests/test_council_river.py`).

### If it passes

1. A bot that really sits at a table with it, and a match against the council with today's search. The instrument knows no memory effects and only rivers of two.
2. What somebody wins who acts weak and then strikes, with this in the seat, against today's price. It may cost more than 0.06.
3. The turn and the flop, where the same hands could be used.

## What it can't say

- Only rivers of two players that the plain file reaches. A council that plays the earlier streets reaches others.
- It knows the others' hands better, not their habits. Search still thinks that they play the river well. The council's own moves are what uses the habits.
- The weak players are three kinds of programs, not people.

## Seeds

`council-river`, 1,319,161 to 1,319,200 (`docs/research/seeds.json`): cards with `big-tree` in the seat 1,319,171 (`formula`), 1,319,172 (`amateur`), 1,319,173 (`learned`), 1,319,174 (five of the file itself, explains only); 1,319,161 to 1,319,164, in the same order, were meant for the lab file and are held; practice and speed, never counted, 1,319,199 and 1,319,200; the rest held. The weak players are the exam's tuning people of 1,316,671, sessions 700 to 899 for what counts, 900 to 999 for practice. No held-out table, no sealed people, no judging seed.

## Beside another run

Builds and tests of this ran beside part 4 of the thinker (`../exam/thinker/`) from 01:29:39 UTC on 26 December. Until 01:42 they took up to one of the four cores, although they ran with `nice -n 19`: this system shares its cores between sessions first (`autogroup`), so `nice` only counts within one. From 01:44 on they ran with `echo 19 > /proc/self/autogroup` and took about a tenth of a core. Part 4's results don't hang on the clock, its times do.
