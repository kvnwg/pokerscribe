# Can a training go on from a strategy file alone? ($0)

Started on 24 December 2026, 22:25 UTC. The question and the bar are the manager's. **RESULT, read once on 25 December, 05:57 UTC: d FAILS its bar. It passes the two rules about strength and breaks the one about the attacker.**

- **Strength: yes.** After the same 1.5 million further rounds, a training from the strategy alone is 2.10 ± 0.02 ahead of X among strangers. The real numbers give 2.62 ± 0.02, so it gets 80% of that. In all four fresh trainings.
- **The attacker: no.** fcpa6 wins 6.07 ± 0.79 more from d than from X, 7.6 errors. In all four fresh trainings.
- **Why, measured afterwards:** it is the price of going on from an old file, not of the missing numbers. From X's **real** numbers the attacker's extra win is larger still (+18.0 ± 1.2 against +4.4 ± 1.1 in one more training). From nothing it is small
  (+1.22 ± 0.62). With three times the rounds it shrinks clearly from the real numbers, and perhaps from the file (1.8 errors). The verdict stays.
- **With the harder holes it fails twice:** 41% of b's gain (half was asked), and fcpa6 wins 5.57 ± 0.72 more.

**Like you're five.** A player who has practised for years writes down what they do in every situation, but not why. Can somebody else read that notebook and go on practising from there, instead of starting again? The outside bot's file is such a
notebook: 20 billion hands of practice, and only the finished answers in it.

**Why it matters.** The outside bot's file, B, is 0.79 ± 0.13 ahead of R4, our best, among strong strangers. We always said it can't be trained further, because a training keeps two numbers for every move, and B holds neither: how much more the move
would have won so far (the regrets), and how often it was chosen (the sums). Nobody tested that. In the lab we can, because our own files have both.

## The test

X is a file after N rounds. Keep only its strategy, and compare, after the same M further rounds:

| | What it is |
| --- | --- |
| a | X itself |
| b | X's real numbers, trained on: the best possible |
| c | A training from nothing, with the further rounds only |
| **d** | **A training that starts from X's strategy alone** |

