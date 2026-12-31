# Our bot at other stack sizes: how big is the hole? (from 29 December 2026, $0)

## Like you're five

Our bot learned poker at a table where everybody always has exactly 100 chips. At a real table one player has 20, one has 60, one has 300. We want to know how much our bot loses there because it never practised it. So we make a second bot that did practise with 50 chips, and a third with 200. We put each of them in the same chair as our bot, with the same cards. What they win more is the hole. Then we let our bot think before it moves, as the real one does, and look how much of the hole is left. And we built it a shelf: one book for each size of stack, and one notebook about the other players for all of them. At last we asked how many chips it should bring. Against people who play badly: many, because they go on paying and lose more. Against people who play well it hardly matters. Few chips are never good.

**THE ANSWER (31 December, 03:06 UTC, all counts complete, $0): the hole is real, the thinking doesn't close it among strangers, and only a book for each depth helps clearly.** With the thinking on, a file that practised there wins this much more than ours in the same chair (bb/100, small files of the lab):

| Everybody has | Among strangers | At the weak tables |
| --- | ---: | ---: |
| 50 blinds | **3.6 ± 0.8** | 1.0 ± 0.7 |
| 200 blinds | **5.8 ± 2.3** | -2.8 ± 1.7 (ours is ahead) |

- **50 blinds: the hole is smaller than the table says, and the book for it exists.** The lab's 50-file had about three times the practice of ours. With the same practice, and against the real file, the book is 1.5 ± 0.6 ahead among strangers and 1.8 ± 0.7 at the weak tables, with the thinking (`free50`, made and counted on `claude/next-tree-1`, `training/free_check/`; $0). It isn't in our best bot: its own exam comes first (`exam_50/`).
- **200 blinds: among strangers the hole is there, its size badly known** (anything from 1 to 10 fits), and more practice for the 200-file doesn't make it smaller: with twice as much it is ahead of ours by 7.5 ± 0.9 without the thinking, where the first one was by 5.7 ± 0.9. That the longer one is better than the first was missed by a hair (1.76 ± 0.72, 2.45 errors of 2.5). At weak tables ours stays ahead of both. A full-size book for 200 needs about 166 GB of memory to train.
- **75 and 150 blinds:** among strangers the nearest book will do, it costs 0.7 ± 0.5 and 0.5 ± 0.7. At the weak tables it costs more, 2.1 ± 0.5 and 1.0 ± 0.7. All without the thinking.
- **A table where every seat has another stack, as at a real one:** a shelf with three books wins 1.3 ± 0.3 more than our file alone among strangers and 0.8 ± 0.3 more at the weak tables, without the thinking.
- **No cheap mend passes.** The play before the flop lent by a 50-file (`loan`) takes 1.6 ± 0.7 off the 3.6, 2.3 of its errors where 2.5 were asked. A word less in the thinking (`free`) does nothing at 50 and harm at 200 (6.7 ± 1.8).
- **A book for fewer chips is no help at a weak table with 100 blinds,** once today's council plays over it (-1.4 ± 1.7).
- **How much to bring: 200 blinds to a table full of weak players, 100 or 200 where strangers sit, never 50.** With 200 instead of 100 our best bot wins 16 more against five weak players, 31 more when they have 200 too, and only 2 more where three of the five are strangers. The swings grow about as much as the winnings, or more.
- **What it took:** about 30 hours on one machine with four cores, and no money. Nothing here changes a bot.

**The whole bot can now take several files, one for each depth and number of players, with one set of notes over all of them; in 1,000 hands of the proof no move, no chance and no note differed from the plain files' ("One set of notes, many books").**

## How big is the hole? (steps 2 and 3)

Every figure is bb/100 with one standard error, read once, when its count was complete (`results/counts.txt`).

| Everybody has | Table | The file that practised there minus the 100-file | Of it, before the flop | The rest |
| --- | --- | ---: | ---: | ---: |
| **50 blinds** | five strangers | **+4.82 ± 0.42** | +1.59 ± 0.36 | +3.22 ± 0.38 |
| | the weak tables | **+4.20 ± 0.40** | +1.17 ± 0.35 | +3.04 ± 0.37 |
| | `formula` / `amateur` / `learned` | +0.59 ± 0.61 / +4.08 ± 0.71 / +7.94 ± 0.72 | | |
| **200 blinds** | five strangers | **+5.72 ± 0.91** | +2.56 ± 0.80 | +3.16 ± 0.94 |
| | the weak tables | **-4.85 ± 0.95** | -3.24 ± 0.85 | -1.61 ± 0.96 |
| | `formula` / `amateur` / `learned` | -4.37 ± 1.40 / +0.23 ± 1.79 / -10.40 ± 1.71 | | |

**Between the books: 75 and 150 blinds** (complete at 07:58 and 07:42 UTC on 30 December, each read once; plain files, without the thinking). "The rule's book" is the one the shelf asks there, the nearest by ratio: the 100-file at 75, the 200-file at 150.

| Everybody has | Table | A file that practised there minus the 100-file | Minus the book on the other side (50 or 200) | **So the rule costs** |
| --- | --- | ---: | ---: | ---: |
| **75 blinds** | five strangers | +0.72 ± 0.46 | +1.16 ± 0.52 | **+0.72 ± 0.46** |
| | the weak tables | **+2.06 ± 0.45** | -1.45 ± 0.49 | **+2.06 ± 0.45** |
| | `formula` / `amateur` / `learned` | +1.72 ± 0.70 / +0.67 ± 0.82 / +3.80 ± 0.79 | +1.35 ± 0.76 / -1.16 ± 0.88 / -4.55 ± 0.89 | as beside the 100-file |
| **150 blinds** | five strangers | **+1.83 ± 0.71** | +0.55 ± 0.65 | **+0.55 ± 0.65** |
| | the weak tables | **-4.03 ± 0.73** | +1.03 ± 0.71 | **+1.03 ± 0.71** |
| | `formula` / `amateur` / `learned` | -3.12 ± 1.08 / -3.55 ± 1.40 / -5.43 ± 1.29 | +0.87 ± 1.08 / -0.04 ± 1.33 / +2.26 ± 1.25 | as beside the 200-file |

- **Among strangers the hole is small at 75 and wide at 50:** 0.7 and 4.8. Upwards it is 1.8 at 150 and 5.7 at 200. The 1.8 is 2.6 errors from nothing and passes bar 1 as it is written, but it doesn't stand above twice the largest luck of training that still fits the check (2.1), so I wouldn't build on it alone.
- **Among strangers the shelf's rule costs nothing one can see half way between two books:** 0.72 ± 0.46 and 0.55 ± 0.65. By this neither a book for 75 nor one for 150 would be worth its training.
- **A book reaches further to its sides than the model in `training/PLAN.md` says** (the price grows with the distance to the power 1.5). With the plain prices of 4.82 and 5.72 it gives, among strangers, 1.3 for the 100-book at 75, 2.6 for the 50-book there, 2.6 for the 100-book at 150 and 1.3 for the 200-book there. Counted: 0.7, 1.2, 1.8 and 0.6 (errors 0.5 to 0.7). Each is under the model, only the second clearly (2.7 errors). That speaks for few books far apart.
- **At the weak tables the shallower book always wins more,** at every depth counted: at 75 the 50-file (26.0) before the 75-file (24.6) and the 100-file (22.5), at 150 the 100-file (30.3) before the 150-file (26.2) and the 200-file (25.2), at 200 the 100-file (32.7) before the 200-file (27.9). Only 150 against 200 is within two errors. So the turned sign at 200 isn't the bad luck of the one training `o200`.
- **Why? My guess, seen only after the counts:** a book for fewer chips puts all of them in sooner, and weak players pay that off. That the shallower books are simply better practised (as many rounds for a smaller tree) would have to show among strangers too, and there the 50-file is 0.45 ± 0.56 behind the 100-file at 75, and the 100-file 1.27 ± 0.75 behind the 200-file at 150. `long` tested the practice directly, at 200 ("How big is the hole?"): twice as much helps by about 1.8, just under its bar.
- **What follows for the shelf: nothing yet.** At 75 the 50-book would win 3.52 ± 0.53 more at the weak tables than the book the rule asks, and lose 0.45 ± 0.56 among strangers. But these are plain files. At 50 blinds the thinking closed most of the difference at the weak tables (4.2 to 1.0), and against weak players the whole bot has the council. Where the border should lie is a question for the whole bot, with a count of its own.

**A real table: every seat its own stack** (step 4; complete at 11:12 UTC on 30 December, read once; plain files, without the thinking). Every hand each seat gets 20 to 250 blinds, drawn anew ("The sizes" has the list). The shelf with three books (50, 100, 200) against our 100-file alone, in the same chair with the same cards:

| Table | The shelf | The 100-file alone | **The shelf wins more** |
| --- | ---: | ---: | ---: |
| **five strangers, who have a shelf of their own** | +1.05 ± 0.63 | -0.27 ± 0.63 | **+1.31 ± 0.32** |
| **the weak tables** | +21.76 ± 0.60 | +20.98 ± 0.60 | **+0.78 ± 0.31** |
| `formula` | +26.53 ± 0.92 | +26.83 ± 0.93 | -0.30 ± 0.48 |
| `amateur` | +10.53 ± 1.10 | +9.58 ± 1.08 | +0.95 ± 0.57 |
| `learned` | +28.21 ± 1.07 | +26.52 ± 1.10 | +1.70 ± 0.56 |

