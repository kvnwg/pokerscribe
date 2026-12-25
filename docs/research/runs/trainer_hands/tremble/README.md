# A trembling hand: does it help to train on moves nobody makes? ($0)

Started on 25 December 2026, 07:45 UTC. The question is the manager's. **RESULT (12:17 UTC, read once): it fails.** A small trembling hand (plain, e = 0.005) wins 2.4 ± 0.15 bb/100 more from weak players, in all four pairs. Among strong players it wins nothing, and both attackers win more from it: fcpa6 +2.8 ± 1.1, off6 +3.3 ± 0.9. It misses three lines of the rule written before, each of them narrowly. **So this page gives no reason to train it at full size.**
And the idea it started from has almost nothing to work on: 0.07% of the decisions at the weak tables are on situations never met, and 0.002% against fcpa6. The gain comes from playing for the others' mistakes, not from repaired holes. Nothing is launched and nothing is adopted.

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

## The pilot's first answer (25 December, 10:13 UTC, measured, one training a form)

Minus the file without a trembling hand, bb/100, the same cards for every file, ± the error of the cards alone. Files of equal time; those of equal rounds say the same (alone among strangers within 0.25 of them, at the weak tables within 0.6).

| | Alone among five strangers | A stranger among five of it (less is better) | The three weak kinds | fcpa6 wins more (less is better) |
| --- | --- | --- | --- | --- |
| Corrected, e = 0.02 | -0.10 ± 0.02 | -0.03 ± 0.05 | +0.99 ± 0.30 | +3.79 ± 1.20 |
| Corrected, e = 0.05 | -0.90 ± 0.02 | +0.78 ± 0.06 | +1.60 ± 0.31 | +3.22 ± 1.23 |
| **Plain, e = 0.02** | **-1.34 ± 0.04** | -3.65 ± 0.09 | **+9.95 ± 0.37** | **+8.19 ± 1.34** |
| Plain, e = 0.05 | -20.83 ± 0.10 | -113.48 ± 0.32 | +18.52 ± 0.51 | not read: out already |

The file without it: +1.76 alone among strangers; +27.4, +9.5 and +32.3 at the weak kinds; fcpa6 wins 40.4 from it.

| Share of the decisions played | Weak tables, all streets: never met | under 8 visits | After the flop: never met | under 8 visits | Against fcpa6: never met | under 8 visits |
| --- | --- | --- | --- | --- | --- | --- |
| Without | 0.076% | 0.222% | 0.227% | 0.595% | **0.003%** | 0.043% |
| Corrected, e = 0.02 | 0.066% | 0.196% | 0.198% | 0.537% | 0.002% | 0.036% |
| Corrected, e = 0.05 | 0.062% | 0.198% | 0.184% | 0.550% | 0.002% | 0.038% |
| Plain, e = 0.02 | 0.048% | 0.150% | 0.121% | 0.344% | 0.002% | 0.041% |

**What it says so far**

- **Against fcpa6 there is nothing to repair.** It plays along paths that the training knows well: 3 decisions in 100,000 are on a situation never met. What it wins comes from somewhere else.
- **The plain form's gain isn't a repair.** It has learned to play against people who err: it limps 22% to 29% of its hands from the first four seats, where the file without it limps 6% to 8%, and it plays 13% more decisions at the weak tables. That wins 10 bb/100 more from weak players, costs 1.3 against strong ones and gives fcpa6 8 more. At e = 0.05 it falls off a cliff: it limps 56% to 73%.
- **The corrected form is the real repair, and it is small:** a tenth to a fifth fewer decisions on situations never met, and about 1 bb/100 at the weak tables, with one training a form.
- **No form gives fcpa6 less.** All of them are compared with one and the same training without trembling, and its luck against fcpa6 is about 1.3. So +3 to +4 for both corrected files may be partly that training's luck. The reading has four of them.

**A trap, for whoever measures next.** This lab's usual figure among strangers is half of (the file alone among five strangers, minus a stranger alone among five of it). For plain e = 0.05 it said **+46**. The file itself loses 19 bb/100 alone; five of it limp so much that the stranger among them, who never trained for that, loses 115. So a file that learned another game can look brilliant there. From here on both seatings are read, each on its own, as the exam does.

