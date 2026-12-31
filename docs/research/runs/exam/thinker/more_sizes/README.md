# Thinking with more bet sizes

30 December 2026, $0. When our bot thinks a hand through it weighs only the bets that its file knows: half the pot, the pot, one and a half pots or all in on the turn and the river, and a raise by three quarters of the pot or all in. It has time for more. Would more bring anything?

It would be strength against anybody, and not a trick. So the first question is what it brings against a perfect opponent.

**The answer, 31 December, 09:47 UTC: NO. Against opponents who think, our whole bot wins nothing more with them: -0.01 ± 0.06 bb/100.** On paper three more bets for our bot alone (a quarter, a third and three quarters of the pot) are worth 0.36 ± 0.05 bb/100 against a perfect opponent. Our real bot, in its limited time, gets none of it. The words stay in the engine, off; they don't go into the next exam.

## What came out

Read once, at 09:47 UTC on 31 December, by the rule below, from six machines' rows (`rows/`, 59 blocks and 20 at the outside bot's table; 76 evenings of 150 hands at each table: `small` has no more, and what the other three have above that is left out, as the rule says). bb/100 that the bot with the new sizes wins more than the same one without, plus or minus one standard error:

| Five of | They think (this decides) | As files |
| --- | ---: | ---: |
| the outside bot | +0.15 ± 0.09 | +0.15 ± 0.10 |
| `second` | -0.07 ± 0.10 | -0.00 ± 0.10 |
| `small` | -0.11 ± 0.16 | -0.01 ± 0.12 |
| five of our own, who think anyway | -0.01 ± 0.09 | -0.01 ± 0.09 |
| **All four, each alike** | **-0.01 ± 0.06** | **+0.03 ± 0.05** |

- **The rule says NO:** 2.5 errors over nothing were asked, it is -0.2. As files it is 0.6 of an error, so ONLY FROM FILES isn't it either.
- **It isn't a question of more hands.** The error is 0.06 and 0.09 was the most allowed. Whatever is there is most likely under 0.12, a third of what the paper promised.
- **Nor do strangers misread the small bets,** as one might have feared or hoped: what they give as files and as thinkers is the same (+0.04 ± 0.05).
- **It costs time:** a turn takes 3.1 seconds in the middle instead of 1.9, 95 of 100 stay under 5.3 instead of 3.4; the slowest move of all is the same (7.6).

**Why the paper's 0.36 doesn't arrive, nobody has measured.** The paper solved every spot to the end and to a tenth of a percent of the pot, let our bot make every bet that the solve likes, and told the other one our whole plan. The real bot has a second or two, ends the turn at the river card by the file's own play, and may make a new bet only as often as the file makes its nearest neighbour. Which of these eats the gain is a question for the lab, and only worth asking if somebody has a better idea for one of them. Until then: more sizes on paper are no forecast of more sizes in the bot.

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
| our own bot of today, thinking (`minds:`): the file `five` with its mend, solving on the flop, the turn and the river as our own chair does, without the new sizes and with its council shut | | he thinks anyway, on every street: both figures are the same |

**So every stranger is asked twice, on the same hands** (`--thinks`): what the small bets win from him as he is, and what they win from him if he answers them with a solve. The first is what an exam among files would show. Part of it is a hole of theirs. **The second one is strength, and it decides.** The other one thinks whichever of our two bots sits there.

**A new way of counting (`--turns whole`, `engine/crates/exam/src/late.rs`), as the old one was far too noisy.** In a try with lab files the kit's first form, fork by fork, came to ±0.9 bb/100 after 8 evenings at each table; an error of 0.1 would have taken two days of a machine. The two bots differ from the turn on alone. So where a turn begins with two players, ours one of them, the hand is stopped, and every line of play from there to the end is worked out for both bots at once, over every hand that the two players could hold, by what they say with each. No cards of his are dealt and no dice are thrown.

- A turn with 25 blinds in the pot or more is always looked at, a smaller one so much more seldom, and then it counts so many times.
- Four river cards, drawn for each spot, the same for both bots and after every line. An all-in on the turn is worked out over all of them.
- A line that comes up less than 1 time in 10,000 is played on by the file, for both bots, and at the thinkers' table for the other player too. That is the one thing that isn't exact, and it is small: on the same 26 spots of the thinkers' table the figure moved by 0.13 bb/100 from 1 in 200 to 1 in 1,000, and by 0.01 from there to 1 in 10,000.
- A river of two whose turn had more players is worked out in the same way, always.

Tests (`engine/crates/exam/tests/late.rs`): for two single hands it gives what a count by hand of every move and every river card gives, for several hands the mean of every pair, and over 6,000 hands of simple players it says the same as the old count (-76 ± 4 beside -81 ± 7). A river of two comes out as in the older way, and the second figure is the first one of a table where the strangers play so.

**The five of our own have their council shut,** as it is among five of its kind. In our own chair it is as it always is.

**The clock:** every machine first asks both bots the same moves of 30 hands, one after the other with nothing beside them: the middle, 95 of 100 and the slowest.

### The rule, written before the first counted hand

It is read once, by `read.py`, when all four tables are whole. The clock, never a figure, says when a machine stops. **Before that nobody looks at a figure,** and `read.py` shows none: only how many evenings there are, and the errors. All figures here are those of opponents who think.

