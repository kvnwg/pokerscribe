# The road to full search on `big-tree`

25 and 26 December 2026, $0. Nothing here adopts a version or changes a gate, and nothing paid is started from here. ± is one standard error, wins are bb/100 (big blinds per 100 hands).

**The question:** what is the fastest and cheapest road to full search (flop, turn, river; pots of two first, bigger pots after that) on `big-tree` that wins against strangers, not only against copies of ourselves, and what does each step cost?

**Since then: the road's bot passed its exam on 26 December 2026, 22:05 UTC.** The bot that thinks on the flop, the turn and the river (`D`) was held against the one that thinks on the last card only (`C`), which had passed half an hour before. `D` wins +2.11 ± 0.16 more than `C` among strong files, +1.94 ± 0.18 at the three strangers' tables alone, and +0.73 ± 0.28 at the weak tables. No limit was broken. Over the bot that doesn't think it wins +3.85 ± 0.30 at the outside bot's table (this page's own test had said +2.25 ± 0.47, before the bot also stayed near its book; both think in pots of two only). The nearest limit is the weak table `formula`, and a finer count of it is read tonight. The owner's word on what follows a pass stands in `docs/research/MANAGER.md`, and the manager carries it out. The verdict: `docs/research/runs/exam/thinker/RESULTS_D.md` (still on the branch `claude/exam-thinker-1`). This branch's machine played its share of both exams, rows in `docs/research/runs/exam/thinker/kit/`.

## In very plain words

Our best bot learned its whole play beforehand. At the table it only looks things up in one very big book. The strongest bots in the world have such a book too, but they also **stop and think**: this hand, these bets, what now? Ours can't do that yet on the flop and the turn.

- **What was missing?** To think about the flop, you need a feeling for how the hand will go on after it. We had that only as a second, huge book: 304 GB, made by a rented machine in half a day for about $20, and again for every new bot.
- **What is new?** The second book isn't needed. The bot deals itself a hundred random endings and plays them out in its head with its own first book. That costs nothing beforehand and works on our real best bot, on an ordinary free computer.
- **Does it think well?** Yes. On 21 real flops a perfect opponent could take 10 of every 100 chips in the pot from the book's play, and 2 from the thought-out play.
- **Does it win more from strangers?** **Yes, from the one strong stranger we could ask.** Among five of the outside bot, somebody else's program, our bot wins 2.25 ± 0.47 big blinds more per 100 hands when it thinks than when it only looks things up. Without thinking it loses about 1.2 there, so with it it should be about 1 ahead (1.0 ± 0.5, not quite certain).
  The rule was written before anybody saw a hand, and all rows were opened at the same moment.
- **Does it lose anywhere?** Not that we could see. It also wins more from our own stranger and from the weak players who learned from real people, and probably from the formula players. At the third weak kind, the amateurs, the figure is about zero, and so rough that a loss of 2 or even 3 can't be ruled out.
- **Do attackers find new holes?** Our two usual ones don't. They know our bot, thinking included, and try to hurt it, and they win much less from it when it thinks. They look only a little ahead, so a cleverer attacker could still find something.
- **What holds it back?** It believes that everybody plays like its own book. Told how the outside bot really plays, it would win 8.7 instead of 3.0 on the same hands. So the next big step isn't thinking longer, it is a better guess of what the others hold.
- **How long does it think?** About 6 seconds a decision on one core of a busy computer. In five of six hands there is nothing to think about, because a pot of two doesn't come up or our bot isn't in it. In the others all its decisions together take 12 seconds in the middle case and more than 40 in one of twenty.
- **What did it cost?** Nothing. The next step is the exam that decides whether we adopt it. It is built for free machines too (section 4).
- **What this isn't:** no adoption, and no proof about strangers in general. It is one strong stranger. A much simpler thinker wins about as much from him.

## The result: yes

Opened on 26 December 2026 at 09:00 UTC, all five judged rows together, by `programs/verdict.py`, which was written before. Every row is `big-tree` with search against `big-tree` without it, in the same seat, on the same cards. bb/100, ± one standard error.

| Table | Hands | **Full search** | River search alone | Full minus river | Full search, two errors below |
| --- | --- | --- | --- | --- | --- |
| **Five of the outside bot (decides)** | 40,000 | **+2.25 ± 0.47** | +1.18 ± 0.45 | +1.07 ± 0.52 | +1.31 |
| Five of our own stranger (brake) | 20,000 | +1.70 ± 0.60 | +0.24 ± 0.56 | +1.46 ± 0.75 | +0.49 |
| Weak players, formula (brake) | 9,000 | +2.64 ± 1.41 | +0.68 ± 0.95 | +1.96 ± 1.47 | -0.19 |
| Weak players, amateur (brake) | 9,000 | -0.45 ± 1.50 | -0.53 ± 0.86 | +0.08 ± 1.47 | **-3.46** |
| Weak players, learned (brake) | 9,000 | +5.48 ± 1.03 | +0.44 ± 1.02 | +5.05 ± 1.12 | +3.43 |

**By the rule of `PLAN.md`: YES.** The deciding table is 4.8 errors above zero (2.5 asked) and above +1, full search is ahead of the river's search, and no brake is below zero by 2.5 errors.

**Four things that belong beside it** (asked for by the reviewer before anything was opened):

1. **It is a yes about one stranger: it wins against the outside bot.** At the same table with the same file the audit's quick thinker wins +3.13 ± 0.37 and costs almost no thinking. Full search has the smaller figure, by 0.88 ± 0.60. That isn't clear enough to call it worse. So thinking pays there, but nothing shows that full search is the best way to think.
2. **The brakes are blunt, and shorter than planned** (9,000 hands a weak kind, not 20,000). A loss of 2, which the exam refuses, isn't ruled out at **amateur**. It is at `formula` and `learned`.
3. **The check against the plain chips is rough.** At the deciding table the chips say -0.90 ± 3.95, 0.8 errors from the forks. A gap under about 12 wouldn't have been seen. What speaks for the counting are its exact checks on small games and its review, not this.
4. **Full minus river is 2.1 errors above zero.** The rule asks only for more than zero, and two equal bots would pass that half the time. So it is likely that the flop and the turn earn something there, not certain.

**Does it hang on one machine or a few lucky tables?** No. The three machines say +1.91 ± 0.88, +1.94 ± 0.76 and +3.01 ± 0.80. Without the best and the worst hundredth of the table numbers it is +1.85 ± 0.32.

**One row to keep an eye on:** at `formula` the plain chips lie 2.7 errors above the forks (+19 ± 6 against +2.6), just inside the limit of 3. Over all ten rows with ordinary tables the gaps are as large together as luck makes them (sum of squares 13.5 for 10). If the chips were right, search would win more there, not less.

**The errors are larger than reckoned:** a hand spreads by 0.94 big blinds at the deciding table, not 0.7, so the error is 0.47 and not 0.35. The yes doesn't need the smaller one.

### Where it wins

| Table | Flop | Turn | River | River search alone, on its river |
| --- | --- | --- | --- | --- |
| Outside bot | +0.40 ± 0.12 | +0.98 ± 0.17 | +0.87 ± 0.42 | +1.18 ± 0.45 |
| Our own stranger | +0.31 ± 0.11 | +1.29 ± 0.26 | +0.09 ± 0.53 | +0.24 ± 0.56 |
| Formula (10,000 hands) | +2.69 ± 0.68 | +0.98 ± 0.71 | -0.90 ± 0.63 | +0.97 ± 0.88 |
| Amateur | -0.63 ± 0.30 | +1.33 ± 0.68 | -1.15 ± 1.27 | -0.53 ± 0.86 |
| Learned | +3.15 ± 0.59 | +1.77 ± 0.53 | +0.56 ± 0.65 | +0.44 ± 1.02 |

**The turn is the only street whose figure is above zero at all five** (clearly at three). On paper the flop and the turn held 63% of what search repairs. At the deciding table they bring 1.38 of 2.25.

### What the other rows explain

| Row | Hands | Full search | River search alone | What it says |
| --- | --- | --- | --- | --- |
| **`told`**: it knows the outside bot's true chances | 12,000 | **+8.69 ± 0.82** | | On the same hands `full` wins +3.01 ± 0.80. **The wrong guess costs 5.68 ± 0.89 there**: 1.07 ± 0.26 on the flop, 2.53 ± 0.44 on the turn, 2.08 ± 0.70 on the river. Nobody has this at a real table |
| Among five copies | 6,000 | +5.48 ± 0.99 | +2.74 ± 0.99 | Where the guess is right it wins more than twice as much |
| A coarse lab file in the seat, among the outside bot | 16,000 | +4.94 ± 0.76 | +1.97 ± 0.69 | The worse the file, the more there is to repair |
| The outside bot's file in the seat, among our stranger | 17,000 | +0.61 ± 0.78 | -1.20 ± 0.64 | On somebody else's fine file nothing is shown |
| The attacker `fcpa6` against five of it | 10,000 | he wins **45.3 ± 3.9 less** than from five of the file | | Thinking closes holes that he finds. He looks only a little ahead |
| The attacker `wide-t` against five of it | 200 | he wins 291 ± 52 less | | The same, very few hands |
| The turn solved to its end, against the test's shortcut | 1,000 | 2.19 ± 1.29 less | | Far too few hands. That the shortcut costs something isn't shown |

**Thinking time** (three machines, four tables at once on 4 cores): 5.7 s a decision on average. It thinks in 17% of the hands; all decisions of such a hand together take 12 s at the median, 41 s at p95, 71 s at p99, and 557 s in the longest. A bot at a real table would need a limit. The rows don't hold single decisions, so p95 of one decision isn't known.

**The rows** lie packed under `rows/` on the branches that played them: `outside` on `claude/exam-four-1` (numbers 0 to 699), `claude/better-reading-1` (700 to 1,399) and here (1,400 to 1,999, with `told` and `slow-turn`), the stranger on `claude/search-road-lines-1`, the weak kinds on `claude/gifted-hypatia-gvgjrh`, the two other files on `claude/many-cores-1` (still playing), copies and attackers on `claude/search-road-lines-2` (`wide-t` still playing). What the programs printed at 09:00 UTC is in `results/`.

**What isn't read here:** D and D2, two versions that hold back moves which the file hardly makes. They have rules of their own (`claude/anchored-1`), and their rows on this branch are still unopened.

## 1. Leaf values for `big-tree`

Search on the flop stops at the turn card. For "the hand goes on from here" it needs a number for every pair of hands: the leaf value. Until now these numbers came from tables on disk, made for each file by a paid job.

| Way | On the disk | Making it, once | One flop, thinking time | What a perfect opponent wins from the flop's play |
| --- | --- | --- | --- | --- |
| **(a) Today's tables, all of them** | 304 GB | 10 to 13 hours, $17 to $20 (reckoned) | 1.1 s on 4 busy cores | On a lab file 4.3 ± 0.5%, where the values on the spot give 2.1 ± 0.1% (below) |
| (a2) The same in half precision | 152 GB | the same | the same | +0.35 ± 0.77 worse in an old match, so not seen |
| (b) Half as many card groups | 76 GB, half precision 38 GB | about 3 hours, $5 (reckoned) | the same | not measured |
| (b2) Only the starts that training reached | about 107 GB on the lab file's count (35 of 100) | about a third | the same | the same, but the rest is checked down |
| (c) Solve the turn and river to the end inside the flop | 0 | 0 | hours (reckoned: 48 turn cards times 14 to 31 s, for every end of the flop) | the best there is |
| **(d) On the spot: play the file out on a few drawn cards** | **0** | **0** | 2.7 s on average over 21 flops on 4 busy cores, 8.8 s the longest | **2.3 ± 0.1%** (the file's own flop: 10.3 ± 0.7%) |

### Which setting, measured on `big-tree` itself

21 real flops in pots of two, from play among copies. A perfect opponent's win from the flop's play, in % of the pot, judged with every pair of hands on 490 drawn turn and river cards. The rule for choosing was written first (`programs/settings_rule.md`); it asked for 24 flops, the clock stopped at 21.

| Setting: cards / partners / classes of hands | A perfect opponent wins | Against the finest | Time beside the test setting's |
| --- | --- | --- | --- |
| The file's own flop, no search | 10.27 ± 0.73 | +8.53 ± 0.77 | none |
| Search with every end checked down | 14.58 ± 0.61 | +12.84 ± 0.65 | 0.2 times |
| 98 cards, 2 partners, 200 classes by cards (my first setting) | 4.82 ± 0.37 | +3.08 ± 0.26 | 0.6 times |
| 98 / 8 / the file's own groups | 3.18 ± 0.15 | +1.44 ± 0.09 | 0.6 times |
| 98 / 8 / 200 by spread | 2.98 ± 0.25 | +1.24 ± 0.14 | 0.9 times |
| 98 / 8 / 60 by cards | 2.69 ± 0.18 | +0.96 ± 0.10 | 0.7 times |
| 98 / 8 / 60 by spread | 2.51 ± 0.17 | +0.77 ± 0.07 | 0.7 times |
| **98 / 16 / 60 by spread: plays the test** | 2.25 ± 0.14 | +0.51 ± 0.06 | 1.0 times |
| 490 / 2 / 60 by spread | 2.28 ± 0.15 | +0.54 ± 0.06 | 1.1 times |
| 490 / 8 / 60 by spread | 1.92 ± 0.10 | +0.18 ± 0.05 | 2.2 times |
| 490 / 8 / 200 by spread | 1.74 ± 0.12 |  | 2.7 times |

- **What counts is how many meetings of two hands are drawn for each cell of the table**, not on how many cards. Too few leave the cell to luck, and the solver then plays against that luck. The independent reviewer found this on another file and stopped my first setting (`REVIEW_1.md` on `claude/weak-seats-1`).
- **The judge's floor** is about 0.6: it plays against its own luck too. So the true figures are a little lower. The order isn't touched.
- **What no setting can win back:** the leaf takes both players to go on like the file, or one of three leanings of it. In a small game solved to its end the reviewer found that this costs about 1.1 ± 0.2% of the pot, and that four fifths of the file's loss are still repaired.
- **After a bet size the file doesn't know**, the leaf used to play with the file's stacks. Now it plays with the real ones (the reviewer's patch, 0.6 ± 0.1% of the pot on 16 such flops).
- These figures are the worst case, against a perfect opponent. They say which setting is better. They don't say how many bb/100 it is worth.

### Against the tables' own answers

The big tables were never made for `big-tree`. So both ways were tried on the lab file `base.bps` (60 card groups, 40 minutes of training), on the same six real flops (seed 1,318,921), with the same judge:

| Way | A perfect opponent wins, % of the pot | A flop, on 4 busy cores |
| --- | --- | --- |
| The file's own flop | 14.94 ± 1.89 | none |
| Today's tables, 400 deals a cell | 4.28 ± 0.45 | 1.1 s, after building the tables |
| The same, but nobody may lean (one way of going on instead of four) | 8.12 ± 0.84 | 0.9 s |
| On the spot, `98/8/s60` | 2.29 ± 0.13 | 3.3 s |
| **On the spot, `98/16/s60` (plays the test)** | **2.14 ± 0.12** | 5.6 s |
| On the spot, `490/8/s60` | 1.79 ± 0.16 | 12.7 s |

**The values on the spot aren't a cheap copy of the tables, they are better:** 2.1 ± 0.4 points of the pot, on each of the six flops. A table cell is an average over every board of the game, and all hands of a card group share it. On the spot the values are made for this one flop. What it costs is a few seconds more a flop.

What this can't say: the file has 60 card groups, `big-tree` 200, and finer groups should make the tables better. Six flops are few, though all six point the same way.

- **Does the trainer's six-fold speed-up of 24 December help the tables?** By reading the code, no. That speed-up came from threads that no longer fight over the same rows. The table job never shared rows: each piece adds up its own sums. Not measured.
- **Where the prices in (a) come from:** R4's job was measured in a dry run and reckoned at 45,999 starts, 249 core hours, 5.0 hours, $7.64. `big-tree` has 118,590 starts of the turn with two players (counted, `leaf_ways count`) and more decisions behind each.
- **The turn needs help too.** Solved to the end of the hand it took 14.9 s in a check on 4 busy cores. `live-turn=CARDS/PARTNERS/CLASSES` stops it at the river card with the same kind of values. What the shortcut gives up, by the reviewer's strict judge on six turns of another file, in % of the pot: the full solve 0.6, `48/400/s200` 1.1 ± 0.2, `48/16/s60` 1.4 ± 0.2, the file 8.9 ± 1.5.
  **The test plays `48/400/s200`:** 1.76 core seconds a hand instead of about 2.5 with the full solve, so that 40,000 hands fit into the night. A row of the test plays both on the same hands. My own, weaker check couldn't see this cost, and its rule was dropped (`programs/settings_rule.md`).

## 2. The weak point: what search believes about the others' hands

**Which guess it uses.** Everybody starts with every hand. At each move of another player, each hand is weighted by how often **our own file** makes that move with it. A strange bet size is read as a mix of the two nearest sizes our file knows. In the rounds that search played itself, our own hand is
weighted by what the search really played. Then the others' hands are mixed with 20% "could be anything".

**After a street that search solved itself** the others' hands are still weighted by our file's own play, for an odd size by its mix of the two nearest sizes. The solve's answer for the size that was really bet is used for our own hand only (`Over::ranges` in `engine/crates/search/src/over.rs`). Inside one street the question doesn't come up: the street is solved again from its start,
with the real size in the tree. Weighting the others by the solve would be another guess ("he plays well against us" in place of "he plays our file"). It isn't built and nobody has tried it.

**So a stranger is read as if he played our file.** Among copies that is right, among strangers it is wrong.

| What is known | Figure | Where |
| --- | --- | --- |
| What the wrong guess costs river search | 0.6 to 5.2 | the truth test, `../search_next/river/truth/RESULTS.md` |
| With the true hands known, search on a coarse lab file wins over it | 1.1 to 6.0 | the same |
| With the true hands known, search on the outside bot's fine file wins over it | 0.2 ± 0.2 at `learned`, 1.3 ± 0.3 among strong files | the same |
| Three better guesses for the river | all failed | `../search_next/river/better/RESULTS.md` |

**Why did full search hold up among strangers in the lab (X32), when river search didn't on the outside bot's file?** Not because of the guess: that is the same. The two tests had different **files in the seat**.

- X32's file had 10 card groups and a short training. It plays badly after the flop, so search had much to repair, more than the wrong guess costs. River search on such a file wins among strangers too (+1.8 ± 0.3), and among five of the outside bot (+2.2 ± 0.5).
- The outside bot's file has 200 groups and a long training. On its river little is left to repair (0.2 to 1.3 at the very most), and the wrong guess eats it.
- **`big-tree` lies between the two, nearer the good end.** At first I expected it to be like the outside bot's file, because it is trained as long. The river's truth test read tonight says otherwise (`../search_next/river/truth/BIG_TREE_RESULTS.md`, on the manager's branch): today's river search wins 1.35 ± 0.27 at `learned`, 1.36 ± 0.33 at `formula`,
  0.99 ± 0.54 at `amateur` and 2.29 ± 0.30 among copies. With the others' true hands it would be 2.47, 5.49, 6.31 and 3.22. So the wrong guess costs about 1 among copies and at `learned`, and 4 to 5 at `formula` and `amateur`.
- **At the table that matters here, five of the outside bot, it costs the most of all strong tables:** today's river search wins 1.04 ± 0.26 there, with their true hands it would win 5.11 ± 0.30. **The wrong guess costs 4.07 ± 0.18.** Two things follow. There is a lot to win from strangers on this file, unlike on the outside bot's own. And a better guess may be worth more
  than a better search. The row `told` of the lab test asks the same for the flop and the turn.
- **A surprise at the same table (02:18 UTC):** the quick thinker of the audit (`think:`, it plays every move out 50 times and shifts the file's chances toward the better ones) wins **+3.13 ± 0.37** on `big-tree` among five of the outside bot, nearly all of it on the river (+3.15 ± 0.30). Its chips agree: +3.39 ± 1.24 on the same 500,000 hands
  (`../exam/thinker/results/`). That is about three times what today's river search wins there. **It is no candidate as it stands:** it believes even more firmly that everybody plays our file, it lost 10.62 ± 0.68 against a stranger on R+, and what an attacker takes from it isn't known. But it says that small steps away from the file, toward what wins, may suit a wrong guess
  better than a fresh solution of the whole river. That is an idea for the search for a better guess, not a result about full search.
- **The test's answer for all three streets (09:00 UTC):** with the outside bot's true chances full search wins 8.69 ± 0.82, with our guess 3.01 ± 0.80 on the same 12,000 hands. **The wrong guess eats 5.68 ± 0.89, two thirds of what is there.** The turn suffers most. No other step on this page is worth as much as a better guess.
- **The flop and the turn come on top.** On paper they hold 63% of what search repairs. In the test they brought 1.38 of 2.25 at the outside bot, 61%.

**Is X32's +4.33 ± 1.69 worth believing?** As "search helps a coarse file among strangers", yes: 2.6 errors, and river search has shown the same with a much smaller error. Its size, no: with its 16 pairs of trainings as the unit the error is 1.9, two of its four strangers gave nothing (0.0 ± 4.2 and -1.1 ± 3.5), the file was
coarse, and no attacker played. For `big-tree` it says next to nothing. The test below does: +2.25 ± 0.47.

**What could still make full search fail in the exam:**

1. The gain is smaller than the exam can see (its chips are noisy, and search is slow). The new way of counting only the forks takes most of that away (section 4).
2. One kind of player beats it clearly. In the test the amateurs are the ones to watch. The small stranger did it to R4's river (-1.74 ± 0.39). The more a file's play is unlike ours, the worse the guess.
3. The attackers. In the test's short rows both win far less from full search than from the file, so this is unlikely now.
4. The council: its weak-player models were priced against the file. With search under it they have to be measured again.

## 3. The lab test

The plan with its rule is `PLAN.md`, written before any counted hand. The result stands at the top of this page. In short:

- **Who:** `big-tree` itself, with and without search. **One table decides alone: five of the outside bot's file**, somebody else's program, tree, sizes and card groups. It is the only strong stranger here.
- **Four brakes:** a stranger of our own making (other card groups, 40 minutes of training) and the three weak kinds. They can hold a yes back, they can't make one. Copies, two other files in the seat, two attackers and other settings only explain.
- **Where:** free machines with 4 cores, in one night, $0. Counting only the forks (`../exam/thinker/README.md`) made that possible: in plain chips the same answer would take about a hundred times as many hands.
- **How sharp:** 40,000 hands at the table that decides, an error of about 0.35 by the reckoning before (it became 0.47). A search that truly wins 2 gets its yes nearly always, 1.5 in 92 of 100 cases on the first reading, 1 in 50. One that wins nothing gets a yes in fewer than 1 of 100.
- **Yes:** at least 2.5 errors above zero **and** at least +1 at the outside bot, no brake 2.5 errors below zero, and more than river search alone wins there.
- **No:** 2.5 errors below zero, or +1 is out of reach (the figure plus 2 errors is under it), or the flop and the turn add nothing to the river.
- **Neither:** the same table once more on fresh hands, both halves together at 2.8 errors. Then it is over. A brake that trips gets the same second look.

What follows from each answer (written before; **it is the first row**):

| Answer | What it means | What next |
| --- | --- | --- |
| **Yes** | Search on the plain file wins against one kind of strong stranger | Steps 3 to 5 of section 4, each with its own yes from the owner. The turn solved to its end can be put back there: it can only play better |
| **Level** | If it wins, it wins less than about 1 | Not worth a searcher that costs seconds a decision. The way on is a better guess of the others' hands, not a faster search |
| **No** | The wrong guess costs more than search repairs, even on `big-tree` | The road ends here until the guess is better |

**What wasn't in it:** attackers didn't decide, and the council wasn't there. Both are in the exam.

## 4. What the real thing costs

**What thinking costs, measured on `big-tree` itself** (`big-tree-small`, sha256 05a2ae68...) on practice hands among five copies. The quick setting is mine (430 hands, one core, other programs beside it), the test's setting is the manager's (38 hands, 17 decisions, a free machine):

| | The test's setting: `98/16/s60`, turn `48/400/s200` | A quicker one: `98/8/s60`, turn `48/8/s60` | River search |
| --- | --- | --- | --- |
| A decision | about 4 s on one core, some flops 9 to 17 s | 1.3 s | 0.01 s |
| A hand, all its decisions together | 1.8 s | 0.6 s | 0.005 s |
| Memory | 3.4 GB, no tables | 3.4 GB | the same |

**The steps to a searching bot that may be adopted.** "Reckoned" means worked out from measured prices, not run. Every paid step waits for the owner's own yes. The audit's plan keeps $20 to $45 for this road.

**After the yes (26 December, 09:00 UTC): steps 3, 4 and 5 are one exam now, and it costs $0.** The kit of `claude/exam-thinker-1` (`../exam/thinker/kit/README.md` there) plays thinking and the council in one bot against strong files, the three weak kinds, the other seating and both attackers, on free machines. By its own reckoning the verdict takes 16.5 hours on 10 machines or 8.6 on 20.
The owner decides whether and when it runs, and which form of thinking sits it (`full`, D or D2, by the rules of `claude/anchored-1`). The table below shows the road as it was priced before.

| Step | Machine | Time | Price | What it answers | What there stops the road |
| --- | --- | --- | --- | --- | --- |
| 1. Leaf values for `big-tree` | none | none | **$0**, instead of $17 to $20 | Nothing to buy: they are made at the table | |
| 2. The match among strangers (section 3): **done, yes** | seven free machines | one night | **$0** | Does search win against players who aren't copies of us? | The rule's "no" |
| 3. Search and the council in one bot, on `big-tree`, at the weak kinds | free machines, or a lab job | a night, or half an hour | **$0**, or about $1.10 | Do the two gains add up, or do they get in each other's way? Our best bot has a council, so search alone isn't what would play | Together they win less than the council alone |
| 4. Attackers against five searching seats: `fcpa6` and `wide-t` | the 64-core machine | 1 to 3 hours | **$3 to $9** (reckoned: the old way was priced at $8.88 for `S_off`; the new counting should be cheaper, its trial with attackers runs tonight) | Does thinking open a hole? | An attacker wins clearly more than from the file |
| 5. The exam for a bot that thinks | the 64-core machine | 1 to 3 hours | **$5 to $10** (the goal of the page that builds it, `../exam/thinker/README.md`; it needs the owner's yes to a new way of counting) | May it be adopted? | It fails |
| **All of it** | | **two to three days, mostly waiting for a yes** | **$8 to $20** | | |

**What isn't in it:** pots of three and more, and search before the flop (section 5).


## 5. After that: what a world-class version still needs

| What is missing | What is known | The next step, and what it costs |
| --- | --- | --- |
| **A better guess of the others' hands** | The biggest gap of all: 5.68 ± 0.89 at the outside bot (`told` against `full`) | Not in this plan. The guess has to learn from what a player really did, or search has to trust it less where it is unsure. $0 to try, with `told` as the measure of what is left |
| **Pots of three and more** | On paper they add nothing among strong files on the river (+0.04 ± 0.02), but a lot at tables of callers (+5.8 ± 2.4). In chips the built version gave +2.32 ± 1.02 on R+. It once lost 24 ± 7 with a bad setting, and a ban stands until four points are shown (`../search_next/river/BAN.md`) | The values on the spot carry over: a player's chance to reach an end is still a turn factor times a river factor, only with three players and 64 versions instead of 16 (an idea, not built). First the ban's four points on the lab file, $0 |
| **Search before the flop against sizes never learned** | The outside bot's whole lead over `big-tree` (1.23 ± 0.10) comes from such sizes, 73% of it before the flop. **So nothing in this plan touches most of that lead.** Could search answer them instead of a bigger tree? Another session is measuring exactly that tonight (`preflop_search`, branch `claude/trainer-average-1`): a built search (`pfsearch:`) takes 94 ± 6 away from an attacker with many sizes, but reached only 41% of the decisions after a foreign size, because the rest had three or more players | Wait for that page. If it closes half the hole, it is worth more than everything after the flop |
| **Search together with the council** | Council and river search in one bot weren't shown to add up. The council compares a player with our file, so a searcher under it changes who looks like "one of us" | Simple rule first: the council's move where it has one, else search. The new way of counting can price both on the same hands, $0 on the lab file |
| **Thinking time a decision** | With the test's setting a hand costs about 1.8 s of thinking on one core, all its decisions together. Pluribus took 1 to 33 seconds a decision on 28 cores | Time isn't the limit now. More of it can go to three things: more drawn cards, the turn to its end, all hands instead of 200 classes. Each can be priced one by one |
| **How to show strength at that level** | The best known bots can't be played. Beating our own files says little | Three yardsticks: `PIR-1.0`, a bot by Pluribus's published method at our size, built by ourselves (`ROADMAP.md`, section 6); the outside bot's biggest file, about half a point stronger than the one we have by its author's word, about $5 to fetch and shrink; and the outside bot **with our search on top**, which since tonight can sit at a table as an opponent |

## The manager's five points of 23:26 UTC

| Point | What I did with it |
| --- | --- |
| 1. Flop and river without the turn as an arm, or show that the turn got cheap | Shown: the turn takes an eighth of the time now (section 1). So the arm is left out. The program can play it (`streets=flop+river`) |
| 2. Pots of three as a third arm | Left out tonight. The values on the spot exist for two players only, the older version needs tables for its flop, and its ban stands until four points are shown (`../search_next/river/BAN.md`) |
| 3. A better reading of the others, a blind share that grows | In, as the last row of the test (`guess`): four blind shares on the same hands among the outside bot, one of them larger after an odd bet size. It explains and decides nothing. Reading big pots by the plain file is left out: it is what search does already, by the file under it |
| 4. How good is search on the real file, no file names in the script, the small form | In: section 1 is measured on `big-tree` itself in its small form. The script takes all files by name from outside |
| 5. The faster 32-bit solver | Left out. Time doesn't decide: most of a flop's time goes into the values, not into the solve (section 1) |

## Seeds

Block 1,318,911 to 1,318,960, "search-road", in `docs/research/seeds.json`, registered before the first counted hand.

| Seeds | Use |
| --- | --- |
| 1,318,911 | training the lab file to try programs on (10 card groups) |
| 1,318,912 | training the lab file that gets search (60 card groups) |
| 1,318,913 and 1,318,914 | training the stranger, and its own card groups |
| 1,318,921 to 1,318,925 | comparing ways to get leaf values |
| 1,318,931 to 1,318,942 | the lab test, a seed a row (`PLAN.md`) |
| 1,318,951 to 1,318,960 | practice and speed, never counted |
| the rest | held |
