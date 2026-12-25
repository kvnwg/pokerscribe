# A trembling hand: does it help to train on moves nobody makes? ($0)

Started on 25 December 2026, 07:45 UTC. The question is the manager's. **RESULT: open.** Nothing is launched and nothing is adopted by this.

**Like you're five.** Our bot learns by playing against itself. A move that it never makes, it never sees, so it never learns what to do when somebody else makes it. A trembling hand makes the others at the practice table do something silly now and then. Then the bot has seen it once.

**Why.** The audit found that 86.7% of a full-size file's situations were never visited. There the bot plays each move equally often. In play against itself that is 7 decisions in 100,000. Against weaker players, limpers and attackers it is more, and nobody measured how much.

## The change (in the trainer, off unless asked for: `cfr::Tremble`)

At each decision of the *others*, the move is drawn evenly from all of its moves with chance e, and from the strategy otherwise. What is added to the average is the strategy itself, as always. With e = 0 a run is bit for bit today's (tested).

| Form | What it does | What it costs |
| --- | --- | --- |
| **Plain** | The others really err. Every value is that of a game whose players tremble | Another game: on Leduc with e = 0.2 its answer is 0.58 from perfect play, against 0.04 without |
| **Corrected** | The game itself, nearly: a trembled move counts for nothing in what is won above it, and the updates behind it count a tenth | Some rounds are spent on trembles. On Leduc with e = 0.2: 0.065 from perfect play, and the right value |

**Why the corrected form isn't quite the manager's.** Carrying the draw's weight down alone teaches nothing where it matters: the trainer gives about half of all moves a chance of exactly 0 at any moment (measured), so their weight is 0 and stays 0. So a least weight is added, 0.1.
In a place that nobody plays to, every update has that same weight, and regret matching doesn't see it. In a place that is played to, the others then seem to tremble with a chance of only 0.1 x e.

**My first fix was wrong, and a test caught it.** It corrected what is won behind a trembled move, but not which hands stand behind it: after a bet, the others' hands were weighed as if some of them had bet at random. So the bot learned to call bluffs that nobody makes, which is another game's answer.
The test trains the small game Leduc, whose answer is known, with e = 0.2: the first fix ended 0.33 from perfect play with a value of -0.073, where -0.086 is right. The form used now ends at 0.065 with -0.087.

## The question

At equal rounds and at equal time, does a file trained with it

- (a) not lose among strong strangers,
- (b) win more at the exam's weak tables (tuning seeds, never the held-out tables),
- (c) give fcpa6 less?

Beside it: the share of the decisions, at the weak tables and against fcpa6, that fall on situations the training hardly met, before and after. If that share is tiny, the idea has nothing to work on.

## The ceiling: how often it can matter at all (25 December, 08:15 UTC, measured, before the pilot)

The stranger's file (no trembling, 9 million rounds, 20 card groups) at the exam's three weak kinds, 1,000 sessions each. Of the decisions it played, these fell on situations its training had

| | never met | met, but with no average | averaged over fewer than 8 visits |
| --- | --- | --- | --- |
| All streets | 0.07% | 0.04% | 0.22% |
| **After the flop** | **0.22%** | 0.10% | 0.62% |

**That is the most this idea can repair directly:** about 0.11 decisions in 100 hands where it knows nothing at all, and 0.5 with those where it knows little (1.5 decisions a hand; after the flop 0.95% of the decisions). They are often in big pots, so it isn't nothing. A full-size file has been trained far longer for its size, so its share should be smaller.

## The pilot: the plan, written before any figure

- **The game:** the bigger tree (`six-mwi`), 20 card groups, 128 hands a deal, 4 threads, 12 minutes of training a file. That is about 0.02 rounds for each situation, as in `../pairs/`. A full-size file gets about 0.4, so this lab is far less trained. With more groups it would be worse.
- **Five trainings:** e = 0; plain and corrected, each with e = 0.02 and 0.05. Each trembling one writes two files: after as many rounds as e = 0 made, and after the same time.
- **All three judges together this time:** among strangers (the exact evaluator, 400,000 deals, a stranger with other card groups in the same tree), the three weak kinds, and fcpa6 (100,000 deals). All on the same cards for every file.
- **It chooses the form and the e** for the reading. One training a form says little about differences near its luck: about 0.05 among strangers, 0.3 at the weak kinds and 1.3 for fcpa6 (from `../train_on/` and `../pairs/`).

Programs: `programs/tremble_lab.rs` (one training, and how well each situation was trained), `programs/marks.patch` (counts how often each kind is played from; for the lab only). Seeds 1,318,046 to 1,318,105; the weak kinds on numbers of the exam's tuning range given to this lab before, 1,316,699 for the pilot.
