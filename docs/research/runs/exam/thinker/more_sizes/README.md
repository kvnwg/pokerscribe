# Thinking with more bet sizes

30 December 2026, $0. When our bot thinks a hand through it weighs only the bets that its file knows: half the pot, the pot, one and a half pots or all in on the turn and the river, and a raise by three quarters of the pot or all in. It has time for more. Would more bring anything?

It would be strength against anybody, and not a trick. So the first question is what it brings against a perfect opponent.

**The paper, 20:39 UTC: yes.** Three more bets for our bot alone (a quarter, a third and three quarters of the pot) are worth **0.36 ± 0.05 bb/100 against a perfect opponent**, on fresh spots. 0.15 was asked. So they are built, off by default, and a kit asks what our real bot makes of them in its limited time.

## What the paper says

170 turns and 422 rivers from 60,000 hands (seed 1,321,622), in bb/100 for our bot, plus or minus one standard error over the spots:

| | First to act | Last to act | Together |
| --- | ---: | ---: | ---: |
| Turn | +0.163 ± 0.038 | +0.093 ± 0.023 | +0.256 |
| River | +0.091 ± 0.011 | +0.010 ± 0.002 | +0.102 |
| **In all** | | | **+0.357 ± 0.046** |

- **Most of it is small bets, on the turn and when we act first.** Our file's smallest bet is half the pot. Of the single sizes only the two small ones brought much in the first round (a quarter +0.28, a third +0.25, each by itself), and three quarters +0.05. Very big bets and a second raise brought next to nothing (0.02 to 0.04).
- **It is no trick.** The figure is what somebody would lose to it who answers every bet perfectly and knows our whole plan. Whoever reads small bets badly loses more, and that isn't in it.
- **No single spot makes it:** the largest of the 170 turns is 0.023 of the 0.256.
- **The arithmetic holds:** 12 spots solved five times as finely change the whole by 0.001 (0.03 was allowed).

**What it doesn't say:** how much of it is left when the thinking has only a second or two, ends the turn at the river card by the file's own play, and leaves out what the file hardly ever does. The spots come from the lab's small files. Rows: `paper/`; `python3 paper.py paper/turns2.jsonl paper/rivers2.jsonl`.

## What was built

Two words in the searcher's name, off unless named: `more-turn=b0.25+b0.33+b0.75` and `more-river=` the same (`b` a bet where nobody has bet, `r` a raise, as shares of the pot). They hold in pots of two, for our own chair alone. The code: `engine/crates/search/src/sizes.rs`, `over.rs`.

- **What the file hardly ever does (`known=0.01`):** our bot leaves out a move that the file makes less than 1 time in 100 with the hand. The file never bets a size that it doesn't know, so the new ones would never have been played. Each now borrows the chance of **the nearest size that the file knows**, by the rule that already reads other people's odd bets (`over::nearest`): below the file's smallest bet the chance of that one, between two of its sizes a mix of both, by how near each is. So a quarter and a third have the chance of half the pot, and three quarters one between half the pot and the pot. The file's own moves lose nothing by it, and where the solve leaves a hand only moves that are too rare, the file's own mix is played, without the new sizes.
- **After such a bet:** the next street starts from the hands that really made it, by the solve that it was played from. The other player's answer and the file's play afterwards are read as after anybody's odd bet.
- **Without the words nothing changes:** 384 decisions of the lab's whole bot at one table give the same figures to the last digit as the program before, and so does a unit test with sizes that never fit. The whole suite of the searcher passes (461 tests).
- **Together with `many=`** (thinking with three and more in, in main since 30 December): in a pot of two our sizes, on a flop or a turn of three and more the solver of `many=` as it was measured, to the last digit as without the words (a test, `engine/crates/search/tests/yardstick.rs`). Sizes for pots of three and more aren't built: nobody has worked out what they would be worth there.
- **Two bots that differ in the words alone share what they thought before the turn,** to the last digit what each finds by itself (a test). That makes the count a quarter faster.

## The kit

`play.sh` for free machines, $0. **Our whole bot of today** (`../../braver/FROZEN_BRAVER.md`, to the letter) **with the two words, less the same bot without them,** both in one chair on the same hands (`forks`, `more:A than B`).

| Five of | As files | Thinking |
| --- | --- | --- |
| the outside bot, `second`, `small` | as their files read our bets: a quarter or a third of the pot mostly as half a pot | the same ones, who from the turn on think by their own files, as our bot does |
| our own bot, thinking (`minds:`) | | somebody who thinks on every street |

