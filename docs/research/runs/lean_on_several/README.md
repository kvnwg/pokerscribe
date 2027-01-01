# LEANING ON SEVERAL FILES: a river answer that expects the others to play as our files do, but not blindly

31 December 2026, $0, offline, on one free machine, asked for by the manager. It adopts nothing and changes no gate. The plan below was written before the first figure; what came out stands first.

## THE TURN (read once, 31 December 2026, 19:58 UTC): 0.5 is ahead of today at every table, but not as good as the step

36,000 hands and about 5,000 turn decisions at each table, seeds 311 to 313. bb/100 over all hands, today's turn thinking is 0 (the plan is below, "The turn"):

| | The outside bot | `second` | `small` | Together | Less the step |
| --- | ---: | ---: | ---: | ---: | ---: |
| The step by the mean | +3.01 ± 0.53 | +1.58 ± 0.65 | -0.93 ± 0.71 | +1.22 ± 0.37 | 0 |
| **Lean 0.5** | **+0.51 ± 0.16** | **+0.48 ± 0.19** | **+0.60 ± 0.20** | **+0.53 ± 0.11** | -0.69 ± 0.36 |
| Lean 0.5 on `five` alone (the control) | +0.39 ± 0.17 | +0.38 ± 0.19 | +0.19 ± 0.16 | +0.32 ± 0.10 | -0.90 ± 0.36 |
| Lean 0.75 | +1.03 ± 0.25 | +0.71 ± 0.28 | +0.87 ± 0.31 | +0.87 ± 0.16 | -0.35 ± 0.35 |

- **The manager's line for 0.5, the one that will be acted on: yes.** Over today by 5.0 errors at the three tables together (3 were asked), and behind at none.
- **The stricter second question for 0.5, measured against the step: no.** The step by the mean wins 0.69 ± 0.36 more, 1.9 errors.
- **The plan's own question, 0.75 against the step: a yes that is worth nothing.** It is behind the step by 0.350 with an error of 0.354, so it is "within one error" by a hair, and at no table behind today. A coin could have said the other thing.
- **So on the turn leaning is safe but small, and the step is larger but uneven.** The step wins most at the outside bot's table and falls behind at `small` again, by 1.3 errors. On the river leaning beat the step because the step lost 5 there at `small`; here it lost only 0.9.
- **`five` alone at 0.5 is over today by 3.2 errors and behind at none.** It was only the control here, so that is a look, not an answer.
- **The turn brings about half of what the river does** (+0.53 beside +1.14 at 0.5). Whether the two simply add up in the whole bot isn't known.
- **What an enemy makes of it on the turn isn't measured.** The program that works it out knows only rivers.