**A change of the plan, written before its figures.** Two more pilot trainings, plain with e = 0.01 and 0.005 (seeds 1,318,052 and 1,318,053). From 0.05 to 0.02 the price among strong players fell to a fifteenth and the gain at the weak tables only to a half. So a smaller tremble might keep a useful gain at a price inside the exam's limit (at most 0.75 behind among strong files, 2.5 errors included).
**How the pilot chooses (written at 10:05 UTC, before those two have a figure):** the form that wins most at the three weak kinds, among those that, as plain figures, lose at most 0.4 alone among strangers, let the stranger among five of them win at most 0.4 more, and give fcpa6 at most 4 more.
That is about half of what the exam allows (0.75, 0.75 and 10, errors included), because a big training needs room for its own luck. If none is left, the answer is no and there is no reading.
Also changed: the weak kinds get 24,000 sessions a file instead of 8,000, because they play fast (decided before the first of those figures), and fcpa6 meets one file of each training instead of two.

## The pilot's choice: plain, e = 0.005 (25 December, 10:58 UTC, measured, one training a form)

Files of equal time, minus the file without a trembling hand, bb/100, ± the error of the cards alone:

| | Alone among five strangers | A stranger among five of it (less is better) | The three weak kinds | fcpa6 wins more (less is better) | Inside the limits (-0.4, +0.4, +4)? |
| --- | --- | --- | --- | --- | --- |
| **Plain, e = 0.005** | **+0.38 ± 0.02** | -0.58 ± 0.06 | **+2.93 ± 0.31** | +3.47 ± 1.20 | **Yes: chosen** |
| Plain, e = 0.01 | +0.10 ± 0.02 | -0.94 ± 0.06 | +5.19 ± 0.32 | **+7.09 ± 1.24** | No: fcpa6 |
| Corrected, e = 0.02 | -0.10 ± 0.02 | -0.03 ± 0.05 | +0.99 ± 0.30 | +3.79 ± 1.20 | Yes, but wins less |
| Corrected, e = 0.05 | -0.90 ± 0.02 | +0.78 ± 0.06 | +1.60 ± 0.31 | +3.22 ± 1.23 | No: strangers |
| Plain, e = 0.02 | -1.34 ± 0.04 | -3.65 ± 0.09 | +9.95 ± 0.37 | +8.19 ± 1.34 | No: strangers, fcpa6 |

- **The gain grows in step with e, the price among strong players much faster.** At the weak tables: +2.9, +5.2, +10.0 for 0.005, 0.01 and 0.02. Alone among strangers: +0.4, +0.1, -1.3, then -20.8 at 0.05. That is what one expects of a small step away from the game itself. So a small tremble is nearly free there, a large one is ruin.
- **Most of the lead among strangers was speed (measured at 11:45 UTC).** The pilot's file without a trembling hand was trained while my machine did other work: 10.0 million rounds in 12 minutes, where the reading's first one, with nothing beside it, made 13.1. So in the pilot "equal time" flatters the forms that came later.
  At equal rounds e = 0.005 is +0.08 ± 0.02 alone among strangers instead of +0.38, -0.31 ± 0.06 in the other seating, and still +2.79 ± 0.31 at the weak tables. The choice stays: it was made by the rule, and the reading's pairs have nothing beside them.
- **fcpa6 is the open question.** All five forms, even the corrected ones that hardly change the play, are 3 to 8 above the one file without a trembling hand. So that file was probably lucky against fcpa6. If so, the price of 0.005 is small. The reading's four pairs will say; its limit is written below.

## The reading: the rule, written at 10:31 UTC, before its first figure and before the pilot has chosen

**What is read.** Four pairs of fresh trainings: without a trembling hand, and with the form that the pilot chooses. Both train 12 minutes on 4 threads, one after the other on the same machine. The trembling one also writes a file after as many rounds as the other made.
Each pair plays on cards of its own, both files on the same: 200,000 deals in each seating among strangers (exact), 24,000 sessions at each weak kind, 50,000 deals against fcpa6 and against off6. It is read once, when all four pairs are complete.