**So every stranger is asked twice, on the same hands** (`--thinks`): what the small bets win from him as he is, and what they win from him if he answers them with a solve. The first is what an exam among files would show. Part of it is a hole of theirs. **The second one is strength, and it decides.** The other one thinks whichever of our two bots sits there.

**A new way of counting (`--turns whole`, `engine/crates/exam/src/late.rs`), as the old one was far too noisy.** In a try with lab files the kit's first form, fork by fork, came to ±0.9 bb/100 after 8 evenings at each table; an error of 0.1 would have taken two days of a machine. The two bots differ from the turn on alone. So where a turn begins with two players, ours one of them, the hand is stopped, and every line of play from there to the end is worked out for both bots at once, over every hand that the two players could hold, by what they say with each. No cards of his are dealt and no dice are thrown.

- A turn with 25 blinds in the pot or more is always looked at, a smaller one so much more seldom, and then it counts so many times.
- Four river cards, drawn for each spot, the same for both bots and after every line. An all-in on the turn is worked out over all of them.
- A line that comes up less than 1 time in 10,000 is played on by the file, for both bots, and at the thinkers' table for the other player too. That is the one thing that isn't exact, and it is small: on the same 26 spots of the thinkers' table the figure moved by 0.13 bb/100 from 1 in 200 to 1 in 1,000, and by 0.01 from there to 1 in 10,000.
- A river of two whose turn had more players is worked out in the same way, always.

Tests (`engine/crates/exam/tests/late.rs`): for two single hands it gives what a count by hand of every move and every river card gives, for several hands the mean of every pair, and over 6,000 hands of simple players it says the same as the old count (-76 ± 4 beside -81 ± 7). A river of two comes out as in the older way, and the second figure is the first one of a table where the strangers play so.

**The five thinkers have their council shut,** as it is among five of its kind.

**The clock:** every machine first asks both bots the same moves of 30 hands, one after the other with nothing beside them: the middle, 95 of 100 and the slowest.

### The rule, written before the first counted hand

It is read once, by `read.py`, when every machine has all its rows. The clock, never a figure, says when a machine stops. All figures here are those of opponents who think.

- **YES, into the next exam:** all four tables together, each counted alike, are at least 2.5 errors over nothing, and no single one is 2 errors behind.
- **ONLY FROM FILES** if that fails, but the same tables with the strangers as files are 2.5 errors over nothing. Then the words win from who misreads small bets, and that is no strength. Whether they are wanted for that is not the kit's question.
- **NO** otherwise.
- **NOT YET** if the error of all four together is over 0.09 bb/100, or a table has fewer than 8 evenings. Then more evenings are played, on fresh ones, whatever the figure says.

A perfect opponent gives up what the paper says, no more. So **the size of the gain that we may count on is the paper's, not the kit's.**

**What is left out:** `many=` in our bot. It changes nothing in what the two bots differ in but the hands that come from a flop of three to a turn of two, and it would make the kit much slower.

**A first form of the second question was wrong, and never counted.** There a stranger thought only once we had made a bet that our file doesn't know. In a try with lab files (4 evenings) the small bets then lost 3.3 ± 0.7 bb/100. But that is no fault of theirs: whoever makes them meets a much stronger player than whoever checks. He has to think at both or at neither.

### The sizes

Measured with the lab's files on practice seeds, 600 or 1,200 hands a line (blinds a hand, and seconds of one core a hand):

| Table | Noise of a hand | Time of a hand |
| --- | --- | --- |
| a stranger as his file, turns from 40 blinds up always looked at, 4 river cards | 0.18 | 1.3 |
| the same, 16 river cards | 0.16 | 2.1 |
| the same, from 15 blinds up, 4 river cards | 0.15 | 1.7 |
| five of ours, from 40 blinds up, 4 river cards | 0.08 | 2.6 |
| **a stranger asked twice, from 25 blinds up, 4 river cards** | 0.10 as his file, 0.10 thinking | 4.6 |

More river cards don't pay, and 15 or 40 blinds make no difference; the kit takes 25 and 4.

**Eight machines, an hour and a half at most.** A block is 4 evenings of 150 hands at one table, and the four tables take turns, moved on by one machine each round. Here a block at a stranger took 13 minutes and one at five of ours 10. So eight machines get through about 12 rounds, 7,500 hands a table. That is an error of about 0.12 at each table and **0.06 for all four together**. The real files are bigger than the lab's; at half the speed it is 0.085, which still can be read, and four machines more would be welcome then. If the words are worth 0.2 that is about three errors; if they are worth 0.1, the kit will most likely say no.

### For the free machines