- **Among strangers three books are clearly better than one:** 4.1 errors from nothing, and far above twice the check's difference (bar 1).
- **At the weak tables they are probably better, and not worse:** 2.5 errors, but 0.78 stays just under twice the check's difference there (0.86), so by bar 1 it isn't clear.
- **Why it is less than at 50 or at 200 blinds:** in 60% of the hands the shelf asks the 100-book as well, so there is nothing to win. At the start of a hand it takes the 50-book in 27% and the 200-book in 13% (worked out from the list of stacks, not counted). With the prices of the uniform tables that would make about 2.1 among strangers and 0.5 at the weak tables. Counted were 1.3 and 0.8.
- **How large it is at another table depends on the stacks people bring.** I made the list up. In 388,662 recorded hands of 2009 (`training/PLAN.md`, part 2) 36% of the players belong to the 50-book, 51% to the 100-book and 13% to the 200-book; on my list it is 27, 60 and 13. So at such tables the shelf should be worth somewhat more than here.
- **The books had uneven practice:** the 50-book more a place than the 100-book, the 200-book less ("What may hide something").
- **With the thinking on this isn't counted.** At 50 blinds the thinking left 3.6 of 4.8 among strangers, at 200 all of it, so about 1 is what I'd expect here. A count of the size used at 50 and 200 couldn't tell that from nothing.

**The check, everybody at 100 blinds** (complete at 04:28 UTC, read once): two trainings of the same recipe, `o100` and `o100b`, differ by 0.10 ± 0.47 among strangers and by 0.43 ± 0.51 at the weak tables (`formula` 0.65 ± 0.80, `amateur` 0.49 ± 0.97 the other way, `learned` 1.14 ± 0.87). **So the luck of a training is no larger than about 1, and every price in bold above is clear by bar 1.** The largest luck that still fits (two errors up: 1.0 among strangers, 1.5 at the weak tables), taken twice, stays under each of them too.

"Before the flop": what the 100-file wins when it asks the file that practised there and plays on by itself (`pre`). At 50 blinds two thirds of the hole are after the flop, where the thinking can help, at 200 a little over half.

**At 200 blinds the weak tables turn the sign.** Against weak players our 100-file wins 32.7 ± 1.0 there, the file that practised at 200 only 27.9 ± 1.0. Two thirds of that comes before the flop. My guess, not shown yet: our file treats 200 as if it were 100, so it puts all of it in with hands that are too weak for that against a good player, and weak players pay it off. **So a mend at 200 that helps among strangers may cost at weak tables**, and each has to be counted at both. A part of it may also be that `o200` is the weaker file ("What may hide something").

**Is the 200-file the weaker one because it practised too little? (complete at 03:06 UTC on 31 December, read once.)** `o200long` had 40 million rounds instead of 20. Same chair, same deals as the count at 200 blinds above, which came out again to the last digit:

| Everybody has 200 | `o200long` minus `o200` | `o200long` minus our 100-file | For comparison, `o200` minus our 100-file |
| --- | ---: | ---: | ---: |
| five strangers | **+1.76 ± 0.72** | +7.48 ± 0.91 | +5.72 ± 0.91 |
| the weak tables | +1.94 ± 0.83 | -2.91 ± 0.96 | -4.85 ± 0.95 |
| `formula` / `amateur` / `learned` | +3.11 ± 1.26 / +2.15 ± 1.61 / +0.56 ± 1.40 | -1.26 ± 1.44 / +2.38 ± 1.83 / -9.84 ± 1.68 | -4.37 ± 1.40 / +0.23 ± 1.79 / -10.40 ± 1.71 |

- **By the rule written before it was trained: not shown, by a hair.** Among strangers it is 2.45 errors ahead of `o200`, and 2.5 were asked. So the price at 200 stays the one of `o200`, and the 7.48 stands beside it.
- **I still believe that more practice helps,** because the weak tables, on other deals, say the same (2.3 errors). But no rule was written for the two together, so that is an opinion and not a result.
- **The turned sign at the weak tables isn't only a matter of practice.** With twice as much the 200-file is still 2.9 ± 1.0 behind our 100-file there, nearly all of it against `learned`.

**With the thinking on** (`results/think-50.txt` and `think-200.txt`; complete at 01:01 and 10:32 UTC on 30 December, each read once):

| Everybody has | Table | Price without | The thinking adds to the file that practised there | It adds to the 100-file | **Price with the thinking** |
| --- | --- | ---: | ---: | ---: | ---: |
| **50 blinds** | five strangers | +4.82 ± 0.42 | +4.17 ± 0.51 | +5.40 ± 0.52 | **+3.58 ± 0.84** |
| | the weak tables | +4.20 ± 0.40 | +1.33 ± 0.32 | +4.57 ± 0.47 | **+0.96 ± 0.69** |
| | `formula` | +0.59 ± 0.61 | -0.47 ± 0.58 | +1.81 ± 0.84 | -1.69 ± 1.19 |
| | `amateur` | +4.08 ± 0.71 | +2.34 ± 0.59 | +5.24 ± 0.79 | +1.18 ± 1.21 |
| | `learned` | +7.94 ± 0.72 | +2.11 ± 0.47 | +6.67 ± 0.81 | +3.38 ± 1.19 |
| **200 blinds** | five strangers | +5.72 ± 0.91 | +12.71 ± 1.32 | +12.67 ± 1.60 | **+5.76 ± 2.27** |
| | the weak tables | -4.85 ± 0.95 | +5.94 ± 1.05 | +3.88 ± 0.85 | **-2.79 ± 1.65** |
| | `formula` | -4.37 ± 1.40 | +1.49 ± 1.04 | +0.83 ± 1.03 | -3.71 ± 2.03 |
| | `amateur` | +0.23 ± 1.79 | +9.28 ± 2.60 | +6.05 ± 1.90 | +3.46 ± 3.68 |
| | `learned` | -10.40 ± 1.71 | +7.04 ± 1.43 | +4.74 ± 1.38 | -8.10 ± 2.62 |

- **The stop rule doesn't hold:** it asks for a price plus two errors under 1. At 50 blinds it is 5.26 among strangers and 2.34 at the weak tables, at 200 blinds 10.30 among strangers. Only at the weak tables with 200 blinds it holds (0.51).
- **At 200 blinds among strangers the thinking closes nothing one can see.** It helps both files a lot and by the same (12.7). The price is clear by bar 1, but only just: 2.54 of its errors, where 2.5 were asked. **How large it is, is known badly: anything from 1 to 10 fits.**
- **At the weak tables with 200 blinds there is no hole to close.** Our 100-file is still ahead by 2.8 there, which can't be told from nothing (1.7 errors). Against `learned` alone it is ahead by 8.1 ± 2.6.
- **At 50 blinds among strangers the hole stays,** 4.3 errors from nothing. The thinking takes back 1.2 of the 4.8, less than I expected. It also stands above twice the luck of training that the check shows (0.10), and above twice the largest luck that still fits the check (1.04): 3.58 against 2.1.
- **At 50 blinds at the weak tables most of it closes.** What is left (0.96) can't be told from nothing, nor from 2.

## A shallower book for weak tables? (asked on 30 December, 12:00 UTC)

**The question.** At 75, 150 and 200 blinds the book for fewer chips won more at the weak tables than the one that fits. At 100 blinds only 100-books were counted. So would `o50` or `o75` beat `o100` there, with everybody on 100?

**Written at 12:23 UTC, before the first hand:**

1. **Plain files.** `o100`, `o75` and `o50` in the same chair with the same cards, everybody with 100 blinds, five weak players of each kind, 2,400 sessions of 300 hands a kind (cards 1,321,421, tuning players as before). Expected error of a difference, the three kinds counted the same: about 0.5. Read once.
2. **The rule.** If the better of the two is less than 2 bb/100 ahead of `o100`, the idea is dead and this page says so in a line. If it is 2 or more ahead, and by 2.5 errors, the same is counted with today's council (`trim-rise-0.02`) over each file, on cards of its own (1,321,422), 800 sessions a kind.
3. **Two things that flatter it:** the better of two is taken, and `o50` and `o75` were practised better a place than `o100`.

**The plain files (12:38 UTC, read once, `results/shallow.txt`): the shallower books are ahead, and nearly all of `o50`'s lead comes from one kind of weak player.** Everybody with 100 blinds, bb/100:

| | `formula` | `amateur` | `learned` | All three |
| --- | ---: | ---: | ---: | ---: |
| **`o50` minus `o100`** | -0.02 ± 0.99 | -0.14 ± 1.16 | **+8.58 ± 1.16** | **+2.81 ± 0.64** |
| **`o75` minus `o100`** | +1.60 ± 0.86 | +1.59 ± 1.01 | +3.65 ± 0.99 | **+2.28 ± 0.55** |

Both are above the 2 that were asked, by more than 2.5 errors. So the council is asked too.

**Changed at 12:53 UTC, before the first hand with the council:** a session with a council takes 11 core seconds, where the plain file takes a twentieth of one. Three councils with 800 sessions a kind would take nearly seven hours. So it is `o50` against `o100` alone (a real book for 50 is what the trainings are to make, nobody plans one for 75), with 400 sessions a kind. Expected error: 1.5. **That is a look and no proof:** a lead of 2 or more there means that the real files are worth asking, a lead under 2 that the council has eaten it. Its cards are 1,321,422, and its first half is also the row "everybody 100" of the next section. Beside it, for the price of being wrong about the table: the same three plain files among five strangers with 100 blinds, 6,000 sessions, cards 1,321,427.

**What a shallower book costs among strangers (12:58 UTC, read once, `results/shallow.txt`).** Everybody with 100 blinds: `o50` minus `o100` **-3.26 ± 0.69**, `o75` minus `o100` **-0.19 ± 0.56**. So the 50-book is only good for a table that is surely weak, while the 75-book seems to cost nothing even if we are wrong about the table.

**Changed at 12:59 UTC because of that figure:** `o75` gets the council too, beside the other two. The count had run for a minute and was begun again from its first hand; nobody has looked at that minute.

