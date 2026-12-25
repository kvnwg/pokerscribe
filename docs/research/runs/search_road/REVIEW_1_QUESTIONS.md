# What I'd ask a plan for full search on `big-tree`, before reading it

Written on 25 December 2026, 23:10 UTC, by the independent reviewer. I had read the old results, the search crate's page and the titles of the new commits. I had not opened the new branch's page or its code. ± is one
standard error, bb/100.

## What the old results make me expect

| Search | Where | What it won over its file |
| --- | --- | --- |
| Flop, turn and river, on R+ | five copies, full size | +8.0 ± 2.0 |
| The same, on a small lab file | strangers | +4.3 ± 1.7. By kind of stranger: +7.3, +7.6, 0.0 and -1.1 |
| River only, on R4 | copies in the exam | +3.34 |
| River only, on R4 | among strangers in the exam | +0.23 ± 0.22, against one of the strangers -1.74 |
| River only, on the outside bot's file | five of our lab file | -1.3 ± 0.6 in the match, -1.8 ± 0.3 in the truth test |

**The better the file, the less river search won among strangers.** `big-tree` is our best file, and it is about as good as the outside bot's where nobody bets a foreign size. So I expect, among strangers at full size, something
between -1 and +2 for full search as it is built. I'd give "clearly above zero at the exam" about one chance in four. The flop and turn are not tested among strangers at full size at all. That is the one real reason for hope, and the
first thing to measure.

## 1. Does the gain hold among strangers at full size?

1. What is the first test, and is it against strangers? Copies prove nothing here.
2. **What could stop the plan before any money is spent on the flop?** River search on `big-tree` has a written test with a written stop (`search_next/river/truth/BIG_TREE.md`). Has it been read? If "truth minus file" is near zero there,
   what is left must come from the flop and turn, and the plan has to say so.
3. Which street is meant to win how much? On paper the flop had 43%, the river 37%, the turn 20%. If the river loses among strangers and the flop wins, are they switched on apart?

## 2. Foreign bet sizes

1. 73% of what foreign sizes cost `big-tree` is lost before the flop. Search after the flop can't win that back. How much of the plan's hoped gain is preflop, and what plays there?
2. After a foreign raise before the flop, what do the ranges at the start of the flop hold? If the raise is read as the nearest known size, the search starts from a wrong guess and then plays exactly against it.
3. Is the size that was really bet in the solved tree, with the true pot and stacks? What sizes can we answer with, and what sizes can the other choose later in the hand? The old solver offered half a pot or all in after a bet, while the outside bot
   raises by the pot.
4. What do the values at the end of the flop use after a foreign size: the file's nearest line, or the true pot? A leaf that reads the file at another pot size than the real one is wrong by an amount nobody sees.

## 3. Pots of three and more

1. `big-tree` lets every seat limp. How many flops have three or more players at each of the exam's tables? What plays there? If the file does, the gain is for pots of two alone, and must be counted that way.
2. The old fault in big pots cost 24 ± 7, and its ban still stands. A plan that searches big pots has to meet `river/BAN.md` first.
3. A pot of two that began with three or more: the dead players' folds say something about the cards that are left. Is that in the ranges, or ignored?

## 4. Wrong guesses of the others' hands

1. This killed river search twice. **What is new here that would make the guess matter less?** On the flop the guess is younger, so perhaps less wrong. But the error is carried into every value behind it.
2. The truth test is the right instrument, and it is 20 to 80 times cheaper than a match. Can it be built for flop and turn, at least on the small file? If not, how will the plan know why it lost?
3. The leaf values depend on the guess twice: once in the solve, and once more if the hands behind the leaf are weighed or drawn by the guess. Which of the two is it?

## 5. What a smart opponent wins from it

1. Solving a street anew without a promise about what the other could have had (an "unsafe" solve) can be attacked by someone who knows how we guess. Which attackers play against the searcher: `fcpa6`, `wide-t`, `off6` and `trap6`? BR6 can't.
2. An attacker who asks a searcher for every hand it could hold costs 6 times a normal deal. At what error is his win read, and is that enough to see the 5 bb/100 our rule allows?
3. **Chance and repeating.** If leaf values are drawn at random, does our play for one hand depend on the draw? And does the draw depend on the hand we hold? Then our own range at the next street is wrong, because we would have played the others by another draw.

## 6. The council

Our best bot is `big-tree` **with the council**. A searcher plays unlike the file.
1. Does the council's question "is he one of us?" still work, when one of us no longer plays like the file it compares with?
2. The council's price was set against attackers of the plain file. With search under it that price has to be measured again.
3. "Both together" was tried once and not shown. What is the plan's bot: search in place of the council, or both?

## 7. Seconds a decision

1. The old searcher: half under 0.2 s, 95% under 11.3 s, the slowest 48.5 s, with leaf tables from the disk. What are the same four figures with leaf values made on the spot, on `big-tree`, one thread and four?
2. Reading a 16.5 GB or packed file at random for every hand at every leaf is a different load from a small lab file in the cache. Times from the lab file don't carry over. They have to be measured on the big one.

## 8. What the exam could see

- One deal of the old test swings by about 301 bb/100 (search minus file, all six seats) and costs about 7 core seconds with cheap leaves.

| To see a gain with an error of | Deals | Core hours | On 64 cores |
| --- | --- | --- | --- |
| 1.0 | 91,000 | 180 | 3 hours |
| 0.5 | 360,000 | 700 | 11 hours |
| 0.3 | 1,000,000 | 2,000 | 31 hours |

- So a gain of +1 needs an error of 0.4 to pass at 2.5: about 570,000 deals, 1,100 core hours, 17 hours of the big machine. **If the leaves on the spot make a decision three times slower, three times that.** The plan must say what gain it
  expects, what gain it can see, and what it does if the first is smaller than the second.
- Is there a cheaper instrument? For the council the whole hand was replayed 60 times from the decision, which took most of the luck out. Search needs something like it.

## 9. Leaf values worked out on the spot: where I expect them to break

Written before I read the code.

1. **Too good for the other.** At each leaf the other picks the best of four ways to go on. If their values are noisy, the best of four noisy numbers is too high on average. So more noise means a leaf that always looks bad for us, and a searcher
   that is afraid of going on. This error falls with the square root of the number of drawn cards, not with the number, and it doesn't average out over solves.
2. **Unequal cards.** With a few drawn turn and river cards, a hand that hits one of the drawn cards looks much too good and its neighbour too bad. The solver sees the same draw thousands of times and learns to use it.
3. **Cards that can't be.** A drawn card blocks hands. Each pair of hands sees another number of possible cards, so the weights must be by pair. A plain mean over the drawn cards is wrong.
4. **Peeking.** What must not go in: the others' real cards, the real next cards, and a random seed made from either. Our own real cards must not go in either, or our play for the hands we don't hold is another strategy than the one we play.
5. **The wrong pot.** The file's strategy behind the leaf is for the file's own line and stacks (see 2.4).
6. **The first player to act on the turn.** Who acts first, and that a street can end at once by an all in, must be the same in the play-out as in the game.
