# The luck in the council's dice ($0, the lab file; the rule stands here before the first counted spot)

**Status, 1 January 2027, 00:55 UTC: the plan.** Practice spots have been looked at, no counted one. The idea is I5 of the [review of 31 December](../../review_2026_12_31/REPORT.md).

**Like you're five:** before our robot dares a move of its own, it plays it out in its head on a pile of made-up deals. Some piles are lucky. But for each deal it can also say what the move would bring if nobody bet any more, and that it knows exactly for all deals together. So it can see how lucky its pile was, and take that off. How much luck is gone then?

## What is taken off

A move's gain is what it brings more than the file's move, deal by deal. Three ways, all right in the mean:

| | What | Its weight |
| --- | --- | --- |
| **1. The last bet** (the review's) | For each deal, what the move would bring if it were the last bet: the others answer by the same dice, a raise of theirs ends the hand for us, then everybody checks. Its own mean is known from many more deals | Fitted to the gain on the same deals, one number |
| **2. Many boards** (new) | Where everybody is all in before the river, the play-out counts one board. Count 40 and take the mean. Nothing has to be fitted | none |
| **3. Both, and the simple plans** | 2, with six figures taken off: the last bet where we give up to a raise, the same where we call it, and the best of the four simple plans, for the move and for the file's move | Fitted, six numbers |

"Exactly over all hands" works against one opponent after the flop. Everywhere else the mean has to come from more deals, and those are cheap: in practice 2,000 deals of last bets take about 10 thousandths of a second a kind. So that is what is counted here at every spot, with its own error.

## The look

- **Spots:** ten evenings of 300 hands at each of four tables (`formula`, `amateur`, `learned` from the people of 1,316,671, the folk's open people of 1,317,841, 849 and 859 in turn), tables 300 to 309, where nobody has played. Our best bot's council plays on the lab file, with `deals=2&margin=0.7`. One open decision in 25, drawn by a number made of the spot and our cards: about 500. Cards 1,323,082 to 085; 1,323,081 is the practice.
- **At each spot,** for each of the four kinds of model: 2,000 deals, every move that the council may make, every plan. From them the spread of the gain with and without the luck taken off, so the error that 96 deals would leave and that 192 would (our bot's own number).
- **The figure:** by how much the error of a move's gain falls, in the mean of the kinds with 192 deals. Only moves still in the race: those that 192 deals couldn't rule out (not more than two of their errors behind). Each move of a spot counts alike, and each spot alike. The price of fitting (one or six numbers on 192 deals) and of the mean from only 2,000 cheap deals is in it.

Program: [look.patch](luck/look.patch) on this branch's engine, with [spots.sh](luck/spots.sh); reading: [read.py](luck/read.py).

## The rule, read once, on all spots together

1. **GO ON** with a way if the error falls by **30% or more** (worth twice the deals).
2. **DROP** it under **15%**.
3. **In between** the manager gets the figure and decides.
4. Beside it, no bar: by street, by table, with 96 deals, against one and against more opponents, what it takes in time, and the same if the mean were known exactly.

**What practice showed** (some thirty spots at three tables, no result): way 1 saves 4 to 10% in all, much on the river and little before it. Way 2 saves about a fifth before the flop and nearly nothing after it. So I expect way 1 to be dropped and way 3 to end in between. The three ways were chosen after that, the lines are the manager's.

**What it can't say:** whether less luck wins more. That takes evenings.
