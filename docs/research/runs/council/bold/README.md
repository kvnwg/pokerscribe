# Braver against players whose accounts are full: the plan ($0)

**Status, 29 December 2026, 20:30 UTC: two looks are read** (below, step 1). The new word is ahead of today's council or level with it at all five kinds of weak players, +10.8 ± 2.2 bb/100 on average, and +21.5 ± 5.7 at copies of real people. With all four kinds of model seated, as in the real bot, it is 7.7 ± 2.5 ahead over the exam's three kinds and level at `amateur`. These are looks, no proof. Helpers work on what is open: a learned judge, the safety, more sessions on the real file (rented, at most $5), and tables where only some players are weak. Nothing here adopts anything. No gate changes, and our best bot plays on as it is.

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

### What came out (40 sessions a kind, 12,000 hands, read at 17:53 UTC)

bb/100 more than the plain file `five`, priced, ± by session. The last two rows are the new word and V2 less today's council on the same cards.

| Form | Folk | `gut` | `formula` | `learned` | `amateur` |
| --- | ---: | ---: | ---: | ---: | ---: |
| Today's | +14.7 ± 3.7 | +34.5 ± 5.3 | +19.5 ± 2.7 | +8.3 ± 2.2 | +10.1 ± 3.3 |
| **`bold=0.19:1:agreed`** | **+36.2 ± 5.4** | **+56.7 ± 8.9** | +26.2 ± 5.4 | +10.6 ± 2.5 | +11.1 ± 3.2 |
| V2 | +32.4 ± 5.0 | +63.2 ± 8.7 | +21.0 ± 4.5 | +10.3 ± 2.3 | +10.1 ± 3.4 |
| The average, price 0.06 (not safe) | +50.2 ± 6.3 | +60.7 ± 9.9 | +47.6 ± 6.5 | +17.3 ± 3.8 | +1.3 ± 5.3 |
| ... without taking an error off | +49.2 ± 7.9 | +70.2 ± 12.2 | +73.6 ± 10.1 | +18.5 ± 4.9 | +6.4 ± 7.5 |
| ... and without the hedge | +22.3 ± 11.3 | +63.7 ± 14.3 | +112.5 ± 13.7 | +11.3 ± 5.2 | -7.9 ± 9.6 |
| ... and without account and gate | +22.4 ± 12.9 | +73.6 ± 14.0 | +178.8 ± 12.7 | +34.0 ± 7.8 | -10.6 ± 11.2 |
| Somebody who knows the players | +65.9 ± 9.8 | not made | +295.9 ± 16.9 | +85.0 ± 8.0 | +143.0 ± 9.7 |
| **The new word less today's** | **+21.5 ± 5.7** | **+22.2 ± 6.7** | +6.7 ± 4.8 | +2.4 ± 2.1 | +1.0 ± 3.6 |
| V2 less today's | +17.8 ± 5.7 | +28.7 ± 6.5 | +1.6 ± 3.9 | +2.0 ± 2.3 | 0.0 ± 3.8 |

- **Over the five kinds, each counting the same: the new word +10.8 ± 2.2, V2 +10.0 ± 2.1.** They win the same. So the safer of the two is the better one.
- **The error margin and the hedge stay.** Without them only `formula` wins clearly more, whose habits are the simplest. At real people it costs.
- **At real people our models reach half of the ceiling with the new word and three quarters with the average.** What is left there is the price of safety, not better models.
- **At `amateur` no form gets near the ceiling.** The related kind of model is left out there. That is the learned judge's question.

### The second look: all four kinds of model seated, as the bot is really fielded (read at 20:21 UTC)

The same file, cards and sizes, 40 sessions a kind, now with the players' own relatives among the models, as the exam seats them. bb/100, less today's council on the same cards.

| Form | `amateur` | `formula` | `learned` | Mean of the three |
| --- | ---: | ---: | ---: | ---: |
| Today's council over the plain file | +14.3 ± 3.5 | +17.5 ± 2.7 | +15.7 ± 3.2 | +15.8 ± 1.8 |
| **`bold=0.19:1:agreed` less today's** | **-0.8 ± 4.4** | **+12.9 ± 4.3** | **+11.1 ± 4.3** | **+7.7 ± 2.5** |
| `bold=0.24:2:average` less today's | 0.0 ± 4.0 | +14.1 ± 4.6 | +6.4 ± 3.9 | +6.8 ± 2.4 |
| V2 less today's | -2.6 ± 4.6 | +10.6 ± 4.7 | +10.9 ± 4.6 | +6.3 ± 2.7 |
| The average at its own price 0.24 less today's | -6.5 ± 3.3 | +5.8 ± 4.5 | +5.3 ± 4.7 | +1.5 ± 2.4 |
| The average at today's price (not safe) less today's | +3.1 ± 5.6 | +45.3 ± 5.0 | +28.4 ± 4.1 | +25.6 ± 2.9 |

- **The braver ways hold up in the real seating.** At `amateur` they are level, with an error too large to say that they pass the exam's limit there (at most 2 behind, the error counted in). The rented test has ten times the sessions.
- **The price of safety is the largest thing left:** the plain average at today's price wins about 18 more a hundred hands than the best form here whose price is meant to be safe.

**What the looks don't say.** (1) `amateur` is too close to call, see above. (2) Every table here seats five weak players. A real one has some, and one strong player in the pot shuts the council: with two weak players of five today's council keeps 0.22 ± 0.05 of its win with five, with one 0.09 ± 0.04 (`../../fresh_eyes/MIXED.md`, small files). `claude/mixed-pots-1` works on it. (3) Safety (`claude/bold-safety-1`). (4) The bot didn't think here.

## Step 2: what comes after it

1. **Prices for `plain` and `free`** by strikes (`trap6`, `fcpa6`, wide-T) at five open councils on the real file.
2. **A learned judge** instead of "all agree" or "the average": from many decisions with a known price, learn how far the four opinions can be trusted, by street, kind of move and spread. Its own page, its own plan.
3. **One confirming test** of at most two forms on fresh cards and fresh players, its rule written before: ahead of today's council by 2.5 errors over the five kinds, behind at none by more than 2 with the error, and somebody who knows everything and plans a session wins no more from it than from today's.
4. **Then the exam**, and the owner's word. If the price of safety turns out to be what costs the most among real people, he gets the figures, because how safe is safe enough is his to say.