**With today's council (16:36 UTC, read once, `results/shallow.txt`): the lead is gone, so the idea is dead.** 400 sessions a kind, everybody with 100 blinds, bb/100:

| | `formula` | `amateur` | `learned` | All three |
| --- | ---: | ---: | ---: | ---: |
| The council over `o100` | +79.17 ± 3.15 | +32.53 ± 3.25 | +61.30 ± 3.22 | **+57.67 ± 1.85** |
| **over `o50` minus over `o100`** | -6.73 ± 2.91 | -4.84 ± 2.87 | +7.37 ± 2.94 | **-1.40 ± 1.68** |
| **over `o75` minus over `o100`** | -5.11 ± 2.83 | -0.65 ± 2.88 | +2.83 ± 2.83 | **-0.98 ± 1.64** |

- By the rule of 12:53 a lead under 2 means that the council has eaten it. Here there is no lead at all. No real files are asked, and no rule for a surely weak table is needed.
- **What the look can't exclude:** a true lead of 2 lies 2.0 errors above the figure for `o50` and 1.8 above the one for `o75`. A lead of 2.8, as without the council, lies 2.5 above.
- **`learned` is still the one kind that likes the 50-book** (+7.4 ± 2.9), and the other two pay for it. Which kind real weak people are like isn't known.
- **It takes something from what is said above, "At the weak tables the shallower book always wins more":** that is so for plain files. Our best bot has the council, and at 100 blinds the council finds that money with the 100-book too. At other depths this wasn't counted.

## How much to bring to the table? (asked on 30 December, 11:52 UTC)

**The answer (31 December, 01:20 UTC): 200 blinds to a table full of weak players, 100 or 200 where strangers sit, never 50.** Today's council over the lab file, without the thinking, bb/100 more than with 100 blinds:

| | Five weak players | Two weak ones, three strangers | Both, which is the bar's row |
| --- | ---: | ---: | ---: |
| **200, only ours changes** | **+16.05 ± 2.29** | +2.29 ± 1.10 | **+9.17 ± 1.27** |
| **200, everybody has the same** | **+31.23 ± 3.49** | +2.25 ± 2.63 | **+16.74 ± 2.18** |
| 50, only ours changes | -16.64 ± 1.95 | -5.96 ± 1.38 | -11.30 ± 1.19 |
| 50, everybody has the same | -14.44 ± 2.06 | -4.90 ± 1.76 | -9.67 ± 1.35 |

- **Both rows pass the bar** (4 bb/100 and 2.5 errors), by 7.2 and 7.7 errors. By the plan that is worth a word to the owner. **The five weak players carry both.** Where only two of five are weak, neither table passes alone.
- **More won, and more risked.** A session of 300 hands wins 262 blinds and swings by 335 when all five weak ones and we have 200; with 100 it wins 169 and swings by 194. Beside three strangers it is 41 and 250 instead of 35 and 164. What is won per blind of swing is about the same with 200 as with 100 when only our stack changes (1.04 and 1.00 at five weak players, 0.23 and 0.22 beside strangers), and less when everybody has 200 (0.78 and 0.87; 0.17 and 0.21). So 200 is for whoever has the money behind them. (Worked out after the counts, from their figures.)
- **A bot that is told it sits alone** wins 9.20 ± 1.53 more with 200 at the table with strangers, where today's gets 2.29.
- **The account's price can stay at 0.19 by the rule, but at 200 it has no room:** a cheat's best strike is worth 0.17 ± 0.04 blinds a hand there, 0.09 ± 0.03 at 100.
- **Real people:** in 1.9 million recorded hands loose players go on paying when they are deep and lose about twice as much per hand. So the direction isn't only a trick of our weak players.
- $0. The details follow, in the order in which they were written and counted.

**The question.** The plain file wins more at weak tables the more chips there are: 22.5, 30.3 and 32.7 bb/100 with 75, 150 and 200 blinds. Is that so for our best bot too, whose council does most of the winning there? And what if only *we* bring 50 or 200, while the others have what they have?

**The plan, written at 12:53 UTC, before the first counted hand:**

1. **Who plays.** Today's council (`trim-rise-0.02`) over the lab file `o100`, the plain file beside it, both in the same chair on the same cards. In the table that a real one looks like most (two weak players of one kind, three strangers, everybody with their own stack) also the form that is told it sits alone.
2. **Four tables, each with 50, 100 and 200 blinds,** 200 sessions of 300 hands a kind of weak player and depth, the same cards and players for all three depths:

| | Five weak players of a kind | Two weak ones, three strangers |
| --- | --- | --- |
| **Only our own stack changes;** the others' are drawn for each hand as in "A real table" (20 to 250) | `five-own`, cards 1,321,425 | `two-own`, cards 1,321,423, with the told form |
| **Everybody has the same** | `five-all`, cards 1,321,422 | `two-all`, cards 1,321,424 |

3. **What is read:** what the council wins with 200 and with 50 blinds more than with 100, in bb/100, each kind and each table counted the same. Two figures a depth: our own stack (the upper row), everybody's (the lower row). Expected error of each: 1.6. Each table is read once, when it is complete.
4. **The bar:** 4 bb/100 or more over 100 blinds and at least 2.5 errors, in either row, is worth a word to the owner. Four comparisons have a chance of about one in forty to pass by luck.
5. **Also said:** how far a session swings at each depth (more chips are more luck), the plain file's own figure, and what being told is worth at each depth.
6. **The cheat's strike.** Somebody acts weak until the council's gate opens, then strikes, among four strangers, everybody with 50, 100 or 200 blinds: what `trap6`, `trap-all` and `fcpa6` win more from the open council than from the plain file on the same deals, in blinds a hand (20 sessions of 300 deals a depth; cards 1,321,431 and 1,321,432). The account asks 0.19 blinds for an open hand at any stack. **If the worst strike at 200 is above 0.19, or above the one at 100 by two errors, the price has to follow the stack.** The guess was twice as much.

**The first of the four tables (complete at 18:19 UTC, read once, `results/bring.txt`): against five weak players our best bot wins far more with 200 in front of it.** Only our own stack changes; the others have 20 to 250, drawn for each hand. bb/100, 200 sessions a kind and depth:

| We bring | `formula` | `amateur` | `learned` | All three | A session of 300 hands swings by |
| --- | ---: | ---: | ---: | ---: | ---: |
| 100, the council | +73.88 ± 3.92 | +41.86 ± 4.39 | +62.78 ± 4.31 | **+59.51 ± 2.43** | 179 blinds |
| **200 minus 100, the council** | +8.01 ± 3.81 | +19.82 ± 4.19 | +20.31 ± 3.92 | **+16.05 ± 2.29** | 218 with 200 |
| **50 minus 100, the council** | -16.46 ± 3.16 | -13.89 ± 3.42 | -19.56 ± 3.54 | **-16.64 ± 1.95** | 123 with 50 |
| 200 minus 100, the plain file | +1.09 ± 1.05 | +3.73 ± 1.60 | +4.17 ± 1.85 | +3.00 ± 0.89 | |
| 50 minus 100, the plain file | -1.81 ± 1.56 | -5.82 ± 1.88 | -11.26 ± 2.01 | -6.29 ± 1.05 | |

- The council does it, not the file: what it adds grows from 26 with 50 to 37 with 100 and 50 with 200.
- This is half of the figure the bar asks for. The other half is the table with strangers.
- **Why I didn't trust the size at first** (answered below, "What the recorded hands say"). Looked up in the code after this count: none of our weak players looks at how much is still behind when it answers a bet. `formula` and `amateur` go by their hand and the price of the call, and `learned` has its answers from hands replayed at 100 blinds. So with more chips they go on paying where real people may get careful. Of the council's own four kinds of model only `D` is told how deep the stacks are.

**A check beside it: do real loose players go on paying when there is more behind?** Written at 18:23 UTC, before any figure. $0, recorded hands with six players (July 2009, five sites, the public archive and the reader of `../council/big_bets/`), only sums leave the program, and nobody's name or hash.

- **Who:** people who put money in of their own will before the flop in 35% or more of their *other* hands, with 60 hands or more. Beside them, as a ruler, those under 25%.
- **The figure (one, read once):** after the flop somebody bets into them. How often do they stay in, when they play for 141 blinds or more (own stack or the deepest of the others still in, whichever is less) and when they play for 71 to 122? Compared only within the same street, the same pot before the bet (under 10, 10 to 20, 20 to 40, 40 to 80 blinds) and the same price (the bet up to 0.6, up to 1, up to 1.5, above 1.5 pots), each cell weighed by the smaller of its two numbers of cases. Two of our three kinds of weak player answer by the price alone, so for them the difference is about nothing.
- **The rule:** if real loose people stay in less often when they are deep, by 3 in 100 or more and by 2.5 errors (errors by person), the +16 is too high and this page says so. If the difference is within 3 in 100 of nothing with an error of 1 in 100 or less, this reason for doubt is gone.
- **Beside it:** what these people lose per 100 hands at both depths, the same person compared with themselves. I expect it to be too noisy to decide anything.
- **What it can't see:** who gets deep in 2009 has often just won, so may be the better one of the loose players. Comparing each person with themselves helps only in the second figure, so the first is also given that way.

**What the recorded hands say (18:38 UTC, read once, `programs/real.py`, `results/real.txt`): yes, real loose people go on paying, and with twice the chips they lose about twice as much.** 1,924,083 hands could be followed, five times what I had reckoned with.

| | Playing for 71 to 122 blinds | For 141 or more | The difference |
| --- | ---: | ---: | ---: |
| **How often loose people stay in,** same street, pot and price | 50.8 in 100 (118,912 answers) | (27,567 answers) | **-1.4 ± 0.4** |
| The same, tight people | 41.6 in 100 | | -2.5 ± 0.3 |
| **What loose people win, bb/100** | -33.9 ± 4.6 (103,710 hands) | -66.1 ± 7.4 (43,987 hands) | **-32 ± 9** |
| The same, tight people | +1.4 ± 0.8 | +3.6 ± 1.5 | +2 ± 2 |

