# Can a training go on from a strategy file alone? ($0)

Started on 24 December 2026, 22:25 UTC. The question and the bar are the manager's. **RESULT: open. The pilot says yes at three players: a training from the strategy alone gets 80 to 98% of what the real numbers give.** The six-player pilot and the reading on fresh trainings are to come.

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

## Ways to try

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
| b. X's real numbers, 3M rounds more | **+3.31** (+2.04 ± 0.05 over X) | **+2.22** (+5.33 ± 0.06) |
| c. From nothing, 3M rounds | -0.94 | -0.94 |
| d, **hold** scaled to X's age | -1.28 at best | |
| d, **seed** alone, 1000 x the chances | +0.38 at best | |
| d, **both** | +0.94 at best | |
| **d, fitted** (below) | **+2.90** (+1.63 ± 0.05 over X, **80%** of b's gain) | **+2.10** (+5.22 ± 0.06, **98%** of b's gain) |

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

**X's share in the average is a setting too.** An old round and a new one weigh the same in the average, but a new one teaches several times more. B has 20 billion old rounds, and two paid hours give about 1.1 billion new ones: at full weight they would
be 5% of the average and could hardly move it. So each training is written out with several weights for X.

Programs: `programs/`. Engine: one function that edits a run's numbers (`Mccfr::edit_dense_sets`), which no training calls by itself. Seeds 1,317,601 to 1,317,700.