Eight machines with 4 cores and 15 GB of memory, an hour and a half at most. Each needs `five` in its small form with its mend, and as many as there are of the outside bot, `small` and `second`; whoever is missing is left out and said so, and his tables then stay with the others. $0:

```
COMMIT=<the commit of the headline> MACHINE=1/8 BRANCH=<the machine's own branch> bash docs/research/runs/exam/thinker/more_sizes/play.sh
bash docs/research/runs/exam/thinker/more_sizes/play.sh look
```

The second line says what it is doing. After any stop the first line again goes on where it was. The rows are pushed unread to the machine's own branch every 15 minutes, and the last headline says ALL ITS ROWS ARE THERE. **If only one machine holds the outside bot,** that one plays his tables alone with `ONLY=outside MACHINE=1/1`, and the seven others are 1/7 to 7/7. With fewer machines the same lines hold, and `MINUTES=` (80) makes it longer.

To read it: `python3 docs/research/runs/exam/thinker/more_sizes/read.py rows/*.tar.xz`, once, when all are done.

TRIED_HERE

## The plan of the paper (written before the first counted spot)

**What is worked out.** Hands are played by files, our bot's in one chair (the lab's `ours`), and five of another in the rest: the lab's `stranger` and `ours` again, in turn. Each time a turn or a river begins with two players, our bot one of them, and chips behind both, that is a spot. Both players' hands are guessed as the thinking guesses them, the blind fifth included. Then the spot is solved twice: with today's bets for both, and with more of them for our bot alone. The other one keeps his own bets, and may answer everything. The difference is what the game is worth more to us. A turn is solved to the end of the hand, over every river card, with the usual river bets for both.

**Which sizes:** a bet of a quarter, a third, three quarters, two and two and a half pots, a raise by half the pot; each by itself, and all six together.

**How many:** 60,000 hands, seed 1,321,621, for how often there is a spot and how big its pot is. Of these, about 400 rivers and 160 turns, drawn with chances in proportion to the pot; each stands for as many as that makes it. A river is solved to 0.02% of the pot, a turn to 0.1%. What is read is the middle between what we win for sure and what the best answer to him wins, which is much closer than that.

**From spots to bb/100:** a spot's gain in blinds, times the spots that it stands for, over all hands played. Turn and river are added. Out of position and in position apart.

**The bar (the manager's, 13:36 UTC):**

1. All six together under +0.15 bb/100, turn and river added: stop.
2. Otherwise the three that bring the most by themselves, turn and river added, are solved together on **fresh** spots (seed 1,321,622, as many). Under +0.15: stop. From +0.15 on it is built, off by default.

**A change at 17:02 UTC, before any turn's gain was looked at.** A turn costs about 11 minutes of a core and not 4 to 8, so all 168 of them with seven sets would take another eight hours. The 446 rivers are done and read: all six sizes together are worth 0.154 ± 0.017 there alone. The turns can only add to that, for more choice never makes the game worse for the one who has it. So point 1 is passed whatever they say, and they are needed for one thing only, to choose the three. For that the first 40 of the 168 are enough (each then stands for 168 / 40 times as many). Point 2, the one that decides, stays as it is: fresh spots, 400 rivers and 160 turns, with the three chosen ones together and nothing else, which is four times cheaper a spot.

**The three, chosen at 18:08 UTC** before the fresh spots were begun (`paper/first.txt`, bb/100, 40 turns and 446 rivers): a quarter of the pot +0.282 ± 0.089, a third +0.247 ± 0.086, three quarters +0.054 ± 0.011; the raise by half the pot +0.040 ± 0.009, two pots and two and a half +0.02 ± 0.007 each, all six together +0.419 ± 0.095. So it is a quarter, a third and three quarters of the pot. The first two are near to each other and will not add up; the rule was fixed before, so it stays.

**A check on the arithmetic:** 12 of the spots (of the fresh ones: the first 6 turns and the first 6 rivers that were drawn) again, solved five times as finely: the gains must agree to 0.03 bb/100 in all.

**What this can't say.** It is about the most that a perfect opponent would lose to it, with the hands guessed as our bot guesses them. Whoever answers an odd bet badly loses more, and that is no strength. What the thinking makes of it in its limited time is another question, for the kit. The lab's files are small.

Program: `engine/crates/search/examples/more_sizes.rs`. Seeds 1,321,621 to 1,321,660: 621 and 622 as above, 631 the kit's clock, 632 to 635 its tables, 651 to 660 practice (651 and 652 were used to try the program: 9 spots; 653 to 659 to try the count and the kit).