Output of the reader: `turn.txt`. Rows: this branch, `rows/turn-search-road-1.tar.xz` (the hands of blocks 2 to 5 at the outside bot's table), and the machines' branches.

## OUR OWN FILE ALONE (read once, 31 December 2026, 19:25 UTC): yes at 0.75, but there the other files are worth as much again

240,000 fresh hands at each table, seeds 1,322,481 to 483. bb/100 over all hands, today's river thinking is 0 (the plan is below, "Our own file alone"):

| | The outside bot | `second` | `small` | Together |
| --- | ---: | ---: | ---: | ---: |
| **Lean 0.75 on `five` alone** | **+1.68 ± 0.24** | **+1.38 ± 0.31** | **+0.40 ± 0.27** | **+1.15 ± 0.16** |
| Lean 0.75 on all files | +2.02 ± 0.22 | +2.68 ± 0.29 | +1.78 ± 0.26 | +2.16 ± 0.15 |
| Lean 1 on `five` alone (a look) | +0.74 ± 0.35 | +1.12 ± 0.42 | **-4.16 ± 0.41** | -0.77 ± 0.23 |

- **By the line written before: yes.** It is 7.2 errors over today's thinking at the three tables together, and behind at none.
- **But turning the dial from 0.5 to 0.75 brings `five` alone little:** +1.15 ± 0.16 here, +0.77 ± 0.07 at 0.5 in the runs before (other hands). At `small` it brings nothing: +0.40 ± 0.27 and +0.57 ± 0.12. With all files the same turn of the dial brought +1.0.
- **The further we lean, the more the other files matter.** At 0.75 they add +1.01 ± 0.13. They hold back what `five` gets wrong about others, and that is what hurts at the end of the dial: leaning on `five` alone all the way loses 4 bb/100 at `small`.
- **At the outside bot's table, the only real stranger, `five` alone does nearly as well as all files** (+0.34 ± 0.20 less).
- **So for `five` alone too, 0.5 looks like the share:** most of the gain, and by the enemy's figures for all files a small part of the price. What the enemy wins from `five` alone (`RUN=enemy-alone`) is played and stays unread: its reader wants the same rivers to come out the same in both runs, and the ruler cuts rare lines by the ways that stand beside each other, so they don't (found in [FREE.md](FREE.md), 1 January 2027). The form is no candidate any more, so the reader isn't mended for it.

Output of the reader: `alone.txt`. Rows: the branches of machines 1, 3 and 5.

## THE ENEMY (read once, 31 December 2026, 18:57 UTC): 0.5 stays nearly as safe as today, 0.75 doesn't

180,000 hands, 15,089 real rivers worked out over all hands, no luck of the cards. bb/100 over all hands, more than with today's river thinking (the plan is below, "What an enemy makes of it"):

| | The outside bot | `second` | `small` | Together |
| --- | ---: | ---: | ---: | ---: |
| **What we win more from who really sits there** | | | | |
| Lean 0.5 | +1.04 ± 0.09 | +1.33 ± 0.12 | +1.06 ± 0.12 | **+1.14 ± 0.06** |
| Lean 0.75 | +1.87 ± 0.17 | +2.34 ± 0.22 | +1.42 ± 0.22 | **+1.88 ± 0.12** |
| The plain file, no thinking on the river | -1.76 ± 0.14 | -1.29 ± 0.15 | -2.14 ± 0.15 | -1.73 ± 0.09 |
| **What an enemy who knows everything wins more from us** | | | | |
| Lean 0.5 | +1.32 ± 0.17 | +2.38 ± 0.19 | +2.93 ± 0.23 | **+2.21 ± 0.11** |
| Lean 0.75 | +8.73 ± 0.35 | +11.15 ± 0.40 | +13.72 ± 0.46 | **+11.20 ± 0.23** |
| The plain file, no thinking on the river | +12.46 ± 0.39 | +13.10 ± 0.42 | +11.52 ± 0.37 | +12.36 ± 0.23 |

- **The gain is real, seen a second way.** This looks at the whole river and has no luck in it, on other hands than before: +1.14 and +1.88, where the played-out decisions said +1.14 and +2.02.
- **At 0.5 the price is small, at 0.75 it is large.** The thinking had made us 12.4 bb/100 harder to beat on the river than the plain file is. Lean 0.5 gives 2.2 of that back, lean 0.75 gives 11.2 back, nearly all of it.
- **The last step of the dial is the dear one:** from 0.5 to 0.75 we win 0.7 more from our three tables, and the enemy wins 9.0 more from us.
- **When does it still pay?** Lean 0.5 as long as fewer than 34 of 100 river opponents are such enemies, lean 0.75 as long as fewer than 14 are.
- **This enemy is the worst case.** He has our file, knows the others and p, and answers every hand perfectly. Somebody who only watches us play wins less. How much less isn't measured.
- **My view, for whoever decides:** 0.5 is the share to take on, not 0.75. The plans that run stay as they were written: on the turn 0.75 decides, and 0.5 is shown beside it.

If the enemy could come to the river with any hand alike, the same picture: +2.61 ± 0.13 and +11.33 ± 0.24. Output of the reader: `enemy.txt`. Rows: the branches of machines 1, 3 and 5.

## THE RIVER STANDS (31 December 2026, 17:32 UTC): yes again on fresh hands, and 0.75 is better than 0.5

The better share, 0.5, had to show itself again on 240,000 fresh hands at each table (seeds 301 to 303, read once when all 18 blocks were in). bb/100 over all hands, today's river thinking is 0. **The fresh hands alone:**

| | The outside bot | `second` | `small` | Together | Less the step |
| --- | ---: | ---: | ---: | ---: | ---: |
| The step by the mean | +3.04 ± 0.41 | +2.09 ± 0.47 | **-4.47 ± 0.45** | +0.22 ± 0.26 | 0 |
| Lean 0.25 | +0.42 ± 0.08 | +0.64 ± 0.10 | +0.56 ± 0.09 | +0.54 ± 0.05 | +0.32 ± 0.25 |
| **Lean 0.5** | **+0.98 ± 0.14** | **+1.28 ± 0.18** | **+1.41 ± 0.16** | **+1.22 ± 0.09** | **+1.00 ± 0.25** |
| Lean 0.5 on `five` alone (the control) | +1.01 ± 0.16 | +0.90 ± 0.19 | +0.96 ± 0.17 | +0.96 ± 0.10 | +0.73 ± 0.25 |
| **Lean 0.75** | **+2.06 ± 0.21** | **+2.42 ± 0.27** | **+2.21 ± 0.24** | **+2.23 ± 0.14** | **+2.01 ± 0.24** |

**Both runs together** (480,000 hands a table):

| | The outside bot | `second` | `small` | Together | Less the step |
| --- | ---: | ---: | ---: | ---: | ---: |
| The step by the mean | +3.00 ± 0.29 | +2.06 ± 0.33 | -4.77 ± 0.31 | +0.09 ± 0.18 | 0 |
| Lean 0.25 | +0.47 ± 0.06 | +0.58 ± 0.07 | +0.49 ± 0.07 | +0.51 ± 0.04 | +0.42 ± 0.18 |
| **Lean 0.5** | **+1.04 ± 0.10** | **+1.21 ± 0.12** | **+1.17 ± 0.12** | **+1.14 ± 0.07** | **+1.05 ± 0.17** |
| Lean 0.5 on `five` alone (the control) | +0.97 ± 0.11 | +0.76 ± 0.13 | +0.57 ± 0.12 | +0.77 ± 0.07 | +0.67 ± 0.18 |
| **Lean 0.75** | **+1.98 ± 0.15** | **+2.15 ± 0.18** | **+1.94 ± 0.17** | **+2.02 ± 0.10** | **+1.93 ± 0.17** |

- **First question, does 0.5 stand? Yes,** by the line written before: both runs together say yes, and the fresh run alone does too.
- **Second question, is 0.75 better than 0.5? Yes, on the fresh hands alone:** +1.08 ± 0.15, +1.14 ± 0.18 and +0.80 ± 0.17, together +1.01 ± 0.10. So on the turn **0.75 decides**.
- **Most of the gain comes from leaning at all, the smaller part from the other files.** Lean 0.5 on `five` alone wins +0.77, on all of them +1.14. At the outside bot's table, the only real stranger, the two are level (+0.97 and +1.04). The other files count most at `small`, where `five` is wrong most often. This control was only played at 0.5; how it is at 0.75 isn't known.
- **It isn't yet a figure of the whole bot:** one river decision at a time, at three tables of which two are cousins. **And the further the dial is turned, the more somebody can win who knows it.** That is being worked out now (below, "What an enemy makes of it").

Output of the reader: `again.txt`. Rows: this branch, `rows/again-search-road-1.tar.xz`, and the six machines' branches in the same folder (machine 2's pack was dropped from the tip of its branch by a merge, so it stands here too).

