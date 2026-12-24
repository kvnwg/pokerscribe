# Can a training go on from a strategy file alone? ($0)

Started on 24 December 2026, 22:25 UTC. The question and the bar are the manager's. **RESULT: open, the pilot runs.**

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

**X's share in the average is a setting too.** An old round and a new one weigh the same in the average, but a new one teaches several times more. B has 20 billion old rounds, and two paid hours give about 1.1 billion new ones: at full weight they would
be 5% of the average and could hardly move it. So each training is written out with several weights for X.

Programs: `programs/`. Engine: one function that edits a run's numbers (`Mccfr::edit_dense_sets`), which no training calls by itself. Seeds 1,317,601 to 1,317,700.
