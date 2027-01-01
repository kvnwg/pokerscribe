# A book before the flop that leans

1 January 2027, $0. **Status, 17:27 UTC: done, read at 10:50 and 15:45 UTC; the full suites of the seven engine crates it touches pass (1,226 tests, none failed, 44 that run only at night or on demand left out). By the rule p = 0.5 is BETWEEN ([below](#the-result-for-p--05)); of the three the pick is p = 0.75 ([below](#the-other-two-p)).**

| bb/100 | Our file | Asking, everywhere | **Leaning, p = 0.75** | Leaning, p = 0.5 |
| --- | --- | --- | --- | --- |
| More than our file among strong strangers (W) | | +2.67 ± 0.05 | **+1.70 ± 0.04** | +1.06 ± 0.03 |
| The same at the coarse stranger's | | +1.35 ± 0.06 | **+0.52 ± 0.06** | -0.10 ± 0.04 |
| One of ours among four files and somebody who knows its play: more than our file there | | -3.41 ± 0.06 | **+0.55 ± 0.04** | +0.60 ± 0.03 |

So a book that leans at p = 0.75 gets nearly two thirds of what asking gets, costs no time at the table, and still wins when somebody knows it. The asking then loses 3.41, more than it wins among the strong strangers together (2.67).

**Like you're five.** Before the first shared cards come, our bot plays from a list it learned by heart. When it asks its friends (our other files) "what would you do?", it wins more. But it then always does the one thing that the friends like best, so somebody who watches could learn to trick it. So we write a new list. We let our bot practise at a table where about half of the others are the friends and the rest are tricksters who try hard to beat it. The list should win from the friends and still be hard to trick.

The manager's order, 01:37 UTC. In the literature it is a restricted Nash response: a best answer to what the others probably are, held back by somebody who punishes every mistake.

## What is learned

| | |
| --- | --- |
| **Who learns** | Our whole play before the flop, at all 808,508 places of the lab file's own tree, with all 169 starting hands at once. After the flop our file plays on as it is |
| **The others** | Each of the five is, for the whole hand, with chance **p** one of the lab's five files (`near`, `older` for elder, `twin` for other, `coarse`, our own `ours`), drawn anew and playing its own file after the flop too. Else it is a free player who learns to beat us and knows where we sit |
| **How** | Counterfactual regret minimization with sampled deals (`engine/crates/search/src/book_maker.rs`). Every ending pays what it pays at the table: the board is dealt and the hand is played out by the files, so nothing is guessed beforehand |
| **Where it begins** | At our file's own play. Where little is tried, the file's answer stays |
| **How it is played** | `read=...+book:PATH`: the file is read with these answers before the flop, off unless named. So everything that reads the file (the thinking, the council) knows them too |

**Asking, for comparison, in its cleanest form:** the same walk works out what every move is worth when all five others are `near`, when all are `older`, and so on. The asking book plays with every hand the move with the largest mean lead over the five, never an all-in. That is what the engine's `adviser-before` would say with no end of play-outs. Two forms, as in [`../strong_map/BEFORE.md`](../strong_map/BEFORE.md): everywhere (`all`), and only where somebody has raised (`raised`).

## The two questions, and with what they are measured

1. **What does it win?** Our file with the book sits alone among five of a stranger, at the lab's four tables: the outside bot, stranger A, stranger B and the coarse stranger. They bet their own sizes. All 169 hands are played at once on the same cards for the file, the asking and the book (`book table`). None of the four strangers was in the training, neither for the book nor for the asking.
2. **What does somebody win who knows it?** A player who begins as our file learns to beat a finished play, always from the same deals and for the same number of rounds: against five of the file, five of the asking, five of the book (`book attack`). Then what he wins is measured on other cards. Beside it, as a look: one of ours alone among four of the files, and he knows which chair it is.

He can change only his play before the flop, and only to sizes on our menu. So the figure is the least that somebody can win, not the most, and what it is good for is to compare the three.

## The rule, for p = 0.5 (written before the first counted hand)

Figures in bb/100. **W** is what a play wins more than the file at the three tables together, half the outside bot's and a quarter each of A's and B's, as on the map's page. **X** is what the player who knows it wins from five of it, less what he wins from five of the file.

| | |
| --- | --- |
| **YES** | W of the book is ahead of nothing by 2.5 errors, at least +0.5 and at least two thirds of the better asking form's W; it is behind the file by 2 errors at no table, the coarse stranger's included; **and** its X is at most half of that asking form's X |
| **NO** | W of the book is under +0.5 with 2 errors added, or it is behind the file by 2.5 errors at the coarse stranger's, or its X is not below the asking's by 2.5 errors |
| **BETWEEN** | Everything else |

- **If it is NO at p = 0.5, it stops there.** Otherwise p = 0.25 and p = 0.75 are trained the same way and the three stand side by side; the pick is the largest W among those whose X is at most half of the asking's.
- **If the asking is hardly worse than the file against him** (its X under +1 with 2 errors added), then there is no harm to mend. I then say so, and X decides nothing.
- **The luck of one training isn't in the errors.** So p = 0.5 is trained a second time from another seed, and both have to say the same. If they don't, the worse one counts.

## Settings (written before the first counted hand)

06:33 UTC, from practice cards alone. The engine is the one of `e002d5dc9`.

| | |
| --- | --- |
| **The leaning book** | `lean --p 0.5 --minutes 60 --trust 10000 --late 1 --least 300`, seeds 981 and 982: about 200 million rounds each |
| **The asking** | `ask --minutes 50 --least 30 --errors 1`, seed 985: ten minutes a mate; `all` and `raised` |
| **Question 1** | `table`, seed 987, all five plays on the same cards, other cards at each table: coarse stranger 500,000 hands from 0, A 500,000 from 500,000, B 500,000 from 1,000,000, outside bot 300,000 from 1,500,000 (he is slow: 35 minutes) |
| **Question 2** | `attack --rounds 30000000 --trust 3000 --late 1 --least 30 --hands 2000000`, seed 986, five of each play. X is read on the same cards, in blocks of 1,000 hands |
| **The look** | The same with `--alone yes`: one of ours among four of the mates, and he knows its chair. Not in the rule |

In practice (100,000 hands a table, book of 47 million rounds with `--late 0`) the leaning book was ahead of the file at the outside bot's (+0.97 ± 0.09) and at A's (+1.38 ± 0.08), and a little behind at B's (-0.23 ± 0.08) and at the coarse stranger's (-0.17 ± 0.08); the asking was ahead at all four (+2.14, +3.96, +0.95, +1.11, each ± 0.15). The rule isn't changed for that.

## The result for p = 0.5

Read once, 1 January 2027, 10:50 UTC, by [`read.py`](read.py). **BETWEEN, and both trainings say the same.** bb/100 with one standard error.

**1. What does it win?** More than our file, on the same cards:

| Table | The file itself | Asking, everywhere | Asking, after a raise | Leaning, first | Leaning, second |
| --- | --- | --- | --- | --- | --- |
| Outside bot (300,000 hands) | -2.55 ± 0.33 | +2.64 ± 0.08 | +2.10 ± 0.06 | +1.32 ± 0.06 | +1.35 ± 0.06 |
| Stranger A (500,000) | +1.24 ± 0.29 | +4.43 ± 0.07 | +4.10 ± 0.06 | +1.72 ± 0.05 | +1.67 ± 0.05 |
| Stranger B (500,000) | +6.59 ± 0.26 | +0.97 ± 0.07 | +1.63 ± 0.05 | -0.14 ± 0.05 | -0.09 ± 0.05 |
| Coarse stranger (500,000) | +8.91 ± 0.26 | +1.35 ± 0.06 | +1.92 ± 0.05 | -0.10 ± 0.04 | -0.01 ± 0.04 |
| **W** | | **+2.67 ± 0.05** | +2.48 ± 0.03 | **+1.06 ± 0.03** | **+1.07 ± 0.03** |

**2. What does somebody win who knows it?** From five of it, more than from five of the file (he wins 0.83 ± 0.13 from those):

| | Asking, everywhere | Asking, after a raise | Leaning, first | Leaning, second |
| --- | --- | --- | --- | --- |
| **X** | **+33.50 ± 0.39** | +28.22 ± 0.35 | **+0.84 ± 0.10** | **+1.04 ± 0.10** |

**By the rule.** Not YES: W is 0.39 and 0.40 of the asking's, and two thirds were asked for; and the first is behind the file by 2.9 errors at B's. Not NO: W is far over +0.5, neither is behind by 2.5 errors at the coarse stranger's (2.2 and 0.2), and X is a thirtieth of the asking's.

**In words.** The leaning book keeps nearly all of the safety and gets two fifths of the winnings. It wins them from the strong strangers; from the weak ones it wins nothing more than the file, where the asking wins 1 to 2. The asking's winnings come with an open door: five of them give a player who knows them 34 bb/100, by nothing but his play before the flop.

**The look: one of ours alone** among four of the mates, and he knows its play and its chair (11:45 UTC, not in the rule):

| | The file | Asking, everywhere | Asking, after a raise | Leaning, first |
| --- | --- | --- | --- | --- |
| He wins | +2.07 ± 0.13 | +5.82 ± 0.17 | +5.53 ± 0.16 | +2.03 ± 0.13 |
| More than where the file sits | | **+3.75 ± 0.10** | +3.46 ± 0.08 | **-0.03 ± 0.03** |

So one asking seat is a ninth as harmful as five. But even one such player at the table wins more from it than it wins by asking (+2.67), if all he gains came out of our seat. How much of it does is measured next, with our own chair counted (`attack` now says that too).

**What the figures don't say.** He learned only before the flop, so each figure is the least he can win.

## The other two p

Trained once each for an hour (seeds 983 and 984; 191 and 153 million rounds), then the same cards at the same tables. bb/100 more than our file:

| Table | p = 0.25 | p = 0.5 (two trainings) | p = 0.75 | Asking, everywhere |
| --- | --- | --- | --- | --- |
| Outside bot | +1.19 ± 0.05 | +1.32, +1.35 ± 0.06 | +1.84 ± 0.07 | +2.64 ± 0.08 |
| Stranger A | +1.19 ± 0.04 | +1.72, +1.67 ± 0.05 | +2.90 ± 0.06 | +4.43 ± 0.07 |
| Stranger B | -0.24 ± 0.05 | -0.14, -0.09 ± 0.05 | +0.23 ± 0.06 | +0.97 ± 0.07 |
| Coarse stranger | -0.31 ± 0.04 | -0.10, -0.01 ± 0.04 | +0.52 ± 0.06 | +1.35 ± 0.06 |
| **W** | +0.83 ± 0.03 | +1.06, +1.07 ± 0.03 | **+1.70 ± 0.04** | +2.67 ± 0.05 |

**Who knows it** (read 15:45 UTC). He learns as for p = 0.5:

| | p = 0.25 | p = 0.5 | p = 0.75 | Asking, everywhere |
| --- | --- | --- | --- | --- |
| **X**: more from five of it than from five of the file | +0.57 ± 0.09 | +0.84, +1.04 ± 0.10 | **+3.56 ± 0.16** | +33.50 ± 0.39 |
| One of ours alone among the mates, more than our file there: nobody knows it | +0.54 ± 0.02 | +0.68 ± 0.02 | **+0.88 ± 0.03** | +1.17 ± 0.03 |
| and one of the five knows its play and its chair | +0.45 ± 0.03 | +0.60 ± 0.03 | **+0.55 ± 0.04** | **-3.41 ± 0.06** |
| What he costs our chair | -0.14 ± 0.03 | -0.13 ± 0.03 | -0.38 ± 0.04 | -4.62 ± 0.05 |

**The pick, by the rule: p = 0.75.** It has the largest W, and its X is a ninth of the asking's (half was allowed).

**When would the asking still be better?** My arithmetic from the table above, not a measurement: among the mates only if somebody who knows our play sits at fewer than about 7 of 100 tables ((1.17 - 0.88) / (4.62 - 0.38)). Among strong strangers, if he cost the same there, at fewer than about 23 of 100.

The more of the others are files and not tricksters, the more it wins, and only p = 0.75 wins from the weak ones too. It has 0.64 of the asking's W; the rule's two thirds were for p = 0.5 and aren't asked here, where the pick is the largest W whose X is at most half of the asking's.

### What isn't shown

- **One training each for p = 0.25 and 0.75**, so the luck of a training isn't in their errors. The two of p = 0.5 differ by 0.01 in W and by 0.20 in X.
- **The step from 0.5 to 0.75 is large in both directions** (W +0.64, X +2.6). What lies above 0.75 wasn't tried here.
- **Lab files.** The real ones have practised far longer, so both the gains and the harm may be smaller.
- **He learns before the flop only**, for 30 million rounds. BR6 and LBR have to play against such a book before it goes near our best bot.
- **The book was measured with our plain file after the flop**, not with the thinking or the council.

## What this gives away (trade-offs)

| Given up | Why | What it may cost | How it is seen |
| --- | --- | --- | --- |
| Nobody bets a size off our menu in training | A tree with other sizes is many times as large | The book answers such a size as the file does, by the nearest one | Question 1: three of the four strangers have other sizes |
| The one who knows it changes nothing after the flop | He would need a full training for each play | He could win more than the figure from all three | Not here. Before a book goes near our best bot, BR6 and LBR have to play against it |
| Lab files, not the real ones | They are here, and it costs nothing | The real files have practised far longer; I expect half | A yes here is a yes to trying it on the real files |
| One more file to keep with the bot | About 10 to 50 MB | Nothing in play | |

## The program, for the real files

The manager's order of 04:03 UTC: the real files' leads hold one move at a time, so the book is to be made from them as well, on machines with 15 GB. The program is `engine/crates/search/examples/book.rs`; its head lists every word.

| Asked for | What there is |
| --- | --- |
| **Less memory** | A place gets lists of its own only from its 10th visit on (`--often`); until then the file plays there. It costs nothing: two books from the same 46.7 million practice rounds, one without this, differ by -0.007 ± 0.007 |
| **The same cards on every machine** | `--rows FILE` for `table`, `value` and `attack`: a line for every 1,000 hands with what each play won in them, in big blinds. `--first N` starts at a later hand |
| **The asking in shares** | `ask --leads SHARE` keeps the sums; `join --leads 'SHARE;SHARE'` makes the books. A mate is known by its play, not by its path, and the same cards twice are refused. `--keep N`: only places tried so often are written |
| **A bar for the lead** | `ask --lead X` and `join --lead X`: another move only where the mean lead is at least X big blinds |
| **Nobody free** | `lean --p 1` |

**Time and memory here, on 4 cores with the lab's five files** (the program's own memory; every line gives it as `memory`):

| | Rounds | Memory for the files | For the learning |
| --- | --- | --- | --- |
| `lean`, 13 minutes (measured) | 46.7 million | 8.0 GB | 0.9 GB, and 0.1 GB more for every 3 minutes |
| `lean`, an hour (measured) | 200 million | 8.0 GB | 1.5 GB |
| `ask`, 3 minutes a mate (measured) | 13 to 14 million a mate with our tree, 5.4 million for one with another tree | 8.0 GB | 0.1 to 0.2 GB a mate |
| `ask`, 10 minutes a mate (measured) | 41 to 42 million, and 18 million with another tree: 250 and 107 million an hour | 8.0 GB | 0.2 to 0.4 GB a mate |

Loading takes 2 minutes. A share takes 5 kB a place: the five of 3 minutes each, with the places tried 30 times, 189 MB together. A book takes 3 to 5 MB.

## Seen in practice (practice cards, a quarter of an hour of learning; decides nothing)

- **Somebody who knows it wins a great deal from the asking.** After 15 million rounds he wins 35.0 ± 0.4 bb/100 more from five who play the asking book than from five who play the file, and 29.5 ± 0.3 from five who ask only after a raise. From five leaning books it is 1.0 ± 0.1. One of ours alone among four others, which is how we really sit, isn't measured yet.
- **The asking wins more among the five mates:** +1.13 ± 0.03 over the file, after a raise only +0.95 ± 0.02, the leaning book +0.50 ± 0.02.
- **How much the learner trusts the file at the beginning matters:** `--trust 10000` gives +0.50, `--trust 1000` +0.25, from the same rounds.
- **Which words for a long lean? `--trust 10000 --late 1`** (06:10 UTC; p = 0.5, more than the file among the five mates, 1.2 million hands on the same cards, each ± 0.01 to 0.03):

  | `--trust` | 6 million rounds, `--late 0` | `--late 1` | 24 million rounds, `--late 0` | `--late 1` |
  | --- | --- | --- | --- | --- |
  | 3,000 | -0.01 | +0.17 | +0.33 | +0.46 |
  | 10,000 | +0.21 | +0.31 | +0.42 | **+0.51** |
  | 30,000 | +0.23 | +0.30 | +0.41 | +0.47 |

  `--late 1` (a round counts in the average by its number) is better in all six pairs. With more rounds the smaller trusts catch up and 30,000 falls back a little, so nothing speaks for more than 10,000 in a long run. What somebody who knows it wins was measured only for `--late 0` (1.0 more at 10,000, 1.3 at 1,000), not yet for `--late 1`.

## Seeds

Block 1,322,961 to 1,323,000 of [`../../seeds.json`](../../seeds.json), which the public coin's kit shares: training 981 (and 982 for the second), the other p 983 and 984, the asking 985, the one who knows it 986, the counted cards of question 1 987 and of question 2 988; practice 995 and 996. The seed 988 wasn't needed for question 2 (its cards come from 986) and is free for one more p.