## The river, read the first time (31 December 2026, 16:31 UTC): yes, and the repeat was begun

240,000 hands and about 24,000 river decisions at each table. bb/100 over all hands, today's river thinking is 0:

| | The outside bot | `second` | `small` | Together | Less the step |
| --- | ---: | ---: | ---: | ---: | ---: |
| The step by the mean | +2.95 ± 0.41 | +2.02 ± 0.47 | **-5.08 ± 0.43** | -0.04 ± 0.25 | 0 |
| The step by `five` alone | +0.19 ± 0.47 | -0.27 ± 0.54 | -7.95 ± 0.48 | -2.67 ± 0.29 | -2.64 ± 0.24 |
| Lean 0.25 | +0.52 ± 0.09 | +0.52 ± 0.10 | +0.42 ± 0.11 | +0.49 ± 0.06 | +0.52 ± 0.25 |
| **Lean 0.5** | **+1.11 ± 0.14** | **+1.14 ± 0.17** | **+0.92 ± 0.17** | **+1.06 ± 0.09** | **+1.10 ± 0.24** |
| Lean 0.5 on `five` alone (the control) | +0.92 ± 0.16 | +0.62 ± 0.18 | +0.19 ± 0.17 | +0.58 ± 0.10 | +0.62 ± 0.25 |
| Lean 0.75 (a look, decides nothing) | +1.90 ± 0.21 | +1.88 ± 0.24 | +1.67 ± 0.25 | +1.82 ± 0.13 | +1.85 ± 0.24 |