- **By the rule this reason for doubt is gone:** the difference is within 3 in 100, with an error under 1. They do get a little more careful, more so in big pots: 5.0 in 100 less in pots of 40 to 80 blinds, on 1,748 answers.
- **The money says the same, and more clearly than I expected.** It comes from the 461 tables (one site) whose records tell for every hand who won what.
- **One figure in the file is not to be used:** the same person compared with themselves loses 60 ± 11 more when deep. That flatters. Whoever gets deep has just won, and only people who got there are in that comparison. The table above adds up all hands, where this can't happen.
- **What stays open:** pots over 80 blinds before the bet aren't in the first figure, and it is 2009.
- On the way, before any figure was seen, two faults of my reader were found by comparing pots with what was paid out: a bet that nobody called was counted as won at one site, and it was taken back from the wrong player. Both are mended; now rake is 1.5% of the pots and 0.1% of the hands are odd.

**The second table, and the bar for our own stack (complete at 21:28 UTC, read once): the bar is passed, but the five weak players carry it.** Two weak players of one kind and three strangers, everybody else with their own 20 to 250. bb/100, 200 sessions a kind and depth:

| We bring | The plain file | Today's council | The council told that it sits alone |
| --- | ---: | ---: | ---: |
| 100 | +10.94 ± 2.20 | +11.88 ± 2.18 | +21.82 ± 2.26 |
| **200 minus 100** | +1.87 ± 1.04 | **+2.29 ± 1.10** | **+9.20 ± 1.53** |
| `formula` / `amateur` / `learned` | +2.5 / +1.7 / +1.5 | +2.5 / +2.4 / +2.0 (each ± 1.9) | +7.4 / +9.7 / +10.5 (each ± 2.7) |
| **50 minus 100** | -5.54 ± 1.35 | **-5.96 ± 1.38** | -7.92 ± 1.58 |
| A session of 300 hands swings by, with 50 / 100 / 200 | 121 / 161 / 180 blinds | 121 / 160 / 182 | 119 / 166 / 193 |

**The upper row, both tables counted the same: 200 instead of 100 wins today's council 9.17 ± 1.27 more (7.2 errors, 4 asked), 50 instead of 100 costs it 11.30 ± 1.19.** By the rule written before the count this is worth a word to the owner. What has to be said with it:

- **The two tables say different things.** +16.05 against five weak players, +2.29 ± 1.10 where only two of the five are weak. The second alone would not pass: it is under 4, and it is 2.1 of its errors. The average holds only for somebody who sits at both kinds of table equally often.
- **Why so little at the second:** today's council hardly speaks there. It adds 0.95 ± 0.31 to the plain file with 100 and 1.36 ± 0.41 with 200, because three strangers might be ours and make every open hand dear for it. So it has little that more chips could make bigger.
- **Told that it sits alone, more chips are worth a lot there too:** +9.20 ± 1.53, at all three kinds. Being told is worth 8.0 ± 0.8 with 50, 9.9 ± 1.2 with 100 and 16.9 ± 1.6 with 200. The told form stands beside the bar, not in it (point 1 of the plan), and it is not our best bot: its exam is being played elsewhere, with other words than the ones here.
- **Never less than 100.** 50 costs the file and today's council at both tables, and the told one at the second (it didn't sit at the first), each by 4 to 9 errors.

**What a cheat's strike is worth (complete at 22:32 UTC, read once): by the rule the price doesn't have to follow the stack, but it was close, and the guess of twice as much is what the count shows.** What the attacker wins more from the open council than from the plain file on the same deals, in blinds a hand, among four strangers, everybody with the same, 20 sessions a depth:

| Everybody has | `trap6` | `trap-all` | `fcpa6` | The worst | With two errors on top |
| --- | ---: | ---: | ---: | ---: | ---: |
| 50 | +0.002 ± 0.023 | -0.108 ± 0.038 | -0.062 ± 0.018 | +0.00 | 0.05 |
| 100 | +0.086 ± 0.026 | -0.072 ± 0.045 | -0.026 ± 0.029 | +0.09 | 0.14 |
| **200** | **+0.171 ± 0.044** | +0.091 ± 0.075 | +0.041 ± 0.042 | **+0.17** | **0.26** |
| 200 minus 100 | +0.085 ± 0.049 | +0.163 ± 0.066 | +0.067 ± 0.047 | | |

- **The rule, both halves:** the worst strike at 200 is 0.171, under the 0.19 the account asks; and it is above the worst at 100 by 1.7 errors, where two were asked. Neither half says that the price has to follow.
- **That is no proof that 0.19 is enough at 200.** With 20 sessions the true figure may be anything up to about 0.26. At 100 the same line ends at 0.14, under the price. So at 100 the price has room and at 200 it may have none. All three attackers win more at 200 than at 100, `trap-all` by 2.5 of its errors.
- **At 50 a strike is worth nothing,** so there the price is far too dear rather than too cheap.
- **What I would do, for whoever seats the bot with 200:** ask twice the price there (0.38), or count this line again on fresh cards with four times the sessions before 0.19 is trusted. What the double price costs at weak tables isn't counted. I don't make this count longer because of what it says.
- The strikes are those of three attackers that exist already, against the untold council. A cheat made for 200 blinds could do more.

**The third table (complete at 23:41 UTC, read once): where all five weak players have 200 as well, 200 is worth twice as much again.** Everybody has the same. bb/100, 200 sessions a kind and depth:

| Everybody has | `formula` | `amateur` | `learned` | All three | A session of 300 hands swings by |
| --- | ---: | ---: | ---: | ---: | ---: |
| 100, the council | +79.03 ± 4.66 | +28.90 ± 4.82 | +60.58 ± 4.22 | **+56.17 ± 2.64** | 194 blinds |
| **200 minus 100, the council** | +39.04 ± 6.10 | +9.91 ± 5.77 | +44.74 ± 6.24 | **+31.23 ± 3.49** | 335 with 200 |
| **50 minus 100, the council** | -17.14 ± 3.77 | -5.52 ± 3.42 | -20.68 ± 3.50 | **-14.44 ± 2.06** | 129 with 50 |
| 200 minus 100, the plain file | +1.01 ± 2.54 | -1.97 ± 3.07 | +16.21 ± 3.07 | +5.08 ± 1.68 | 251 with 200 |
| 50 minus 100, the plain file | -0.20 ± 2.10 | -0.28 ± 2.24 | -11.79 ± 2.47 | -4.09 ± 1.31 | 117 with 50 |

- Again the council does it: it adds 24.7 with 50, 35.0 with 100 and 61.2 with 200.
- **`amateur` alone is no proof** (+9.91 ± 5.77, 1.7 errors). The other two carry it.
- It is half of the lower row. The other half is the next table.
- The errors are larger than the plan reckoned with (3.5 here, 1.6 for a row expected), because a session with 200 swings by 335 blinds.

**The fourth table, and the bar for everybody's stack (complete at 01:20 UTC on 31 December, read once): beside three strangers 200 brings nothing that can be shown.** Everybody has the same. bb/100, 200 sessions a kind and depth:

| Everybody has | `formula` | `amateur` | `learned` | All three | A session of 300 hands swings by |
| --- | ---: | ---: | ---: | ---: | ---: |
| 100, the council | +15.23 ± 3.67 | +5.72 ± 3.84 | +13.67 ± 4.07 | **+11.54 ± 2.23** | 164 blinds |
| **200 minus 100, the council** | +2.47 ± 4.31 | +3.54 ± 4.55 | +0.74 ± 4.79 | **+2.25 ± 2.63** | 250 with 200 |
| **50 minus 100, the council** | -3.33 ± 2.98 | -2.11 ± 3.05 | -9.27 ± 3.13 | **-4.90 ± 1.76** | 111 with 50 |
| 200 minus 100, the plain file | +0.64 ± 4.04 | +2.19 ± 4.35 | +0.50 ± 4.62 | +1.11 ± 2.51 | 244 with 200 |
| 50 minus 100, the plain file | -1.51 ± 2.97 | -1.93 ± 2.94 | -8.45 ± 3.13 | -3.96 ± 1.74 | 111 with 50 |

- **The lower row, both tables counted the same:** 200 instead of 100 wins today's council 16.74 ± 2.18 more, 50 costs it 9.67 ± 1.35. It passes, and as in the upper row the five weak players do it.
- The council is as quiet here as at the second table: it adds 0.1 ± 0.2 with 50, 1.0 ± 0.4 with 100 and 2.2 ± 0.7 with 200.
- The strangers here have practised at the depth that is played, our file hasn't. At 200 that costs us something (5.8 ± 2.3 at a table of strangers only, "How big is the hole?"), and it is inside these figures.

**What may hide something:**

- The lab file stands for `five`, and it knows 100 blinds only. With 200 in front of it, it plays as if they were 100 in its book.
- The council plays without the thinking. The thinking closed about a quarter of the hole at 50 among strangers and none at 200.
- The weak players were made for about 100 blinds. How real weak people play with 200 in front of them decides more than any count here (a check of it stands above).
- No rake, and nobody leaves the table or buys more chips when we sit down with 200.
- The 100-blind side of `five-all` had been seen already: it is the first half of the 400 sessions of "A shallower book" (same cards, same bots), read at 16:36 UTC. The 200 and the 50 side hadn't been.
- Everybody gets their stack anew for every hand, so nobody plays long with what they have won.

## The mends (step 5), written at 01:10 UTC on 30 December, before any counted hand of theirs

