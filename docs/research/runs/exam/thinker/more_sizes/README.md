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

Program: `engine/crates/search/examples/more_sizes.rs`. Seeds 1,321,621 to 1,321,660: 621 and 622 as above, 651 to 660 practice (651 and 652 were used to try the program: 9 spots).