**The bar for d, on at least three fresh trainings, read once** (the manager's, written before any reading):

1. d is ahead of X by 2.5 errors among strangers that sort cards differently, all fresh trainings together;
2. d gets at least half of what b gains over X;
3. fcpa6 doesn't win 2.5 errors more from d than from X.

Shown beside it, no rule: the exam's three weak kinds, d against X at one table, d against c, and the odd bots at which one training is luck.

**The pilot comes first,** on one pair of seeds. It has to show that b - X is at least 5 errors, and it chooses the way of d and its settings. They are written down here before the reading. In the reading X is made like B: by the old way of training, stored
in 255ths, and with holes (B has nothing stored for 5.5% of the decisions it meets).

**What going on from the outside bot's file itself would need, and cost:** [FROM_B.md](FROM_B.md).

## Ways to try (as planned at the start; what came of them is in the pilot)

| Way | The missing regrets | The missing sums |
| --- | --- | --- |
| **Hold** | Everybody plays X for K rounds, and what each move would have won more than X's play is counted, also for moves X never makes. With or without scaling it up to X's age | X's chances, added up at each visit in those K rounds and scaled to X's age. All ways do it like this |
| **Seed** | A number times X's chances, so the training starts by playing X. How large a number: fitted on our own files, where the real ones are known | |
| **Both** | The seed for moves X makes, the hold's losses for moves it never makes | |

The paper is Brown and Sandholm, "Strategy-Based Warm Starting for Regret Minimization in Games" (2016). Its idea in one line: a move's regret is X's age times (what the move wins against X, minus one number for the situation), and that number is chosen
so that the regrets are as large as a real training's would be.

## The pilot at three players (24 December, measured)

Edge over a stranger that sorts cards differently, bb/100: half of (the file alone among strangers, minus a stranger alone among copies of the file). 400,000 deals, all on the same cards. 200 card groups, one training each, 128 hands a deal
for all further rounds. X's own rounds don't count in the average here (weight 0), which was best for every good way.

| | X from the new way, 6M rounds | X from the old way, 36M rounds |
| --- | --- | --- |
| a. X itself | +1.27 | -3.12 |
| b. X's real numbers, 3M rounds more | **+3.31** (+2.04 ± 0.05 over X) | **+2.22** (+5.35 ± 0.06), numbers times 14, see below |
| c. From nothing, 3M rounds | -0.94 | -0.94 |
| d, **hold** scaled to X's age | -1.28 at best | |
| d, **seed** alone, 1000 x the chances | +0.38 at best | |
| d, **both** | +0.94 at best | |
| **d, fitted** (below) | **+2.90** (+1.63 ± 0.05 over X, **80%** of b's gain) | **+2.10** (+5.23 ± 0.06, **98%** of b's gain) |

All ways of d pay their hold of 300,000 rounds out of the 3M. The three ways planned first lose to X itself. The fourth nearly gets what the real numbers give.

**Why the first three fail.** They leave a move that X makes 1 to 20% of the time at a small regret above 0. In the real numbers such a move is long given up: X's chance is an average over its whole training, and those few per cent are from its early days.
And a hold of 300,000 rounds, blown up to 6M, is mostly noise: 10,000 to 30,000 chips where the real regrets of good moves are 500 to 3,000.

**What works: look up what the real numbers look like.** They follow the chance closely, and hardly depend on how often a situation comes up:

| X's chance of the move | The real regret, median, in chips (100 a big blind) |
| --- | --- |
| 0 | -52,000 |
| 0.1 to 1% | -19,200 |
| 1 to 5% | -12,300 |
| 5 to 20% | -4,500 |
| 20 to 50% | +530 |
| 50 to 90% | +1,800 |

So a table is learned on one small file whose real numbers we have (from nothing, 3M rounds): the usual regret for each chance, for what a short hold says about the move, and for how often the hold came by. For X the regrets are read from that table. No real number of X is used.
Checked on files the table hadn't seen: the play it starts with is 0.12 apart from the play of the real numbers, as far as X itself is (0.14).

**Three more things the pilot shows:**

- **The old way's real numbers are the same ones, 14 times smaller**, in every row of that table. The new way moves a number by up to 128 hands a round, the old way by one. Carried on as they are, the old numbers bring X only to +0.23. Times 14 they bring it to +2.22.
  So the outside project's own checkpoint, if there is one, would need this factor too.
- **255ths cost nothing** (+0.04 ± 0.02).
- **Holes cost a lot if nothing fills them.** With the least met situations empty until 5.5% of the decisions have no answer (79% of all situations, the outside bot's file lacks 91% of its game's), X falls from -3.1 to -11.4, because it then picks any move.
  The outside bot has a rule there and does better. **So X is measured without holes, and d starts from the file with them:** the harder way round.

- **With those holes d still gets +1.68**, 4.78 of b's 5.35 (200,000 deals). **Even without any hold**, with the table read by the chance alone, it gets +1.17.

**X's own rounds in the average:** at full weight d reads -0.40, at a tenth of it +0.98, at next to nothing +2.10 (X from the old way; b is the same). An old round teaches much less than a new one. So X's sums stay in only so that a situation the new rounds never meet keeps X's answer.

## The pilot at six players (25 December, measured)

Today's tree, 20 card groups, so that X is as thinly trained as the outside bot's file: X from the old way, 60M rounds, has met 12.6% of its game's situations and has an answer for 10% of them. B has one for 8.9%. The edge is over a stranger of
its own card tables, trained for 10M rounds the new way, played exactly (200,000 deals, the same for all).

| | After 1.5M further rounds | Over X |
| --- | --- | --- |
| a. X | -1.60 | |
| b. The real numbers, times 14 | +1.08 | **+2.67 ± 0.05** |
| c. From nothing | -3.41 | -1.81 ± 0.06 |
| **d. The table from the three-player lab with 200 groups** | +0.49 | **+2.09 ± 0.07, 78% of b** |
| d. A table learned at six players with 20 groups | +0.72 | +2.32 ± 0.05, 87% |
| The same two from the file with the harder holes | -0.47, -0.38 | +1.12 ± 0.07, +1.22 ± 0.05: 42 and 46% |

- **The table carries over.** Learned at three players with 200 groups, it is within about 1.5 times the one learned at six players with 20. That is the step it would have to make for the outside bot's game.
- **After 5M further rounds, c, b and d are level** (+5.3, +5.6, +5.6 ± 0.23 against another stranger, X +2.6). A start from X only helps while the new rounds are few against X's.
- A longer hold (300,000 rounds) and other factors for the old numbers (25) are no better.

## The reading: settings and rules, written on 25 December, 01:18 UTC, before the first fresh training

**Four fresh trainings** (`programs/fresh.sh`), seeds 1,317,641, 651, 661 and 671. If the clock runs out, the first three. A result never decides it. Nothing is read before the last one is done, and it is read once, by `programs/read_fresh.py`.

| | |
| --- | --- |
| The game | Six players, today's tree, 20 card groups |
| X | One hand a deal, 60M rounds, 4 threads, stored in 255ths. **Its holes are what its training never met**, as in B |
| b, c | 1.5M rounds of 128 hands, from X's real numbers times 14, and from nothing |
| **d** | From X's file alone: a hold of 150,000 rounds, the regrets from `table.npy` (learned at three players, 200 groups, on a file of the pilot), then 1.35M rounds. X's sums at a thousandth |
| Harder holes, beside it | The same d from a file that also lacks the least met situations, 5.5% of the decisions met in training: it keeps 0.5% of all situations. All three rules are shown for it too |

**Why the natural holes are the main case.** I was asked for holes like B's, "nothing stored for 5.5% of the decisions it meets". B stores every situation its training met, 8.9% of its game; X stores 10%. Cutting X down until 5.5% of its training's decisions have no answer
leaves 0.5%, far less than B has. In our own pages B lacks an answer for 0.2 to 0.3% of its decisions at our weaker tables, and I didn't find the 5.5%. So both are read, and if they disagree the page says so first.

**The bar**, for the four trainings together. An error is the larger of two: how far the trainings lie apart, and the cards alone.

1. d is ahead of X by 2.5 errors among strangers (the exact evaluator, 400,000 deals, the same for all files).
2. d's gain over X is at least half of b's.
3. fcpa6 doesn't win 2.5 errors more from d than from X (100,000 deals each, the same deals).

**Shown beside it, no rule:** the exam's three weak kinds (tuning seeds 1,316,692 to 695, 8,000 sessions), d against X and d against c at one table (3M deals each way), resized bets, and the bots that always make the smallest raise or always raise the pot.

**What it can't say.** X is a lab file: 3.5 rounds for each situation it met, B 8.4. The gain shrinks as X gets better, so the size of the gain here is not B's. All files of one training share their card groups, except the stranger.

**Corrected later, 25 December, 03:00 UTC, before the reading, no rule changed:** B stores 8.4% of its game's situations, not 8.9%. Its game has 28.4 billion of them, not 26.6: the older count had a wrong raise size for the small blind.

## The reading (25 December, 05:57 UTC, measured, read once)

Four fresh trainings, bb/100. The program's own output is `reading.txt`, every match is in `reading.tar.xz`.

| | Training 1 | 2 | 3 | 4 | Together |
| --- | --- | --- | --- | --- | --- |
| a. X, among strangers | -1.57 | -1.57 | -1.53 | -1.53 | -1.55 ± 0.02 |
| b. The real numbers, minus X | +2.66 | +2.60 | +2.67 | +2.57 | +2.62 ± 0.02 |
| c. From nothing, minus X | -1.79 | -1.79 | -1.90 | -1.85 | -1.83 ± 0.03 |
| **d. From the strategy alone, minus X** | +2.15 | +2.11 | +2.11 | +2.04 | **+2.10 ± 0.02** |
| d from the harder holes, minus X | +1.11 | +1.06 | +1.11 | +1.02 | +1.08 ± 0.02 |
| **fcpa6 wins more from d than from X** (+40.51 ± 0.66) | +5.70 | +8.38 | +5.40 | +4.79 | **+6.07 ± 0.79** |
| fcpa6 wins more from d with the harder holes | +5.91 | +6.95 | +5.85 | +3.55 | +5.57 ± 0.72 |

| The bar | d | d from the harder holes |
| --- | --- | --- |
| 1. Ahead of X by 2.5 errors among strangers | **Holds** (88 errors) | Holds (49) |
| 2. At least half of b's gain | **Holds** (80%) | **Fails** (41%) |
| 3. fcpa6 doesn't win 2.5 errors more from it | **Fails** (7.6 errors more) | **Fails** (7.8) |

Beside it, no rule:

| | d minus X | |
| --- | --- | --- |
| The exam's three weak kinds | +3.65 ± 0.25 | b minus X +2.97 ± 0.25, the harder holes +0.71 ± 0.27 |
| `formula`, `amateur`, `learned` | +3.34, +6.85, +0.76 | ± 0.24 to 0.30 |
| At one table with X | +3.17 ± 0.06 | with c +3.98 ± 0.08 |
| Resized bets | +3.12 ± 0.51 | |
| Always the smallest raise | +10.64 ± 4.57 | +20, +17, +1, +5: one training here is luck |
| Always raises the pot | +54.13 ± 9.44 | +66, +48, +30, +72: here too |

The reading had fcpa6 play against X and d only. So it can't say by itself whether the start from the file makes the attacker's win, or any short training the new way. The next section looks for that.

## Why does the attacker win more? (written on 25 December, 05:58 UTC, before it ran)

**An explanation, no second try. The verdict above stays, whatever comes out.** Two questions (`programs/why.sh`, `programs/read_why.py`):

1. **Is it the start from a file, or any short training the new way?** fcpa6 against c, the training from nothing, in all four trainings, on the reading's own deals. c was deleted, so it is trained again with the same settings.
2. **Do the real numbers have the same price, and does it go away with more rounds?** One more X (seed 1,317,681), its real numbers kept. b and d after 1.5, 3 and 4.5 million further rounds, c after 1.5 and 4.5 million.

If b and c show it too, it is the price of few rounds the new way, and going on from B would pay it whichever way it starts. If only d shows it, the table is to blame. One training in the second part, so only large differences count there.

**What came out (07:23 UTC, measured, `why.txt`). Neither of the two cases I had written down.**

fcpa6 wins more, on the reading's four trainings, the same deals:

| | From c than from X | From d than from c |
| --- | --- | --- |
| The four trainings | +0.86, +1.66, +2.02, +0.35 | +4.85, +6.72, +3.38, +4.44 |
| Together | **+1.22 ± 0.62** | **+4.85 ± 0.70** |

One more X, trained on for longer (X: -1.66 among strangers, fcpa6 wins 39.2 ± 1.1 from it):

| Further rounds | fcpa6 wins more than from X: b, real numbers | **d, the file alone** | c, from nothing | Edge over X: b | d | c |
| --- | --- | --- | --- | --- | --- | --- |
| 1.5M | **+18.0 ± 1.2** | **+4.4 ± 1.1** | +2.4 ± 1.2 | +2.61 | +2.21 | -1.83 |
| 3M | +11.9 ± 1.2 | +2.9 ± 1.1 | | +2.91 | +2.59 | |
| 4.5M | +9.6 ± 1.2 | +2.6 ± 1.1 | +1.3 ± 1.2 | +3.09 | +2.89 | +1.82 |

(d's rounds include its hold. Edges ± 0.04.)

- **A short training the new way isn't enough to cause it:** c shows little.
- **The table isn't to blame:** the real numbers pay about four times the price that d pays.
- **It is the going on itself. Whether d's price fades isn't clear.** From 1.5 to 4.5 million rounds b's falls by 8.45 ± 0.97, d's by 1.77 ± 0.99, 1.8 errors. After 4.5 million rounds d is at +2.6 ± 1.1, 2.3 errors, in one training. That is no pass: nobody set a bar there, and one training can't show that it's gone.
- **My guess at the reason, not tested:** X's own average hardly counts (a thousandth, which was best for strength), so the file is an average over the new rounds only. Starting from large old numbers the play moves slowly, so that average covers little, and an attacker finds it.
  c starts from small numbers and swings more. If that's right, X's play at a larger weight, or more rounds, would lower the price. The pilot chose the weight by strength alone and never looked at the attacker. That was a gap in my pilot.
- **What it doesn't touch:** a training that is carried on from its own checkpoint with its own average at full weight, as our trainer does it. Nobody measured the attacker on the factor 14 or the thousandth before.

**What would settle it ($0, not started):** the weight of X's play (a thousandth, a hundredth, a tenth) and the rounds, chosen on the attacker and the strangers together, on this one X. Then a new bar, and a new reading on fresh trainings.

Programs: `programs/`, and `pilot/` for the ways that lost and all the pilot's matches. Engine: one function that edits a run's numbers (`Mccfr::edit_dense_sets`), which no training calls by itself. Seeds 1,317,601 to 1,317,700.