At 50 blinds the price with the thinking on is over 1 bb/100 among strangers, so a mend is due (bar 3). Where can it come from?

- **Before the flop** the 100-file loses 1.59 of the 4.82 among strangers and 1.17 of the 4.20 at the weak tables. There the thinking never speaks.
- **After the flop** the thinking should know better, because it counts the real chips. But `known=0.01` forbids it every move that the *100-blind* file makes less than one time in a hundred. In a pot of 20 with 40 behind, all in is four and a half pots for a file that believes in 100, and two pots in truth. What is rare in the file says little about what is bad at 50. **So the word that protects our best bot at 100 may hold it down everywhere else.**

| Mend | What it is | What it costs |
| --- | --- | --- |
| **`free`** | The thinking without `known=0.01` away from 100 blinds | Nothing: a word |
| **`loan`** | Before the flop a file answers that practised at this depth; from the flop on our file, with the thinking on it (`over:...@borrow:o100\|o50&when=pre`, new). Of the lender only the play before the flop is needed, a few megabytes | $0: the lab's small files are such lenders, trained in 1 to 2 hours on 4 cores |
| **`both`** | The two together | $0 |
| **A whole file for each depth** (`depth:50+100+200@...`) | The nearest one answers | At the size of `five`: under $5 at 50 blinds, about $7 at 200. It closes the lab's price by definition, because that is what the price is measured against |

**The count.** At 50 blinds, on the same deals as the thinking's count there (1,320,755 among strangers, 240 numbers; 1,320,757 at the weak tables, 150 numbers of each kind). `free` is one more arm over `o100`; `loan` and `both` stand on `o100` with `o50`'s play before the flop, whose price without the thinking is counted already (`pre`). The same deals, so that each is held against today's thinking and against the 50-file with the least noise; none of the three was picked by what happened on them. The repeat on fresh deals is the count on the real file (`real/README.md`, cards 1,320,759 to 764).

**The rule.** A mend works in the lab if it takes at least 2.5 of its errors off today's price among strangers and doesn't add 2 errors at the weak tables. What is left of the price is reported beside it. The same words are then tried at 200 blinds.

**What they bring at 50 blinds** (`results/mend-50.txt`; `free` complete at 04:12 UTC, `loan` and `both` at 06:55, each read once):

| Mend | Table | It wins more than today's thinking | What it leaves of the price |
| --- | --- | ---: | ---: |
| today | five strangers | | +3.58 ± 0.78 |
| | the weak tables | | +0.96 ± 0.63 |
| **`free`** | five strangers | **-0.04 ± 0.68** | +3.62 ± 0.93 |
| | the weak tables | **+1.49 ± 0.49** | -0.53 ± 0.72 |
| | `formula` / `amateur` / `learned` | +2.29 ± 0.91 / -0.75 ± 0.90 / +2.93 ± 0.75 | -3.98 ± 1.23 / +1.93 ± 1.28 / +0.45 ± 1.21 |
| **`loan`** | five strangers | **+1.64 ± 0.71** | +1.94 ± 0.78 |
| | the weak tables | **+0.50 ± 0.54** | +0.45 ± 0.61 |
| | `formula` / `amateur` / `learned` | -1.26 ± 1.00 / +0.74 ± 0.92 / +2.02 ± 0.91 | -0.43 ± 0.99 / +0.44 ± 1.19 / +1.36 ± 0.97 |
| **`both`** | five strangers | **+0.50 ± 0.74** | +3.08 ± 0.77 |
| | the weak tables | **+2.02 ± 0.65** | -1.06 ± 0.68 |
| | `formula` / `amateur` / `learned` | +1.71 ± 1.31 / -0.02 ± 1.03 / +4.37 ± 1.04 | -3.40 ± 1.19 / +1.20 ± 1.23 / -0.99 ± 1.10 |

- **By the rule none of the three is a mend.** `loan` comes closest: 2.3 of its errors off the price among strangers, and 2.5 were asked. It isn't called one, and the bar isn't moved.
- **What `loan` takes off, 1.64, is what the play before the flop cost without the thinking (1.59).** So the two figures agree, and what is left (1.94 ± 0.78) is the play after the flop, which the thinking alone doesn't put right.
- **`both` doesn't add up among strangers:** `free` on top of `loan` takes 1.14 ± 0.58 away again. Two errors, one comparison of several: it may be luck, but it is no reason to try `free` further for this hole. At the weak tables the two do add up (1.49 and 0.50 against 2.02).
- **What is left as the answer is the whole book for a depth,** which closes the lab's price by definition, and which the shelf now lets the bot use.

- **By the rule `free` is no mend: among strangers it takes nothing off the price.** My idea above, that `known=0.01` holds the thinking down away from 100 blinds, doesn't show there. A gain of up to about 1.3 would still fit the figure, a gain of 3.6 wouldn't.
- **At the weak tables it wins 1.5 more,** three errors from nothing. That may have nothing to do with the depth: nobody has counted here what the word costs at the same tables with 100 blinds. It is a hint for the thinking's words in general, not a mend for this hole.

**What this can't show.** `o50` and `o100` had the same practice. For the real file `five`, a lender from the lab is a far weaker player before the flop than `five` is at 100 blinds, so what the loan brings there must be counted on the real file, which isn't here.

## One set of notes, many books (asked on 30 December, 05:05 UTC; built at 06:38)

**The whole bot can now take a shelf of files in the place of one file.** The council keeps one set of notes, accounts and models of every player over all hands: what it learned about somebody at 100 blinds counts when they come back with 50. Only the question "what would our file do here, and what would each kind do here" goes to the book of that hand. It is off unless it is named, and nothing plays it yet.

```text
both:council:shelf:LIST?kinds=GTDR&notes=on&...|over:streets=...&known=0.01@shelf:LIST
```

`LIST` is a small text file with one book a line, in any order. `{here}` is the folder it lies in. A mend stands beside its own book, and a book may have none:

```text
# our books
blueprint:{here}/fifty.bps?tables={here}/k200&read=never-all-in+near-all-in+tiny-first&map=1
patched:blueprint:{here}/five.bps?tables={here}/k200&read=never-all-in+near-all-in+tiny-first&map=1|{here}/big-raises.patch?from=1.6
```

For how many blinds and players a book is stands in the file itself, so the list can't say it wrongly. Also `shelf:LIST` (the books alone), `over:WORDS@shelf:LIST` (with the thinking) and `council:shelf:LIST?...` work. **How it is built:** the choice stands below everything, as you guessed. The shelf looks like one file to the council, whose code didn't change (`engine/crates/search/src/depth.rs` and `shelf.rs`); above it only the names learned the new word. The thinking has one searcher for each book.

### Which book a hand gets

**First the number of players, then the depth.**

1. **Players:** the books for as many as were dealt in. If there is none, those for the least number above it, and if there is none above either, those for the largest table. So on a shelf with books for six and for two, tables of five, four and three ask a six-player book, and a table of two asks its own. **The folding doll on an empty chair (pull request 463) works with it since the two were joined:** the table is shown to the whole bot with as many chairs as the nearest of the books has. Four players at a shelf with books for five and six get one doll and the book for five (`search/tests/empty_chairs.rs`, `a_shelf_gets_as_many_chairs_as_its_book_has`).
2. **Depth:** the nearest by ratio to what the player to act plays for: their own stack at the start of the hand, or the deepest of the others still in if that is less. Between 50 and 100 the border is 71, between 100 and 200 it is 141.

**It isn't fixed at the start of a hand, which is another way than you wrote.** The question is asked anew at every decision, and for the player who is to act there, not only for us. With equal stacks that is the same book from the first card to the last. With different stacks a player with 50 is judged by the book for 50 and one with 200 by the book for 200 in the same hand, and when the last other deep stack folds, the rest of the hand goes to a shallower book.

**What the rule costs:**

- **At the depths of the books: nothing** (the proof below).
- **Between them:** a table at 75 or at 150 blinds is played by a book that is a third off. Without the thinking that costs 0.72 ± 0.46 and 0.55 ± 0.65 bb/100 among strangers, 2.06 ± 0.45 and 1.03 ± 0.71 at the weak tables ("Between the books: 75 and 150 blinds").
- **With another stack at every seat:** the count `mix` seats exactly this rule against the 100-file. Without the thinking three books win 1.31 ± 0.32 bb/100 more than the 100-file among strangers there and 0.78 ± 0.31 at the weak tables ("A real table"). That is what this rule wins, not what a perfect one would.
- **A change of book in the middle of a hand:** the thinking reads the whole hand by the book it now asks, so it takes our own earlier moves for that book's. The council asks each move's own book. That happened in 7 of 299 hands with every seat's stack drawn as in `mix` (2%). What it costs isn't measured by itself. The figure of `mix` holds it only for plain files.

### The proof

By the names of the exam, council and thinking on (`programs/shelf.sh`, `engine/crates/search/examples/shelf_look.rs`), practice cards. Compared: every move of ours, all chances it was drawn from, whose word it was, and all notes about all five others after every hand, to the last digit.

| The shelf | Against | At | Hands | Our moves | Of them the council's | Hands that differ |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| One book, `o100` | the plain file `o100` | 100 blinds | 300 | 424 | 49 | **0** |
| | | each seat its own: 50, 100 or 200 | 200 | 286 | 25 | **0** |
| Two books, `o50` and `o100` | `o50` | 50 blinds | 150 | 212 | 25 | **0** |
| | `o100` | 100 blinds | 150 | 215 | 21 | **0** |
| Three books, `o50`, `o100`, `o200` | `o50` | 50 blinds | 100 | 148 | 19 | **0** |
| | `o200` | 200 blinds | 100 | 137 | 10 | **0** |
| **Together** | | | **1,000** | **1,422** | **149** | **0** |