- **Both shares say yes by the line written before:** each is more than 2 errors better than the step at the three tables together (0.25 only just: 2.1 errors; 0.5 by 4.6), and neither is behind today's thinking anywhere.
- **It wins at every table, also at `small`,** where the step by the same files loses 5 bb/100. The step wins more at the other two tables, but it plays another move in 45 of 100 decisions, and where the files are wrong it pays for all of them. The leaning solve changes 11 of 100 and keeps its balance.
- **The other files do help:** lean 0.5 on all of them wins +1.06, on `five` alone +0.58.
- **The gain isn't one lucky corner** (a look at the same rows, deciding nothing). Lean 0.5 at the three tables: with nothing to call +0.47, +0.71 and +0.60, facing a bet +0.64, +0.43 and +0.33; in pots up to 20 bb +0.12 to +0.26, from 20 to 60 bb +0.35 to +0.51, over 60 bb +0.34 to +0.61, every one of them by at least 2 errors. It isn't a rule like "call more" either: it moves about 0.4 of 100 decisions from folds to calls, and the rest is the same moves with other hands.
- **This is one river decision at a time, paid by three tables of which two are cousins.** It isn't yet a figure of the whole bot.

Output of the reader: `river.txt`. Rows: this branch, `rows/` (blocks 1 and 2), and the six machines' branches (quick-bot-1, shared-tree-lines-2, week-bot-1, anchored-1, search-road-lines-1, search-road-lines-2), in the same folder there.

By the plan the better share, **0.5, now plays 240,000 fresh hands at each table** (seeds 301 to 303, `RUN=again`). It stands if both runs together still say yes by the same line and the fresh run alone points the same way.

**A second question for the fresh hands, written before any of them was read:** the look at 0.75 did better than 0.5. It decided nothing here, so it is asked anew: is 0.75 more than 2 errors better than 0.5 at the three tables together, **on the fresh hands alone**, and at no table behind it? The answer says where the dial wins most among these players. It doesn't say what an enemy makes of it, and the further the dial is turned the more he can.

## Like you're five

When our bot thinks on the river, it looks for the answer that nobody can hurt. That is safe, but it leaves money with players who make mistakes. We know a second way: ask several of our own files "what would *you* hold, and what would *you* do?", and take the one move that wins most against all of them on average. In the lab that wins (+6.8 ± 1.3 bb/100 with four files). At one table (`small`) it loses, because the files that were asked all make the same mistake about bluffs.

This is the thing in the middle. Our bot thinks as always, but it is told: **"with chance p the other player is one of these files, and else he does whatever hurts you most."** So

- it leans towards the money where the files agree that there is some,
- it keeps mixing its moves, and it sees what a clever answer would cost it,
- and p is one dial: 0 is today's thinking, 1 is "I'm sure he is one of these files".

New here: it leans on **several files that sort cards in different ways**, so that a mistake of one of them is only a part of what the bot expects.

*Corrected at 17:45 UTC:* this page said before that leaning on our own file alone had been tried on 30 December and lost 1.2 ± 0.2 bb/100. That was something else with the same name ([`../two_gears/README.md`](../two_gears/README.md), `anchor=4`): there **both** players, we too, paid for every step away from our file. Here only the other player is expected to follow the files, now and then, and we answer as we like. What that test does say about this one: it lost at a table of strangers with another tree and other bet sizes, so whoever expects too much of our own book pays among people who don't play like it.