- **YES, into the next exam:** all four tables together, each counted alike, are at least 2.5 errors over nothing, and no single one is 2 errors behind.
- **ONLY FROM FILES** if that fails, but the same tables with the strangers as files are 2.5 errors over nothing. Then the words win from who misreads small bets, and that is no strength. Whether they are wanted for that is not the kit's question.
- **NO** otherwise.
- **NOT YET** if the error of all four together is over 0.09 bb/100, a table has fewer than 8 evenings, or the outside bot's has fewer than the others. Then more evenings are played, on fresh ones, and still no figure is shown.

**The four tables count alike, each with as many evenings:** as many as the one of `second`, `small` and our own that has the fewest when the first machine stops, always the first ones by their number. So the outside bot's table is played exactly as many rounds as that (`ROUNDS=`).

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

**One machine first, a whole night, and then one to three for the outside bot** (changed on 31 December, 01:47 UTC, before a counted hand; it was to be eight machines with all four tables). A block is 4 evenings of 150 hands at one table, and a round is one block at each table. Here a block at a stranger took 13 minutes and one at five of ours 10. So a round of three tables is about 36 minutes, and ten hours are about 16 rounds, 9,600 hands a table. That is an error of about 0.10 at each table and **0.05 for all four together**. The real files are bigger than the lab's: at half the speed it is 8 rounds and 0.07, and **from 6 rounds on (0.085) it can be read.** If the words are worth 0.2 that is three or four errors; if they are worth 0.1, two or so, and the kit will most likely say no.

The outside bot's table then needs **as many rounds as the first machine got through at each of its three** (`play.sh look` says how many), at 13 minutes a round here: 16 rounds are 3.5 hours of one machine, or 1.2 of three.

### For the free machines

**Status: played and read.** The first machine began at 02:41 UTC on 31 December (commit fa4196f27), the last rows came at 08:57: in the end three machines for the three tables and three for the outside bot's. Nobody looked at a figure before 09:47 UTC.

Four cores and 15 GB of memory, $0. The first one needs `five` in its small form with its mend, `small` and `second`; whoever is missing is left out and said so. The other ones need `five`, its mend and the outside bot. The program finds them by their sha256 in the exams' usual places (`~/bots/five`, `~/bots/stranger`, `~/bots/second`, `~/braver-exam/B`, `~/thinker-exam/B`, `~/bots/outside`), and builds card groups that aren't there (20 minutes each).

**The first machine, all night:**

```
git fetch origin <COMMIT>; git worktree add --detach ~/more-sizes-tree <COMMIT>; cd ~/more-sizes-tree
COMMIT=<COMMIT, whole> MACHINE=1/1 BRANCH=<the machine's own branch> UNTIL=2026-12-31T12:30Z bash docs/research/runs/exam/thinker/more_sizes/play.sh
bash docs/research/runs/exam/thinker/more_sizes/play.sh look
bash docs/research/runs/exam/thinker/more_sizes/play.sh stop
```

The first line, once, gives it a tree of its own, so nothing that the machine works on is touched. The second one starts it, `look` says what it is doing and how many rounds are there, and `stop` stops it when something else goes first; at most the block in play is lost. After that, or after any other stop, the start line goes on where it was, to the same end. (`MINUTES=600` in place of `UNTIL=` counts anew after each start.) **At least 8 rounds are wanted;** if other work took so much of the night that there are fewer, the same line goes on with a later end. The number of rounds decides that, never a figure. The rows are pushed unread every 15 minutes, on top of what the machine's own branch holds, one file and nothing else (so before it pushes work of its own it pulls), and the last headline says ALL ITS ROWS ARE THERE.

**Then the outside bot's table,** on K = 1 to N machines, with the first one's number of rounds:

```
git fetch origin <COMMIT>; git worktree add --detach ~/more-sizes-tree <COMMIT>; cd ~/more-sizes-tree
COMMIT=<the same COMMIT> ONLY=outside MACHINE=K/N ROUNDS=<rounds> BRANCH=<the machine's own branch> MINUTES=600 bash docs/research/runs/exam/thinker/more_sizes/play.sh
```

It ends by itself when they are played. If its time is over before that, the headline says so, and the same line goes on.

**To read it, once, when all are done:** `python3 docs/research/runs/exam/thinker/more_sizes/read.py <all the packs, rows/*.tar.xz of each branch>`.

**Tried here on 31 December, 01:48 to 02:31 UTC,** with the lab's files, 20 or 40 hands an evening, seeds 1,321,655 to 659, on the very programs of the start line: two rounds of the three tables on one machine, with a stop on purpose in the middle of a block, an end by the clock, and the same line after each; then the outside bot's two rounds as 1/2 and 2/2 with a lab file in its place. Then the kit got a tree of its own, and was tried again on a branch with other work on it: the rows came on top, the other work stayed, that work could still be pushed after a pull, and after the kit's folder was lost it took its rows from the branch and played only what was missing. Every row, push and headline was there, and `read.py` showed errors and no figures until his table was whole. The clock, on 48 moves of an earlier try: a turn takes 3.2 seconds in the middle with the new sizes and 2.1 without, 8.2 and 5.5 at the slowest; a river 0.17 and 0.12. The exam's whole test suite passes on this engine (148 tests); the searcher's did on the engine's first commit, and since then nothing but a test was added there.

**What couldn't be tried here:** the real files, their checks by sha256, and the outside bot thinking by his own file. By the code he can; if he can't, his machine's headline says ONE CRASHED, and nobody else's rows are touched.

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