**Played once more after the third answer in the notes and the doll came in from main (pull request 463; 07:31 UTC):** the same 1,000 hands, all rows, 0 differ, and in every row as many moves, and as many of them the council's, as before. The table and `results/shelf/` are from this second time.

**The notes are one set** (`engine/crates/search/tests/shelf.rs`, in every pull request, with small files made by a formula):

- **Whichever book is asked, the notes are the same.** Shelves with two and three copies of one book, sessions in which every hand has other stacks and at least two books are asked: after every hand all notes are those of the plain file, to the last digit.
- **Two books that differ play and learn as one file that knows by itself how deep the table is.** That file is written without the shelf's rule.
- **What was learned at one table counts at the other.** After 40 hands with 100 blinds each and one with 50, what it knows about every player is what it knew before plus what that hand alone would have taught it, model by model, and the other way round as well.
- **By their names,** on two small files that the test trains itself, one with a mend: each table is played as by its plain file, the mend speaks only where it belongs, and wrong lists are refused with the reason (nightly, because it needs card groups).

**Ready for main (30 December, 09:55 UTC).** The branch stood on main as it was after pull request 464. **Joined with 465 at 10:36 UTC,** which touches the council's code but nothing of the shelf's: no conflict, everything compiles, and the shelf's and the doll's tests pass again (10 of 10); the proof wasn't played again for it. On the code joined with 464:

- The tests of every Rust crate pass, none fails, and all programs and examples compile. The shelf's and the doll's own tests also ran with the ones that are otherwise nightly (10 of 10).
- The Python module was built anew, and with it the tests of the agents' list, of the module and of the exam (`tools/exam/tests`) pass.
- The 1,000 hands of the proof: 0 differ.
- **Not run here:** the other nightly tests, and the rest of the Python tests; of the app's Python only one line of a test is changed on this branch. GitHub's checks run those when somebody opens the pull request.
- **Nothing changes for a bot without a shelf and without `stranger=`.** With `stranger=` two things do, both told in "The third answer and a shelf": a guess (`stranger=`) that is lost at a table it wasn't made for no longer speaks, and the outside bot's file is asked as a guess only at its own table. At exactly 100 blinds with six players both are as before.

### Memory and time

| | Its own memory | Files, mapped | Opening | Seconds a hand (one thread, beside other work) |
| --- | ---: | ---: | ---: | ---: |
| The whole bot on `o50` | 0.5 GB | 0.8 GB | 3 s | 0.4 |
| On `o100` | 1.0 GB | 2.7 GB | 9 s | 0.45 |
| On a shelf with one book, `o100` | 1.1 GB | 2.7 GB | 9 s | 0.45 |
| On a shelf with `o50` and `o100` | 1.4 GB | 3.5 GB | 12 s | 0.35 |
| On a shelf with all three | 3.6 GB | 9.7 GB | 36 s | 0.3 |

- **A hand takes no longer than with one file.** The choice costs nothing that can be measured.
- **The own memory is the map of each book's tree. It grows with the depth, not with the size of the file.** The files themselves are mapped: the machine keeps as much of them as it has room for, and of 9.7 GB these hands touched 0.3.
- **Three real books on a machine with 15 GB: they fit, once.** Real books of 50 and 200 don't exist yet, but the tree of `five` can be built without its numbers (`engine/crates/blueprint/examples/tree_memory.rs`, `results/shelf/tree-memory.txt`). For `o100` that program says 0.84 GB, and with 0.14 GB of card tables that is what the whole bot takes, so it can be believed:

| `five`'s tree at | Numbers in the file at 200 card groups | The map takes | While it is built |
| ---: | ---: | ---: | ---: |
| 50 blinds | 1.78 billion | 0.4 GB | 0.6 GB |
| 100 blinds | 5.50 billion (as counted when it was trained) | 1.3 GB | 2.0 GB |
| 200 blinds | 13.87 billion | 4.0 GB | 5.3 GB |

- **So the whole bot on three real books takes about 6.3 GB of its own:** 5.7 GB of maps, 0.4 GB of card tables and 0.2 GB of the rest. With three small files of 0.75 GB each, mapped, about 9 GB if every page were touched. One such program with four threads fits into 15 GB, two don't. **The book for 200 blinds takes most of it.**
- **For a training at 200 blinds** the same count says 13.87 billion numbers, 2.5 times `five`'s. It takes the place of my estimate of 13.5 below.

### What doesn't work on it, and what it needs before an exam

- **`hands=` (the council tells the thinking what the others hold) and `second=` are refused on a shelf,** with the reason. Neither is in today's best bot.
- **A mend answers only where everybody has exactly 100 blinds** (`search/src/patch.rs`), whatever book it stands beside. For a book of 50 or 200 one would have to be made, and the code be told its depth.
- **The two-player book is allowed on the list, but no such file for 100 blinds exists,** so nobody has played one. What the council's models of weak players say at a table of two nobody has checked: they were made for six.
- **An exam's configuration can't write the list yet.** It names single files that every machine fetches. Somebody has to put the list beside them on each machine. I left that open, because nothing in the running exam may change. `shelf:` is no option of the council, so no exam's names can hold it by accident (`tools/exam/tests/test_fourth.py` passes).
- **The council's accounts are one set as well, as you asked.** What it spent at one depth is spent at the other.

## The third answer and a shelf (asked on 30 December, 06:40 UTC)

**The question.** `stranger=FILE@CARDS` (`../council/strong_stranger/README.md`, `claude/search-road-1`; pull request 463) puts a strong file into the notes as a third answer beside "weak" and "one of us". That file is a book for 100 blinds. What do the notes make of it when the bot plays from a shelf and everybody has 50?

**From the code** (read on the head of 463, before anything was changed):

- **A guess can't make anybody weaker.** The notes take the best of our file and the guesses, so somebody is called weak at most as often as without them, at any depth.
- **Where a file is lost it "calls" with every hand.** As a guess that explains every caller perfectly, so a weak one could hide behind it; and it gives a fold or a raise the least a hand can get (one in a thousand), which a strong stranger would carry with him for the rest of the evening. So it is wrong in both directions.
- **The outside bot's file stops the program** as soon as two players have different stacks: its reader takes only six equal ones. So a bot with it as a guess can't sit down at a real table.
- **A bot on a shelf wouldn't open at all beside the folding doll of 463** (`search::chairs`), because the doll looks for one file in the name.

**What is changed** (the two are joined on this branch): a guess that is lost at a table it wasn't made for is no guess there. Our own file answers in its place, the book of that hand, so that hand speaks neither for him nor against him beside us (`council/src/strange.rs`). The outside bot's file is asked at its own table alone. At exactly 100 blinds nothing is touched, because the third answer was measured there. The doll reads a shelf, and gives a table as many chairs as the nearest of its books has.

**A look at the notes alone** (`programs/guess.sh`, `exam/examples/guess_look.rs`; the lab files, a shelf with `o50` and `o100`, the guess `s100`, practice cards 1,320,780, 16 evenings of 300 hands a row; written at 07:05 UTC, after two evenings that only tried the program). One council keeps notes on five strangers (`s50` and `s100`, by the depth) or five weak ones, everybody with 50, then every seat with 50 or 100. The same hands are read without the guess, with it as it was, with it where it knows its way (the change), with it at 100 blinds alone, and with a book of the stranger for each depth. **What it decides:** whether the guess may speak at other depths at all while it isn't lost. It may if the notes call weak players weak in at most 2 points fewer of the hands than without it, which is what the third answer's own page allows; else it is asked at its own table alone.

**What came out** (07:43 UTC, read once; `results/guess.txt`). Share of the hands before which the notes call a player surely weak:

| | Strangers | Weak ones, mean | `formula` / `amateur` / `learned` | The guess is lost at |
| --- | ---: | ---: | ---: | ---: |
| **Everybody 50**, no guess | 0.4 ± 0.2% | 90.7% | 92.9 / 93.9 / 85.2 | |
| the guess as it was | 0.1 ± 0.1% | 88.9% | 91.4 / 92.7 / 82.7 | |
| **the guess where it knows its way (the change)** | **0.1 ± 0.1%** | **88.9%** | 91.4 / 92.7 / 82.7 | 0 to 0.3% of the spots |
| the guess at 100 blinds alone | 0.4 ± 0.2% | 90.7% | 92.9 / 93.9 / 85.2 | |
| a book of the stranger for each depth | 0.0 ± 0.0% | 89.4% | 92.2 / 93.4 / 82.5 | |
| **Every seat 50 or 100**, no guess | 1.0 ± 0.6% | 91.1% | 92.6 / 94.0 / 86.7 | |
| the guess as it was | 0.0 ± 0.0% | 89.3% | 91.5 / 92.4 / 84.1 | |
| **the guess where it knows its way (the change)** | **0.0 ± 0.0%** | **89.3%** | 91.5 / 92.4 / 84.1 | 0 to 0.2% of the spots |
| the guess at 100 blinds alone | 1.0 ± 0.6% | 91.0% | 92.6 / 94.0 / 86.5 | |
| a book of the stranger for each depth | 0.0 ± 0.0% | 89.5% | 91.9 / 92.9 / 83.6 | |

- **In one line: a book for 100 blinds is hardly ever lost at 50, it only takes the 50 for 100, so the third answer does its work there too, and nobody is called weak because a guess has no answer.**
- **So the change alters nothing that can be seen with our own files.** It is there for the hands where a file really is lost (three in a thousand spots at most here; more with people who raise to odd sizes), for tables of two, and for the outside bot's file, which would have stopped the program at the first table with two different stacks.
- **The guess may speak at other depths:** it costs 1.7 and 1.8 points of the weak players' hands, and 2 were allowed. That is close to the line; `learned` gives the most (2.5 and 2.6).
- **A guess explains a stranger less well at the wrong depth.** Everybody at 50, the 100-book says 0.003 more of a hand of his than our own file does, his own 50-book 0.059 (natural logarithms). A shelf in the place of a guess's file (`stranger=shelf:...`) isn't built. Here it would win nothing one can see.
- **What this can't show.** The guess `s100` is the strangers' own family, so for the strangers it is the best case. And hardly anybody was called weak by mistake even without a guess (0.4% and 1.0%; on the real files it is 4 to 8%). What a guess is worth at 50 blinds on the real files isn't known.