## The word

`lean=SHARE` in a name `over:...`, and `lean-on=FILE?tables=CARDS` once for each file beside our own (`engine/crates/search/src/lean.rs`). Off unless it is named. In a solve that leans

- **the other player's hands** are today's guess with the weight 1 - p, and the mean of what the files say with the weight p;
- **his moves** follow the files with chance p at every decision, and are free with the rest. "The files" are one player who is one of them and doesn't say which: a file that would hardly have come here with a hand has little to say about that hand;
- everything else is today's: the same bet sizes, the same number of rounds, the same brake (`known=0.01`: no move that our file makes less than once in 100). `lean-known=0` takes the brake off; it isn't tried here.

This is a known idea with a known name, a restricted Nash answer (Johanson, Zinkevich and Bowling, 2007; the form with the chance at every decision: Johanson and Bowling, 2009). The solver had it already.

## What is compared

The same river decisions for everybody, in pots of two, in hands that our file `five` plays up to the river. At each decision every move is played out 4,000 times against **whoever really sits there**, and each form is paid for its mix of moves (`strong_map`, `play.sh` here).

| Form | What it is |
| --- | --- |
| today | today's river thinking, the zero of all figures |
| the step | the move with the best mean lead over today's by all the files, if that lead is over one error of its own; never all in; else today's (`adviser-form=mean`, 1,000 play-outs a move for each file) |
| lean 0.25, lean 0.5 | the new thing, on the same files as the step |
| the control | lean 0.5 on `five` alone. If this is as good as the others, the other files aren't what helps |
| a look further along the dial | lean 0.75 on the same files as the step. **It decides nothing**: it only shows which way the dial runs |

| Table (five of them in the other chairs) | Files that are asked |
| --- | --- |
| 1. the outside bot | `five`, `second`, `small` |
| 2. `second` | `five`, `small` |
| 3. `small` | `five`, `second` |

**Nobody asks the file that sits at the table.** It is a test of the *method*: `second` and `small` sit in our exam, so the bot itself would get files of its own (`near`, `elder`, `other`, `coarse`), and those would have to be tested again.

## What counts as a yes (the manager's line)

Read once, with the three tables counting the same, errors by whole hands, hand against hand. For lean 0.25 and for lean 0.5 each:

- **Better:** it wins more than the step by over 2 errors. Or
- **As good, and safer:** it is within one error of the step (or ahead of it), and at none of the three tables is its figure under today's thinking.

Anything else is a no. Two shares are two tries, so **a yes has to show again**: the share that said yes (the better one, if both did) plays as many fresh hands (seeds 301 to 303). It stands if both runs together still say yes by the same line and the fresh run alone points the same way. If the second run doesn't, it was luck and is written down as that.

Only after a yes that stands comes the turn, with the same tables, forms and line (`lean-streets=turn+river`).

Beside it, deciding nothing: how often each form plays otherwise than today, and seconds a move on one core.

## The turn (written at 16:42 UTC, before a row of the repeat was read)

It starts only if the river's yes stands. The same three tables, the same files, the same way to pay; `lean-streets=turn`, and only turn decisions are judged (`strong_map --to 2`).

- **One share decides: the one that the repeat prefers** (settled at 17:00 UTC, still before a row of the repeat was read). If the second question above says yes, that is 0.75, else 0.5. One share is one try, so the turn needs no repeat of its own. The other share and the control (0.5 on `five` alone) are played beside it and decide nothing. 0.25 is left out: it won least on the river, and each form costs time.
- **A second question, written at 19:05 UTC before any row of the turn was read:** the enemy's figures make 0.5 the share that could really be taken on. So 0.5 is asked by the same line too, but as a second try it has to be better than the step by 2.3 errors, not 2 (or as good, and nowhere behind today).
- **And the manager's line for 0.5, which is the one that will be acted on** (asked for at 19:10 UTC, no row of the turn read by anybody): over today's thinking by 3 errors at the three tables together, and behind at none.
- **The line is the same:** better than the step by the mean at the three tables together by 2 errors; or as good (within one error, or ahead) and at no table under today's thinking.
- **36,000 hands at each table**, about 6,300 turn decisions: a turn decision takes about ten times as long as one on the river, since every form works out what the river is worth by itself. Six machines, about two hours each. The error will be larger than on the river, by about 2.5 times.
- Seeds 311 to 313.

