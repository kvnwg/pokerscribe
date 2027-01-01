# A book before the flop that leans

1 January 2027, $0. **Status, 02:42 UTC: the plan and its rule are written; the learner runs on practice cards. Nothing is played yet that counts.**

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

## What this gives away (trade-offs)

| Given up | Why | What it may cost | How it is seen |
| --- | --- | --- | --- |
| Nobody bets a size off our menu in training | A tree with other sizes is many times as large | The book answers such a size as the file does, by the nearest one | Question 1: three of the four strangers have other sizes |
| The one who knows it changes nothing after the flop | He would need a full training for each play | He could win more than the figure from all three | Not here. Before a book goes near our best bot, BR6 and LBR have to play against it |
| Lab files, not the real ones | They are here, and it costs nothing | The real files have practised far longer; I expect half | A yes here is a yes to trying it on the real files |
| One more file to keep with the bot | About 10 to 50 MB | Nothing in play | |

## Seeds

Block 1,322,961 to 1,323,000 of [`../../seeds.json`](../../seeds.json), which the public coin's kit shares: training 981 (and 982 for the second), the other p 983 and 984, the asking 985, the one who knows it 986, the counted cards of question 1 987 and of question 2 988; practice 995 and 996.