## What the real file must answer (`real/README.md`, ready since 04:10 UTC on 30 December)

- **How large the price is for `five` at 50 and at 200 blinds can't be said without a file of its size that practised there.** What can be said on the free machines is a lower bound: what a small file of that depth, trained on the spot, still wins more than `five` in the same chair.
- **What can be answered for $0:** whether `free` and a lab lender's play before the flop (`loan`), alone or together, help `five` with the thinking on, among strangers and at the weak tables, at both depths. The odd machines play 50 blinds, the even ones 200, by one command each.

## For those who prepare a training of `five`'s tree at 50 and at 200 blinds (`claude/braver-exam-1`)

**What such a file closes, in the lab** (files alike in everything but the depth, everybody at that depth):

| | Among strangers | At the weak tables |
| --- | --- | --- |
| **A file for 50 blinds** | +4.82 ± 0.42 without the thinking, **+3.58 ± 0.84 with it** | +4.20 ± 0.40 without, +0.96 ± 0.69 with it |
| **A file for 200 blinds** | +5.72 ± 0.91 without the thinking, **+5.76 ± 2.27 with it** | **-4.85 ± 0.95** without: there today's file is the better one; -2.79 ± 1.65 with it, which can't be told from nothing |

**What that means for the two trainings** (read at 10:32 UTC on 30 December; for `claude/next-tree-1` too, who has taken over the price of the trainings):

- **The file for 50 blinds first.** Its gain is the surer one (4.3 errors with the thinking on; a part of it is better practice), it gives nothing up at the weak tables, and it costs the least.
- **The file for 200 blinds needs its own look at the weak tables before it is seated there.** Among strangers it wins, by how much is known badly (5.8 ± 2.3), and at the weak tables it may lose a little: against `learned` it is 8.1 ± 2.6 behind with the thinking on, against `formula` 3.7 ± 2.0.
- **At a table where every seat has another stack** the two together win 1.31 ± 0.32 more than the 100-file alone among strangers and 0.78 ± 0.31 at the weak tables, without the thinking ("A real table"). What the 50-book alone would win there isn't counted.
- These are lab files with 30 card groups and the tree `six-mwi`. What a real book wins over `five` nobody has measured.

**How they are seated:** `depth:50+100+200@NAME|NAME|NAME` (`engine/crates/search/src/depth.rs`), the depths in blinds and as many whole names, the shallowest first.

- At every decision the file answers whose depth is nearest, by ratio, to what the player plays for: its own stack at the start of the hand, or the deepest of the others still in if that is less. Between 50 and 100 the border is 71, between 100 and 200 it is 141.
- **Each name may be a searcher:** `depth:50+100@over:WORDS@blueprint:A?...|over:WORDS@blueprint:B?...`. The other way round, `over:WORDS@depth:...`, doesn't work: the thinking wants one file under it.
- **A council can't sit inside `depth:`,** because its notes about the players must be one set for all depths. For the whole bot there is the shelf since 06:38 UTC on 30 December ("One set of notes, many books").
- Every file may have another tree and other card groups. A hand that changes its depth in the middle, because the deepest one folds, is read anew by the next file from its first move on.

**What the trainings here taught** (tree `six-mwi`, 30 card groups, 20 million rounds, 128 hands a deal):

| Blinds | Places against 100 blinds | Memory really touched | The finished file |
| ---: | ---: | ---: | ---: |
| 50 | 0.28 | 3.0 GB | 0.8 GB |
| 100 | 1 | 6.0 GB | 2.7 GB |
| 200 | 2.46 | 11.5 GB | 6.3 GB |

- **For `five`'s tree by the same shares:** at 50 about 1.5 billion places, 18 GB; at 200 about 13.5 billion, 162 GB, so not on the 128 GB machine that trained `five`. That was an estimate from `six-mwi`. **Counted at 06:16 UTC on `five`'s own tree, shared as it was trained: 1.78 billion at 50 blinds, about 21 GB; 13.87 billion at 200, about 166 GB** (12 bytes a place, as its own training took; `results/shelf/tree-memory.txt`).
- **At 200 the trainer reserves far more memory than it touches**. Without `echo 1 > /proc/sys/vm/overcommit_memory` it doesn't start on a small machine.
- **Is `o200` the weaker file? Probably, and the test below missed its bar by a hair (31 December, 03:06 UTC, "How big is the hole?").** It had the same rounds for 2.46 times the places, so each place was practised 2.46 times less. For the same practice a place, a file at 200 needs about 2.5 times the rounds of `five`, and one at 50 about a quarter. **A direct test, written at 04:13 UTC, before it is trained:** `o200long`, the same recipe with 40 million rounds (seed 1,320,770), in the same chair as `o200` and `o100`, on the deals of the count at 200 blinds and of its size. If it beats `o200` by 2.5 errors among strangers, `o200` is the weaker file, and the price at 200 is read from `o200long` as well.

## What happens today (step 1, 29 December)

**It plays at every size, and nothing stops.** The whole bot (council, thinking, file; here on the lab file `o100`) played at 25, 50, 75, 150, 200 and 300 blinds and at a table where every seat has another stack: 330 hands a size, 2,310 in all: 180 among weak players, 150 among strong files (practice cards 1,320,771 and 772). No move was against the rules. But the file believes that everybody has 100, and this is where that shows. All examples are the lab file's, from `programs/hands.txt`; its answers are in `results/today.txt`.

| What happens | Example | What the file believes | What it does |
| --- | --- | --- | --- |
| **1. Every all-in is one of 100 blinds** | 25 blinds each, the button shoves, we hold ace-ten or eights in the big blind | "He shoved 100" | Folds both, always. The call costs 24 to win 26.5 |
| The same behind a short stack | One player has 20 and shoves from the first seat, the others have 100 | "He shoved 100" | Folds eights and ace-ten |
| **2. A big raise counts as all in when it isn't** | 200 each: raise, 11, 25, then a raise to 60 (or 100, or 120) | "He is all in" | Queens call and never raise |
| **3. After such a call the bot is lost, and the thinking didn't help** (mended on 30 December, below) | 200 each: a raise to 60 is called, the flop is A-K-7, he bets all his 140 into 120, we hold jacks | "The hand is over" | **Calls, always, with any hand,** and never bets or raises again itself, aces included |
| The same behind a short all-in | One player has 20 and is all in, two others call and have 80 behind; the flop is K-7-2, we hold ace-king | "The hand is over" | Never bets its top pair at the 80, whatever comes |
| **4. Our own all-in grows with the stack** | 200 each, a pot of 100 on the turn, we have 150 behind (300: 250) | All in is half the pot | 9% of the time it puts in 1.5 pots (2.5 pots) where it means half a pot |
| **5. Short stacks change nothing before the flop** | 20 each, somebody opens | Everybody has 100 | Re-raises ace-king to 7.5 as ever; calls with fives, to win a set that can't pay |

How often, when the file plays itself at all six seats (100,000 hands a row, practice cards 1,320,773, `programs/today.sh`):

| Stacks | All-ins it faces with a wrong price (5 points or more off) | Share of all bets it faces | Its own all-ins that are another bet than it means |
| ---: | ---: | ---: | ---: |
| 25 | 95% | 2.1% | 100% |
| 50 | 75% | 0.9% | 100% |
| 75 | 36% | 0.3% | 58% |
| 100 | 0 | 0 | 0 |
| 150 | 37% | 0.3% | 100% |
| 200 | 51% | 0.4% | 100% |
| 300 | 58% | 0.5% | 100% |
| each its own, 20 to 250 | 62% | 0.8% | 61% |

"Price": what a call costs as a share of the pot with the call in it. "Another bet": more than 1.5 times as many pots as it means, or fewer. Among copies of itself it gets lost (3) almost never, 0.02% of hands at the mixed table and none elsewhere, because a copy never raises to 60 of 200.

**Row 3 was the worst one, a fault of two parts together, and it is mended (30 December, 03:20 UTC).**