**The error of a figure** is the larger of two: how far the four pairs lie apart, which holds the luck of the trainings, and the cards alone.

**The form passes if all of this holds, at equal time and at equal rounds** (fcpa6 at equal time only):

| | Holds if | Why this number |
| --- | --- | --- |
| 1. It wins more at the weak tables | The three kinds together are at least 0.7 ahead, more than 2.5 errors above 0, and ahead in each of the four pairs. No kind is behind by 2, 2.5 errors included | The exam wants 2.5 errors in both of its tests. Its error is about 0.18 a test, so less than 0.7 would probably not be adopted |
| 2. It doesn't lose alone among strangers | Above -0.4, 2.5 errors included | The exam allows -0.75. The rest is for a big training's own luck |
| 3. A stranger among five of it doesn't win more | Below +0.4, 2.5 errors included | The same |
| 4. fcpa6 doesn't win much more | Below +5, 2.06 errors included | Half of the exam's limit, with the exam's own number of errors |

If one fails, the form fails, and nothing is trained with it at full size on this page's word. There is no second try on other seeds.

**Reported beside it, no rule:** off6; what fcpa6 and off6 win outright; the shares of decisions on situations hardly met; and how much of the gain is left with our best bot's council on top (100 sessions a kind and pair, the same players and cards; it is read after the rule and changes nothing about it).

**What a pass would not show.** The lab trains 0.02 rounds a situation, a full-size file about 0.4. The corrected form's gain comes from situations that were hardly met, and a full-size file has fewer of them, so its gain should be smaller there. The plain form changes the game itself, and that doesn't fade with more training: neither the gain nor the price.
How often the full-size file plays from a situation it never met can be counted at $0 (`engine/crates/exam/examples/nothing_stored.rs`, on the machine that has it), and that would tell more about the corrected form's worth than this lab can.

**One program does a pair:** `programs/pair.sh` (**READY**, 10:52 UTC: tried here from a clean copy with tiny sizes, up to the matches among strangers; since 11:00 to the end, with the council). On another machine with 4 free cores: `bash docs/research/runs/trainer_hands/tremble/programs/pair.sh 3` (for pair 3) from a checkout of `claude/trainer-average-1`. It can start before the pilot has chosen: it builds, trains its own stranger and the first file, and then waits for `programs/form.txt` on this branch.
It commits and pushes nothing. When a pair is complete it says so and leaves `lines/pair-3.json`, which I need.

**Who does what (11:03 UTC):** pair 1 runs here, since 11:02. Pairs 2, 3 and 4 run on three free machines of the manager's; pair 2 never started here. Their files come from the branches `claude/tremble-pair-2`, `-3` and `-4`, unread, and all four are read once.
**If you started one of them before 10:58 UTC:** the script of that hour stops with "FAILED" at its first match against fcpa6, because it named the files wrongly. Then `git pull` and give the same command again. It goes on from there, and nothing that was measured is lost.

**When (estimated):** pair 1 should be complete about 11:50 UTC and the reading comes as soon as the last of the four is there. The council's part takes about half an hour a pair and comes after it.

## The reading (25 December, 12:17 UTC, measured, read once)

The rule is the one above, pushed at 10:31 UTC, and so is the program that read it. The output is in `reading.txt`, the pairs in `lines/`. Minus the file without a trembling hand, bb/100; the error is the larger of the pairs' spread and the cards:

| Plain, e = 0.005 | Pair 1 | 2 | 3 | 4 | **Together** | The rule |
| --- | --- | --- | --- | --- | --- | --- |
| **Equal time:** the three weak kinds | +2.56 | +2.21 | +2.03 | +2.64 | **+2.36 ± 0.15** | Holds |
| Alone among strangers | +0.16 | -0.36 | -0.49 | +0.04 | **-0.16 ± 0.16** | **Fails:** -0.56 with 2.5 errors, -0.4 allowed |
| A stranger among five of it (less is better) | -0.26 | +0.14 | +0.47 | -0.19 | **+0.04 ± 0.17** | **Fails:** +0.47, +0.4 allowed |
| fcpa6 wins more | -0.41 | +3.48 | +4.13 | +4.13 | **+2.83 ± 1.09** | **Fails:** 5.08 with 2.06 errors, 5 allowed |
| off6 wins more (no rule) | +1.86 | +3.86 | +3.67 | +3.84 | **+3.31 ± 0.88** | |
| **Equal rounds:** the three weak kinds | +2.50 | +2.67 | +2.38 | +2.60 | **+2.54 ± 0.15** | Holds |
| Alone among strangers | +0.11 | +0.08 | +0.03 | +0.01 | **+0.06 ± 0.02** | Holds |
| A stranger among five of it (less is better) | -0.19 | -0.26 | -0.01 | -0.18 | **-0.16 ± 0.05** | Holds |

By kind at equal time: `formula` +1.36 ± 0.17, `amateur` +2.32 ± 0.24, `learned` +3.40 ± 0.15.

**What is solid, and what is only narrow**

- **The gain at the weak tables is solid:** about +2.4, in every pair and at every kind.
- **Both attackers win more, and that is the real price.** off6 by 3.8 errors, fcpa6 by 2.6. The limit for fcpa6 is missed by 0.08, so the verdict there is narrow, but the price itself isn't an accident of that line.
- **The two failures among strangers are about speed, not about play.** At equal rounds the two files are level in every pair. In pairs 2 and 3 the trembling file made fewer rounds in the same 12 minutes (inferred: its file of equal rounds is better). In pair 1 it made 3% more. So I can't say that trembling costs speed; the machines differ from one training to the next.
- **Among strong players it brings nothing:** +0.06 at equal rounds.

**The two shares, before and after** (four pairs, equal time):

| Share of the decisions played | Without | With e = 0.005 |
| --- | --- | --- |
| Weak tables: never met | 0.066% to 0.081% | 0.054% to 0.071% |
| Weak tables: under 8 visits | 0.186% to 0.242% | 0.155% to 0.211% |
| fcpa6: never met | 0.002% to 0.003% | 0.001% to 0.003% |

So trembling repairs perhaps a tenth of very little. It wins because the file learns to expect mistakes: in the pilot it limped more, and more so with a larger e.

**With our best bot's council on top** (`council-pays-first`, 100 sessions a kind, the same cards, all four pairs, complete at 12:40 UTC): the gain left is **+2.9 ± 0.6**. The council adds 0.6 ± 0.6 more to the trembling file than to the other. So the council doesn't already take the same money. It changes nothing about the rule: the form failed.

**HELPERS DONE** (12:40 UTC): all four pairs with their council part are in `lines/` on this branch. Nothing is needed from the three helpers any more.

**Is the gap to unknown bet sizes the same in the lab and at full size?** About. off6 wins 61.4 ± 0.8 from the lab's files without a trembling hand and 54.9 ± 1.2 from the full-size file of the same tree. So most of what off6 wins doesn't go away with more training: twenty times more a situation takes off about a tenth. The stranger that plays before the flop for the attacker isn't the same in both, so this is only a rough comparison.
A trembling hand doesn't help there; it makes it a little worse. It only trains answers to moves that our tree has. Bets that the tree doesn't have need more sizes in the tree.

**What I would do with it** (an opinion): not put it into the next full-size training. The gain is only against weak players, where the council already wins 13 to 15, and the price is paid to exactly the players who look for holes. If the owner ever wants a file for weak tables only, this is a cheap dial for it, and it needs an exam of its own.

Programs: `programs/tremble_lab.rs` (one training, and how well each situation was trained), `programs/marks.patch` (counts how often each kind is played from; for the lab only), `programs/duel.patch` (the audit's exact evaluator with a second set of card tables), `programs/pair.sh` (the reading). Seeds 1,318,046 to 1,318,105; the weak kinds on numbers of the exam's tuning range given to this lab before, 1,316,699 for the pilot.
