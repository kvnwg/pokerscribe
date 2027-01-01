# Lean more, now that the brake is inside?

**Rests since 1 January 2027, 02:30 UTC, before any of its hands was played.** [BRAKE.md](BRAKE.md) found that no brake at all is needed once the thinking leans: three quarters of trust without it win 2.14 ± 0.18 more, and who knows everything wins 6.91 ± 0.40 less. [FREE.md](FREE.md) asks the same question that way, and keeps 0.75 with the brake inside for comparison. Everything below stands as it was written.

**Plan, 1 January 2027, committed before the first counted hand, and before any hand of [INSIDE.md](INSIDE.md) was played.** $0, free machines. It adopts nothing.

**Like you're five.** Our bot guesses that strong players play a bit like our books, and wins from that guess. The more it trusts the guess, the more it wins: at half trust 1.5 per 100 hands on the last card, at three quarters 2.8. But at three quarters somebody who knows everything about us wins 11 more from us, so we stopped at half. If the new safety rule takes those 11 away again, we may trust more.

**Why now.** On the river, with the brake after the solve, lean 0.75 was 1.27 ahead of 0.5 among strong strangers (+2.77 ± 0.13 and +1.50 ± 0.09 over today's thinking, [OWN_LEAN.md](../strong_map/OWN_LEAN.md)), and the enemy who knows everything won 11.2 ± 0.2 more than today instead of 2.2 ± 0.1. Three quarters of trust fell for that reason alone. In the first looks the brake inside took 12.5 to 13.8 off the enemy's winnings in every form that was tried (INSIDE.md).

## What is played

The very rivers of [BRAKE.md](BRAKE.md) and INSIDE.md, the same 60,000 hands, five of the outside bot, of `second`, of `small` around our best bot's file. `SET=more bash brake.sh ...`. All with the brake inside (`inside=river`), leaning on our own file and the four advisers:

| Way | Trust |
| --- | --- |
| j | 0.65 |
| k | 0.75 |
| l | 0.9 |

Beside them stand today's thinking (in the same run) and from INSIDE.md's rows, river by river, way a (0.5, the brake after the solve: the river of the pieces' exam) and way g (0.5, the brake inside).

## The rule

E is what the enemy who knows everything wins from us less what he wins from **today's** thinking. W is what we win less the form whose place it would take: **g if INSIDE.md says yes to it, else a.** Both at the three tables together, each counted alike; e is one standard error.

- **A share wins more** if W is over 0 by 2.5 errors, and at no single table 2 errors behind.
- **YES** if it wins more and E + 2e is at most 0: then our bot wins more and is no easier to beat than today's, even for somebody who knows all of it.
- **The owner's** if it wins more and E is over 0 by 2 errors: a trade-off, and both figures go to him with the question.
- **Not sure** in between: shown, and it doesn't go on without 40,000 fresh hands a table.
- **Of several with a yes** the one with the largest W goes on, and of those within one error of it the one with the smallest share.
- **After a yes:** the same road as in INSIDE.md: the three weak kinds with the council in front (at most 0.5 behind), whole evenings at the four strong tables, then an exam. The best of three is flattered a little; the whole evenings are fresh.

**What I expect (the manager):** W of 0.75 less 0.5 about +1.2; E between -5 and +3. At 0.9 E over 0.

**What it can't say:** nothing about the flop and the turn, about three or more in, or about strong players who aren't like any book of ours ([THINKING_STRANGER.md](THINKING_STRANGER.md) asks about one who thinks).

## Who plays what

Twelve blocks of 5,000 hands on the free machines, each a line in [the queue](../queue/jobs.txt) (`more-...`), about half an hour each. Read once, when INSIDE.md is read and all twelve are there: `brake_read.py DIR more DIR2` (DIR2: INSIDE's rows). `brake_read.py DIR more DIR2 noise` prints the errors alone.