- **The fault.** Where the file is lost it answers "check or call" for every hand. The thinking works the hand out with the real chips and gets it right. But our best bot plays with `known=0.01`: a move that the file makes in less than 1% of cases isn't played. A lost file never folds and never bets, so `known=` threw away every fold and every bet. Somebody with 200 blinds who raises to 60 and is called could shove every flop with a good hand and be paid every time.
- **The fix.** Where the file has nothing to say, its silence forbids nothing. This holds as soon as anybody sat down with another stack than the file was trained at, and it needs no new word in the bot's name (`search/src/over.rs`, `keep_known`).
- **What it does** (`results/fault.txt`, the page's own hands): jacks on A-K-7 against a shove of 140 into 120, call 100% before, **fold 100%** now. Aces checked to on 10-7-2: check 100% before, **all in 86%** now. Aces against the shove call as before.
- **At exactly 100 blinds not one move changes.** 3,000 hands played by the program before the fix and after it, one seat raising to any size and five thinking (by a quick form of the best bot's thinking, with the same rule): every move and every chance is the same to the last digit, and in 410 of those decisions the file was lost. At 200 blinds 15 of 300 hands go another way.
- **The test** `where_the_file_is_lost_the_searchers_own_moves_stay` (`search/tests/live.rs`) fails without the fix.

**What is left of it, on purpose or because the fix can't reach it:**

- **The same fault at exactly 100 blinds.** A fourth raise to 60 of 100 is also taken for an all-in; when it is called, the bot calls the last 40 with any hand, 5-4 on A-K-7 included. Our best bot passed its exam so, and it isn't changed here. The word `unless=lost` mends it there too; it is off and waits for the next exam. Our own files never raise so; people may.
- **Pots of three and more, and a searcher that thinks on the river alone.** There the file still speaks by itself where it is lost, so the row with the short all-in above stands: two players with 80 behind each and a third one all in for 20.

**The other parts of the bot.** The thinking uses the real pot and the real stacks, so after the flop in pots of two it knows better. Before the flop, and in pots of three and more, only the file speaks: all of row 1's shoves before the flop, and all of row 5. **The mend for very big raises is silent at any stack but 100** (`search/src/patch.rs`), so what it repairs is broken again there. The council works out its other moves with the real stacks; what it knows about weak players was learned at 100.

## The plan, written before any counted hand

**The files.** One recipe, that of `../council/planner/weak.sh train` (tree `six-mwi` with merged limps, 128 hands a deal), with two changes that hold for every file alike:

- **30 card groups, not 60.** The tree at 200 blinds has 2.5 times as many places as at 100. With 60 groups it doesn't fit into 15 GB.
- **20 million rounds each, not 40 minutes each.** Other work runs beside the training, so the clock would give each file another amount of practice.

| File | Blinds | Card groups | Seed | Who |
| --- | ---: | --- | ---: | --- |
| `o100` | 100 | `k30` | 1,320,741 | Our bot today |
| `o100b` | 100 | `k30` | 1,320,742 | The same recipe again: the luck of training |
| `o50`, `o200` | 50, 200 | `k30` | 743, 744 | Our bot if it had practised there |
| `s100`, `s50`, `s200` | 100, 50, 200 | `k30s`, their own | 745, 746, 747 | The strangers |

**Another way than the brief's: the strangers get card groups of their own** (seed 1,320,748), not only another training seed. A file wins more among players who sort cards as it does (audit, 23 December), and here that would flatter the D-file.

**The figure.** Everybody at the table has D blinds. The D-file and the 100-file sit in the same chair, on the same cards, against the same five. **The price of the wrong depth is what the D-file wins more**, in bb/100, chips with all-in equity (`exam play --stacks D`, new here and off without the word). Two kinds of table:

- **strong:** five of the stranger that was trained at D;
- **weak:** the exam's three kinds, tuning players 1,316,672 (`formula`), 673 (`amateur`), 674 (`learned`); the figure is the mean of the three.

Every file reads bets as our best bot does: `read=never-all-in+near-all-in+tiny-first`.

**With the thinking on.** The search of our best bot (`over:...`, word for word as in `../exam/thinker/FROZEN_FIVE.md`) over each of the two files. What the thinking adds to a file is counted at its forks (`../exam/thinker/README.md`; `forks --stacks D`), because in plain chips it would take weeks. So:

```text
price with thinking = price without + (what thinking adds to the D-file) - (what thinking adds to the 100-file)
```

**A third arm, which decides nothing.** `pre` is the 100-file that asks the D-file before the flop (`borrow:...&when=pre`). It tells where the price sits: before the flop, where the thinking can't help, or after it.

**The sizes, written at 22:40 UTC before the first counted hand.** From practice hands (cards 1,320,771 to 777, which never count): a session of 300 hands spreads 30 to 38 bb/100 between two files; what the thinking adds spreads 0.7 to 1.0 bb a hand when all hands are averaged, 1.1 to 1.5 for the own hand alone, at about 0.1 core seconds a hand at 50 blinds. **The practice also hinted at the size of the hole at 50 blinds, about 5 to 10 bb/100.** I saw that before I wrote this; the sizes would be the same without it.

| Count | Cards | Arms | Size | Expected error |
| --- | ---: | --- | --- | ---: |
| The check, 100 blinds, strong and weak | 1,320,751 | `o100`, `o100b` | 6,000 sessions of 300 hands; weak 2,400 of each kind | 0.45; 0.4 |
| 50 blinds | 752 | `o50`, `o100`, `pre` | the same | 0.45; 0.4 |
| 200 blinds | 753 | `o200`, `o100`, `pre` | the same | 0.45; 0.4 |
| Every seat its own stack | 754 | below, step 4 | the same | 0.45; 0.4 |
| Thinking, 50 blinds, strong | 755 | over `o50`; over `o100` | 240 numbers of 100 hands for each | 0.45 each |
| Thinking, 200 blinds, strong | 756 | over `o200`; over `o100`, and that with `unless=lost` | the same | 0.6 to 0.9 each |
| Thinking, 50 blinds, weak | 757 | as at strong | 150 numbers of 100 hands for each kind | 0.45 each |
| Thinking, 200 blinds, weak | 758 | as at strong | the same | 0.6 each |

- The forks are read by "all hands averaged" (`../../exam/thinker/README.md`), at 300 pairs and pots under 20 blinds looked at less often, as there. Both files get the same deals. The error of their difference is taken as if they were independent, which is too large rather than too small.
- **If the price without the thinking is under 2 bb/100 at a depth and table, the forks there get four times as many hands.** Otherwise the stop rule could never say yes. This is decided by the other count, before a fork is played.
- The order: 50 blinds first, then 200, then the check, because the files are trained in that order. The bars don't depend on it.

**Every seat its own stack (step 4), written before its first hand.** For every hand each seat's stack is drawn from 20, 35, 50, 70, 85, 95, 100, 100, 100, 105, 115, 130, 160, 200, 250. No single file is right there, so the arm that practised is `depth:50+100+200@o50|o100|o200` (new, `search/src/depth.rs`): at each decision the file answers whose depth is nearest, by ratio, to what the player plays for (its own stack or the deepest of the others still in, whichever is less). The strangers do the same with `s50`, `s100` and `s200`. Its lead over `o100` is the price.

**The bars.**

1. **The check first.** `o100b` against `o100` at 100 blinds. Their difference is only the luck of training. A price counts as clear when it is above 2.5 of its own errors **and** above twice that difference.
2. **The stop rule of the brief:** if with the thinking on the price plus two errors is under 1 bb/100 at 50 and at 200 blinds, among strangers and at the weak tables, no mend is needed.
3. **A mend is tried** if the price with the thinking on is 1 bb/100 or more at any of them.
4. Every count is read once, when it is complete. No count is made longer because of what it says.

**The cheap mend at 200 blinds, 12:40 UTC, before anything of it was read:** of its strangers 210 of 240 numbers are played (the memory killed three blocks of ten when I trained beside them; they are played now, before the reading), of the weak tables a fifteenth, and the rest of those would take about six hours. The rule asks for 2.5 errors off the price *among strangers* and no loss at the weak tables. So the strangers are read alone now. If the mend fails there, the weak tables can't save it: they are stopped and never read. If it passes there, they are played to their end first. This can only fail a mend, never pass one.

**Read at 12:52 UTC, 240 numbers among strangers: `free` fails.** At 200 blinds the thinking without `known=0.01` wins **6.7 ± 1.8 less** than today's: the price goes from 5.8 up to 12.4. The gentler form, where that word rests only where the file is lost (`unless=lost`), changes nothing (+0.03 ± 0.03). So the word stays, and the weak tables aren't played (three blocks of 45 were; nobody has looked at them). **None of the cheap mends helps at either depth.**

**Changed on the way.** On 30 December at 11:50 UTC the first training of `o200long` was killed for want of memory after 11 of its 40 million rounds, because counts ran beside it. It began again from nothing at 01:20 UTC on 31 December, alone on the machine, with 4 threads like `o200` (the first try had 2). At 01:12 UTC, before any thinking at 200 blinds was counted: the arm with `unless=lost` there is played in a run of its own, on the same deals, after the two arms that give the price (`mend.sh 200 free`). The price comes an hour sooner so. At 01:40 UTC: the price without the thinking is under 2 at the weak tables with 200 blinds, so the forks there should get four times the hands. **I leave that out,** before any fork was played at a weak table there. The reason for it was that the stop rule could otherwise never say yes; but that rule has failed at 50 blinds already, and -4.85 is far enough from 1 to be judged with the usual size. It would have taken six hours. At 01:05 and 03:17 UTC the trainings of `s100` and `o75` were killed for lack of memory, by programs of mine beside them. Both began again with the same seeds. No counted hand was touched.

**What may hide something**

- **Small files.** 30 card groups play worse than 200, and the thinking helps a coarse file more than a fine one. So the share that the thinking mends is probably too high here, and the price without it is the safer figure.
- **`o50` has 3.6 times fewer places and the same rounds, so each place was practised about three times as often as in `o100`.** A part of the price at 50 is practice and not depth, so 3.58 and 4.82 are too high rather than too low. I hadn't written that down; `claude/next-tree-1` found it (`training/PLAN.md`) and expects 2 to 3 at full size. Its free check (`training/free_check/`) seated two files with the same practice, full size and with the thinking: 1.53 ± 0.56 among strangers.
- **`o200` has 2.5 times as many places and the same practice.** It is a weaker 200-file than `o100` is a 100-file, so the price at 200 is too low rather than too high.
- **One training a file.** The luck of one training is about what the check shows, and it is in every price.
- **The tree is `six-mwi`, not `five`'s.** `five` knows two more flop sizes and more re-raises before the flop. The reading of an all-in, which is what stack sizes change most, is the same code.
- **The council isn't in the counts.** It is in step 1 (does it play at all, does it stop?).
- **At the weak tables the players were made for about 100 blinds** (`learned` from people with 50 to 250). Nobody knows whether real people play like them with 50 or 200.
- **All five others have D, and they are right for D.** At a real table the others are wrong for their depth too, and that takes something back.