## How many hands, and seeds

**240,000 hands at each table**, in six blocks of 40,000 that take turns, so that all three tables grow together. That is about 23,000 river decisions a table and four hours on this machine. From the practice rows I took the errors and nothing else: ± 0.3 to 0.45 bb/100 a table and **about ± 0.22 for the three together** between a leaning form and the step. A difference of half a big blind in 100 hands would be seen. The rows are read once, when all blocks are in. Since 15:40 UTC six free machines play blocks 3 to 6 of each table (`free.sh`; the hands from 80,000 on), and this one blocks 1 and 2: the same hands as planned, only sooner.

Seeds 1,322,281 to 1,322,320 (`docs/research/seeds.json`, `lean-on-several`):

| Seeds | For |
| --- | --- |
| 281 to 283 | trying the programs out and the clock, at tables 1, 2 and 3. Never counted |
| 291 to 293 | the river, counted, tables 1, 2 and 3 |
| 301 to 303 | the river again, only after a yes |
| 311 to 313 | the turn, only after a yes that stands |
| 315 to 317 | the enemy on the river |
| 318 to 320 | the flop, in the night after the turn |
| the rest | held |
| 1,322,481 to 483 | our own file alone, the river |
| 1,322,484 to 520 | held |

## What this can't see

- **One decision at a time.** After the move that is paid our plain file plays on. If a leaning answer means to do something clever two moves later, that isn't paid here. The river has few such lines.
- **The first moves of the hand are the plain file's**, not our whole bot's. The river pots are therefore a little different from those of the whole bot.
- **Cousins.** `second` and `small` are files of ours with their own card groups. Only the outside bot is a real stranger, so table 1 says the most.

## The flop: yes, it can lean too (built, off unless named, not tried for strength)

`lean-streets=` takes `flop` as well (`flop+turn+river`, or any of the three). The solve that thinks a flop through while the hand is played already had what is needed: at any decision of the other player he can be told to follow given moves with chance p and be free with the rest. So nothing in the solver changed, only the word was closed to the flop before.

- **What leans:** the other player's hands at the start of the flop, and all his moves on the flop, in every bet and raise that the solve looks at.
- **What doesn't:** what the hand is worth when the flop is over. That stays priced as today: both players pick freely among four ways to go on by our own file (as it plays, and with more folds, more calls or more raises). So the further a mistake of his lies in the hand's future, the less the flop answer reaches for it. The turn has the same edge, one street later; the river has none.
- To let the prices lean too, the leaf tables would have to be made anew from several files. That is a bigger matter (a table for each file, hours of building), and I would only ask for it if the turn says yes and the flop as it is wins little.

**1 January 2027, 04:15 UTC, before a row of the flop is read: this test is broken off and read as a look.** Its form, today's brake laid over the plan, is refused ([BRAKE.md](BRAKE.md)), so its answer can no longer adopt anything, and five of the six machines went on to the exam when theirs was called. What is there is read once for one question: is the flop worth a new test without the brake (72 core hours)? **Dropped** if lean 0.5 on all files is under +0.2 bb/100 over today's with 2 errors added; else the new test is made, on fresh cards, and whatever stands here doesn't count in it.

**And since 07:09 UTC on 1 January there is an answer on fresh hands, without the brake: [FLOP.md](FLOP.md).** Leaning wins +0.38 ± 0.14, the files' own move where it is half a blind ahead +2.89 ± 0.23.

**Its test (planned at 17:20 UTC, before any figure of the repeat, the turn or the flop):** the same as the turn's, in the night after it (`RUN=flop`).

