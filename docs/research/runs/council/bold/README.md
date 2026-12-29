# Braver against players whose accounts are full: the plan ($0)

**Status, 29 December 2026, 15:45 UTC: the first look runs.** Nothing here adopts anything. No gate changes, and our best bot plays on as it is.

**Like you're five.** Our robot knows four kinds of bad players and what each of them would do. It could win a lot from them. But it is very careful: it only dares something when all four of its little advisers agree, and only when the other player has already lost enough to pay for a mistake of ours. We want it to dare more with somebody who has clearly lost a lot, and to stay careful with everybody else.

## Why this comes next

- **The strong side has little left.** A better file no longer makes the whole bot better (`../../exam/thinker/RESULTS_FOUR.md`: +1.25 alone, 0.0 with the thinking on).
- **The weak side has very much left** (`../room/README.md`, lab file, the exam's three weak kinds, bb/100 more than the plain file): somebody who knows the players +259, our four kinds of model without any caution **+102**, all four must agree +37, today's council with its account **+12**.
- **At single real people** today's bot is level with our old rule engine B0 (`big-tree`: +41.8 ± 2.2 against +45.7 ± 2.2), and braver councils won 8 to 20 more there (`../folk/README.md`).
- **What stopped them** on 25 December: the price of safety, and the `amateur` kind, where the average of the four plays worse than "all must agree" (V2: -7.0 ± 2.2). The line was to rest until the thinking stood. It has stood since 26 December.

## The new word

`bold=PAYS:FROM:WAY`, up to four of them joined by `+` (`Trial::bold` in `engine/crates/council/src/agent.rs`), off unless asked for. If everybody still in has at least PAYS + FROM left in the account (counted as `pays=` is), the hand is played in a braver way and costs PAYS instead. So the bold hands live on what is left over, and the usual ones never go hungry.

| Way | In words | The same as |
| --- | --- | --- |
| `agreed` | The average of the four decides, extra bluffs only if all agree | `agree=off&bluffs=agree` |
| `average` | The average decides about everything | `agree=off` |
| `plain` | The same without taking a standard error off | `agree=off&margin=0` |
| `free` | The same without the hedge | `agree=off&margin=0&hedge=0` |

**Why it stays safe, on paper.** Whoever knows everything wins from an open hand what the best strike brings in that way. If each way costs at least that, no mixture of ways is a bargain, and what is left to him is the credit that every stranger starts with, as today. So every way needs its own measured price before it may be used: `agreed` has one (0.19, `../planner/README.md`), `average` 0.24 (`../room_safety/README.md`), `plain` and `free` have none yet.

## Step 1: the first look (exploratory, chooses nothing by itself)

Today's file `five` in its small form, 40 sessions of 300 hands a kind, priced (60 play-outs a changed move, against the very players), each kind without the related kind of model. The same cards for all forms, seeds 1,320,261 to 1,320,265.

| Form | Words beside `salt=1&home=seat` | What it shows |
| --- | --- | --- |
| Today's | `pays=0.06&credit=7.5` | |
| V2 | `pays=0.19&credit=5&agree=off&bluffs=agree` | |
| The average, the average without the error off, and without the hedge too, at today's price | `agree=off`, `margin=0`, `hedge=0` | What each caution costs. At 0.06 none of them is safe |
| The last one without account and gate | `gate=off`, no `pays` | The most that our models bring |
| The new word | `pays=0.06&credit=7.5&bold=0.19:1:agreed` | |
| Somebody who knows the players | `see=truth&hedge=0` | The ceiling. A measuring tool, never a bot |

## Step 2: what comes after it

1. **Prices for `plain` and `free`** by strikes (`trap6`, `fcpa6`, wide-T) at five open councils on the real file.
2. **A learned judge** instead of "all agree" or "the average": from many decisions with a known price, learn how far the four opinions can be trusted, by street, kind of move and spread. Its own page, its own plan.
3. **One confirming test** of at most two forms on fresh cards and fresh players, its rule written before: ahead of today's council by 2.5 errors over the five kinds, behind at none by more than 2 with the error, and somebody who knows everything and plans a session wins no more from it than from today's.
4. **Then the exam**, and the owner's word. If the price of safety turns out to be what costs the most among real people, he gets the figures, because how safe is safe enough is his to say.
