# The luck in the council's dice ($0, the lab file; the rule stands here before the first counted spot)

**Answer, 1 January 2027, 03:13 UTC, read once: in between.** Taking all the luck off that we can see makes the error of a move's gain 23.0 ± 0.7% smaller (30 were asked for, under 15 it is dropped). The last bet alone saves 9.4 ± 0.5, many boards alone 9.9 ± 0.6: both are dropped as ways of their own. Nothing is built, and the manager decides. The idea is I5 of the [review of 31 December](../../review_2026_12_31/REPORT.md).

**Like you're five:** before our robot dares a move of its own, it plays it out in its head on a pile of made-up deals. Some piles are lucky. But for each deal it can also say what the move would bring if nobody bet any more, and that it knows exactly for all deals together. So it can see how lucky its pile was, and take that off. How much luck is gone then?

## The answer

645 spots from 40 lab evenings; in 566 of them a move was still in the race. By how much of 100 the error falls, with our bot's own 192 deals a kind:

| | All spots | Before the flop (322) | Flop (126) | Turn (74) | River (44) | The folk | Time a decision, more |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1. The last bet | **9.4 ± 0.5** DROP | 6.0 ± 0.3 | 7.6 ± 0.6 | 13.0 ± 1.2 | 39.0 ± 3.7 | 12.0 ± 1.3 | 28 ms |
| 2. Many boards | **9.9 ± 0.6** DROP | 16.3 ± 0.4 | 4.0 ± 1.7 | 0.3 ± 0.7 | 0 | 8.7 ± 1.5 | about 3 ms |
| 3. Both, and the simple plans | **23.0 ± 0.7** in between | 23.8 ± 0.5 | 14.4 ± 1.6 | 20.2 ± 1.6 | 55.6 ± 2.6 | 27.7 ± 2.0 | about 100 ms |

- **The idea is right, and it saves little,** because most of the luck comes after the next bet: big pots later in the hand, which the last bet says nothing about. Only on the river, where nearly nothing comes later, it saves much. Knowing the means exactly would add 1 to 2 (way 3: 24.7).
- With 96 deals the same: 9.9, 10.2 and 22.9.
- The means stay where they are: the cheap deals and the dear ones agree within their errors (27,131 pairs, spread 0.98 of an error), and so do one board and forty (6,277 pairs, 1.01).

**What the look showed beside it, and it may be worth more.** A deal costs very different time on each street. Our bot with `deals=2`, lab, 152 evenings of [MORE_DICE.md](MORE_DICE.md):

| | Share of the decisions | ms a decision | Share of the time | 96 deals a kind more cost |
| --- | ---: | ---: | ---: | ---: |
| Before the flop | 54% | 482 | 80% | 246 ms |
| Flop | 24% | 221 | 16% | 90 ms |
| Turn | 14% | 78 | 3% | 27 ms |
| River | 8% | 9 | under 1% | 3 ms |

So after the flop more deals are the cheaper way to less luck, and before it the many boards are, for nearly nothing:

| The same figure, reckoned | Less error | Time a move in the mean |
| --- | ---: | ---: |
| Way 3 everywhere | 23% | +30% |
| **Many boards, and twice the deals on the flop, four times on the turn, ten times on the river** | **about 26%** | **+21%** |

Six tenths of what the dice cost lie on the flop and nearly all of it after it, says the reader's one-bet game (+4.9 ± 1.2 bb/100 from the next exam's form to an exact sum at the exam's three kinds, +0.6 ± 1.1 at real people). By that, this form would win about +2 at the three kinds and little at real people: a guess, not a measurement.

**Question for the manager:** drop way 3, and may I build that form in its place (one word for the boards, one for the deals by street, off unless named) and play it on the same 192 evenings as [EACH.md](EACH.md), with the same rule? The evenings of EACH.md play already, without it. The ruler gives the same cards again, so a form can be added to them later.

Rows: [rows.tar.xz](luck/rows.tar.xz), everything that was read: [reading.txt](luck/reading.txt).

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