- The three tables, the files and the way to pay are those of the turn. The forms are 0.75 and 0.5 on all files and, as the control, 0.75 on `five` alone (changed at 17:50 UTC from 0.5 on `five` alone, before any figure of the flop, when 0.75 was still to decide). The bot thinks as today's best does, on every street; only flop decisions are judged (`--from 1 --to 1`) and only they lean (`lean-streets=flop`).
- **0.5 on all files decides** (changed at 19:05 UTC from 0.75, after the enemy's figures for the river and before any row of the flop was read: 0.75 gives an enemy too much to be taken on). 0.75 and the control are looks. By the same line as the turn: better than the step by the mean at the three tables together by 2 errors; or as good (within one error, or ahead) and at no table under today's thinking.
- **It is played whatever the turn says**, as the machines are free in the night, but it is judged alone: a yes on the turn doesn't help it.
- **24,000 hands at each table**, about 5,600 flop decisions. By the spread in 33 practice decisions that is about ± 0.15 bb/100 a table for lean 0.5, ± 0.3 for 0.75 and for the step. In the practice run 200 hands took 4.7 minutes beside other work, so a block of 4,000 hands takes about an hour or a little more, and six machines three to four hours. Seeds 318 to 320.
- **What it sees less well than the turn's:** after the flop decision our plain file plays the turn and the river, not the thinking bot. The later the street, the less this matters; here it matters most.
- **A warning from the practice rows** (33 decisions, by what the files say and not by who sat there): leaning on the flop didn't win more even from the files themselves (-0.01 to -0.05 bb a decision, about the size of the error). On the river it plainly did. The prices at the flop's end, which don't lean, may be the reason. So I expect less here than on the river.

## Our own file alone (planned at 17:45 UTC, before a figure of it was seen)

The control of the two runs above leaned on `five` and nobody else. At 0.5 it won +0.77 ± 0.07 over today's river thinking, two thirds of what all the files win, and at the outside bot's table the same as they do. It needs **no other file**, so every machine and the owner's Mac could play it at once. At 0.75, where the gain was largest, it was never played. So it gets a test of its own, on fresh hands:

| Form | What for |
| --- | --- |
| today | the zero |
| **lean 0.75 on `five` alone** | **the only one that is judged** |
| lean 0.75 on all files of the table | how much the other files add at 0.75 |
| lean 1 on `five` alone | a look at the end of the dial. It decides nothing: at 1 nothing holds an enemy back any more |

- **The line (the manager's):** yes if it is over today's thinking by 3 errors at the three tables together, and behind at none.
- **240,000 hands at each table**, `RUN=alone`, seeds 1,322,481 to 483, read once. Without the step nobody has to ask the files what each move is worth, so a block takes less time than before.
- **On the same rivers as the enemy's test** (`RUN=enemy-alone`): what an enemy who knows everything wins from this form, beside lean 0.5 and 0.75 on all files. *Added at 19:00 UTC, when the enemy's figures for all files were known and nothing of this run:* also lean 0.5 on `five` alone, and lean 0.6 and 0.4 on all files, to see where the price begins to rise. **Lean 0.5 on `five` alone is now what would be taken on** (it was the control of the river's two runs, so its +0.77 there was never asked as a question). So it is asked here, by the manager's line and on what it wins from who really sits there, without luck: over today by 3 errors at the three tables together, and behind at none.
- **On the same turn decisions as the turn's test** (`RUN=turn-alone`): this form beside the others. **It decides nothing there;** the turn's own plan stays as it is.
- The reader is `alone.py`. For the last two it lays the rows of both runs beside each other, and stops if they aren't the same decisions at the same prices, to the last digit. (On practice rows they are. One thing differs in the enemy's test: what today's thinking wins from who sits there moves by up to 1.4 chips a river, since lines that no form of a run plays often are left to the plain file. So each form is measured against today's thinking of its own run. What the enemy wins is the same to the digit.)

**What it can't say:** `five` alone expects everybody to play our own book. At these three tables that was right often enough, also at `small`, where it is most wrong. Somebody further away from us than `small` isn't among them.

## What an enemy makes of it (written at 17:00 UTC, before a figure was seen)

Leaning means to expect something of the others. Somebody who knows that can do something else. How much is that worth to him?

- **The enemy knows everything:** our whole way of playing on the river, the files, their cards and p. He sits in the same chair with the hands that a player of that table really brings to the river, and from there on he plays the best answer to us with every one of them. He also tries bets of the sizes that our file has, the pot and all in, whatever the table's own player does.
- **It is worked out, not played:** the program `truth` with the word `attack` takes real rivers of two at the three tables and goes through all hands of both players, so there is no luck of the cards in it. Today's thinking, lean 0.5 and lean 0.75 answer **the same rivers**, and the files leaned on are those of the test above (`enemy.sh`).
- **The figure:** how much more he wins from lean 0.5 and from lean 0.75 than from today's thinking, in bb/100 over all hands, the three tables counting the same, errors by whole hands.
- **Beside it, from the same rivers:** how much more the leaning ones win from who really sits there. It is the gain of the first test once more, by a way that has no luck in it and looks at the whole river, not at one decision. With both figures: how many of 100 river opponents would have to be such enemies before the leaning costs more than it brings.
- Also shown: the same enemy if he could come to the river with any hand alike, which nobody does.
- **It decides nothing by itself.** It is for the owner, before an exam takes this up.
- **120,000 hands at each table** if six machines play it, 60,000 if three do; whichever is started is all of it, and it is read once. From practice rows I took the errors and nothing else: ± 0.1 to 0.2 bb/100 a table for lean 0.5 and ± 0.25 to 0.5 for 0.75, with 120,000 hands; the gain beside it to ± 0.1. A block of 20,000 hands takes a free machine about half an hour. Seeds 315 to 317.

What it can't see: an enemy who also plays the streets before the river to get there with better hands. The turn would need its own figure.

## Seconds a move (17:41 UTC, one core of a free machine, `think_clock`)

30 hands, 62 solves by each: 28 flops, 20 turns, 14 rivers. Two programs ran side by side each time, so only the two of a pair compare:

| Mean seconds a solve | Flop | Turn | River |
| --- | ---: | ---: | ---: |
| Lean 0.75 on all files, on all three streets | 2.8 | 1.8 | 0.12 |
| today, beside it | 4.0 | 2.8 | 0.09 |
| Lean 0.5 the same way | 4.3 | 3.0 | 0.19 |
| today, beside it | 5.0 | 3.5 | 0.12 |

Leaning costs no time where time counts: asking the files takes less than the solve saves, since the other player has less left to choose and the solve is good enough sooner. The slowest solve: 6.6 s against 8.8 s, and 10.3 s against 10.2 s.

## Checks before the first figure

- **Without the word nothing changes.** 31 decisions in 60 hands, on all streets, by today's searcher and by four others of the old names (another doubt, `step=`, `anchor=`, `adviser=`): the program from before the change and the new one write the same rows to the byte.
- **Since then two things were added,** the flop as a street that can be named and `--to` in `strong_map`: the same 31 decisions once more, the same to the byte. The rows of what the files say were worked out by hand on flops too, and a searcher told to lean on the flop does it there and before the flop, and with three in, nowhere.
- **The enemy test reads whole names:** a searcher asked for by its words and by its whole name gives the same figures in 13 rivers of 13.
- **The word does what it says** (`engine/crates/search/tests/lean.rs`): the files' hands and moves in the solve are those of one player who is one of the files, worked out by hand for each hand; leaning all the way (p = 1) wins at least as much from the files as anything else that was tried, over every hand; the further it leans, the more it wins from the files **and** the more an attacker who knows it wins from it; on streets that it doesn't name, and where a helper knows the others' hands, it is today's to the last digit; the same question has the same answer.
- **On the real files** (practice rows, by what the *files* expect, not by who sat there): the further it leans the more the files think it wins; it never makes a move that the brake forbids; no file was silent at any decision. It moves far less than the step: lean 0.5 changes about a tenth of the play, the step two thirds of all decisions.
- The suites of the searcher (`adviser`, `both`, `council_name`, `council_river`, `gears`, `live`, `rest`, `yardstick`, the library's own) and of the exam (`forks`, `whole`) pass.
