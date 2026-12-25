# Weak seats: does it help to practise with real kinds of weak players? ($0)

Started on 25 December 2026, 10:39 UTC. The question is the manager's. **RESULT: open.** Nothing is launched and nothing is adopted by this.

**Like you're five.** Our bot learns by playing against itself. Everybody at that table plays well, so it never learns what to do with somebody who plays badly. Now we sit down some bad players at the practice table. We don't tell the bot who they are. It has to notice.

**Why not the trembling hand?** That one (`../tremble/`) made the others err at random. With 2% random moves the file won 10 bb/100 more from weak players, lost 1.3 to strong strangers and gave our usual attacker 8 more. Real weak players don't err at random: they limp, they call too much, they never fold a pair. So practice with their own mistakes should buy more for the same price. That is the question.

## The form

- At the start of each deal every other seat is, with chance p and for the whole hand, a weak player. It is drawn from a population of models. Otherwise it plays our own strategy, as today.
- Nobody at the table is told who is weak. After a limp a weak player is more likely, because our own strategy hardly limps.
- A weak seat learns nothing and adds nothing to the average.
- With p = 0 a run is bit for bit today's (a test holds it).

This is the restricted Nash response of Johanson, Zinkevich and Bowling (2007) and its data-biased form (2009), for six players and with several types at once.

**The population:** the council's four kinds of model (`engine/crates/council/src/models.rs`). First a kind is drawn, each with the same chance, then a random player of it.

| Letter | Kind | Players |
| --- | --- | --- |
| G | Invented formula players | 300 |
| T | Types learned from recorded hands | all types of its two files |
| D | Doubles of single real people | 16 |
| R | Hand-written amateurs | 200 |

**What is built**

1. `cfr`: another player's move can come from outside, off unless asked for.
2. `blueprint`: the bridge from a decision point of the tree to a real hand (betting so far, board, whose turn), and from a model's move to a move of the tree. A bet that isn't on the menu is read as the exam reads a real one: between two sizes by the pseudo-harmonic mapping, all in or nearly all in as the menu's all-in (`never-all-in+near-all-in`).
3. `council`: the population.
4. The lab: `programs/lab.sh` (every step) and `programs/read_weak.py` (every figure and the rule).

## What is built and checked (11:00 UTC)

| Check | Result |
| --- | --- |
| Without weak seats, and with p = 0, a run is bit for bit today's | Holds, in both number formats and on several threads |
| A player from outside learns nothing and adds nothing to the average | Holds |
| Trained against a known mixture, the trainer finds the right answer to that mixture | Holds |
| At 400 random points of this tree for each kind, 400 draws each: the moves drawn in the trainer are the shares that the model says | Holds: off by 0.94 (G), 0.95 (T), 0.80 (D) and 0.86 (R) times what luck alone gives |
| Who sits down: p, the kinds and the players each get their share | Holds |

**One thing G does by itself.** An invented player guesses its hand's place from 20 random hands, as in the council. So at one point its shares wobble around the formula (3.9 times luck). Over all points they are equal: 58.6, 31.7 and 9.7% against 58.7, 31.7 and 9.7%.

**Speed,** the pilot's trainer on 4 threads with nothing beside it, taking turns on one solver, 8 seconds a turn, two turns:

| p | Rounds a second | Against none |
| --- | --- | --- |
| 0 | 11,265 and 11,267 | |
| 0.05 | 11,604 and 10,682 | about 1% fewer |
| 0.1 | 10,504 and 10,276 | 8% fewer |
| 0.2 | 9,627 and 9,164 | 17% fewer |

**This test is kind to the weak seats.** In a real training of 12 minutes p = 0.1 costs more (measured, 11:25 UTC):

| Training | Rounds in 12 minutes | Against none | Situations met |
| --- | --- | --- | --- |
| e0, nobody weak | 9,158,611 | | 42.2 million |
| a10, p = 0.1 | 7,556,339 | 17% fewer | 57.2 million, 36% more |

I think the reason is memory, not the models: the hands go to more places of the tree, and each new place is slow to fetch. I haven't measured that apart. It stays under a third, so nothing is changed. A model is asked for one hand only, and what it knows of a street is kept while the deal lasts.

**The stranger was trained beside tests** and got 4,259,311 rounds in its 11 minutes, about half of what an idle machine makes. Decided at 11:27 UTC, before any figure: it is trained again with nothing beside it, same seed and recipe, and every file is judged against that one. This keeps the figures next to the trembling hand's.

## The pilot: the plan, written before any figure (10:42 UTC)

**The lab is the trembling hand's:** tree `six-mwi`, 20 card groups, 128 hands a deal, 4 threads, 12 minutes a training, its programs and its cards (1,318,055 among strangers, 1,318,056 against fcpa6, 1,316,699 at the weak kinds). Its files are on another machine. So the stranger (its seed 1,318,046, its recipe) and the file without weak seats are trained again here, and every figure is "minus the file without", as in its table.

| Training | Who sits there | p | Seed |
| --- | --- | --- | --- |
| e0 | Nobody weak | 0 | 1,318,296 |
| a05 | All four kinds | 0.05 | 1,318,297 |
| a10 | All four kinds | 0.1 | 1,318,298 |
| a20 | All four kinds | 0.2 | 1,318,299 |
| gr10 | G and R only | 0.1 | 1,318,300 |
| td10 | T and D only | 0.1 | 1,318,301 |

**Added at 12:25 UTC, on the manager's word:** the attacker off6 too, on fcpa6's cards, for e0, a10, gr10 and td10. Reported, no rule in the pilot.

**Judges, all on the same cards for every file:**

- Alone among five strangers, and a stranger among five of it, 400,000 deals, exact. **Each is read by itself.** Half of the difference once said +46 for a file that lost 19.
- The exam's three weak kinds, 24,000 sessions each, and the folk (invented people made from single real ones, `engine/crates/folk`, open seed 1,317,850), 24,000 sessions.
- The attacker fcpa6, 100,000 deals.
- How each file enters pots (fold, limp, raise when nobody is in).

**The honest figure.** The exam's kinds come from the same makers as G, T and R. A file that practised with a maker's players has an unfair lead at that maker's table. So the gain that counts is the mean of four readings, each by a training that never met that maker:

| Table | Read on | Because it practised without |
| --- | --- | --- |
| `learned` | gr10 | T and D |
| `folk` | gr10 | T and D (both learned from recorded hands, as the folk were) |
| `formula` | td10 | G |
| `amateur` | td10 | R |

I call it the unrelated gain. **The honest share** is that gain divided by a10's mean gain at the same four tables. For a05 and a20 the unrelated gain is their own mean gain at the four tables times that share. That assumes the share is the same at every p, which nobody has measured.

## The rule, written at 10:42 UTC, before the first figure

**1. Which form.** Among a05, a10 and a20, the one with the largest unrelated gain wins, out of those that, as plain figures,

- lose at most 0.4 alone among strangers,
- let a stranger among five of them win at most 0.4 more,
- give fcpa6 at most 4 more.

If none is left, the answer for these forms is no. One smaller p may then be tried (0.02), decided by these same figures. If that fails too, there is no reading.

**2. Is it above the trembling hand's curve?** The curve joins 0 and the trembling hand's best points by straight lines (what it loses alone among strangers, what it gains at the three weak kinds): 0.10 and 0.99, then 1.34 and 9.95. Its two smaller trembles aren't read yet. They join the curve if they lie above it. (Written again at 10:53 UTC, before any figure: the curve first also went through 0.90 and 1.60, a point far below the line, which made it easier to beat.)

> **The smaller trembles are read now (11:56 UTC, before any unrelated figure here):** 0.005 gains 2.93 and 0.01 gains 5.19, and neither loses anything among strangers (0.38 and 0.10 better, in part because the file they are compared with had a slower machine). Both lie far above the old line, so the curve now goes through -0.38 and 2.93, -0.10 and 5.19, 1.34 and 9.95. That is a much harder curve: 5.5 for no loss at all, 6.8 for a loss of 0.4.
> In four fresh pairs 0.005 gained 2.36 ± 0.15 and lost 0.16 ± 0.16 (its reading, 12:17 UTC; it failed its rule). That point lies under this curve. The curve stays where it is.

The rule itself stays: for the same loss, the unrelated gain must be at least 1.5 times the curve's and at least 1 bb/100 more. One training's luck is about 0.05 among strangers, 0.3 at the weak kinds and 1.3 for fcpa6.
The trembling hand never read the folk, so for this comparison the unrelated gain at the exam's three kinds is used.

**3. With the council on top.** Both files get the same council, the one our best bot plays with (`docs/research/runs/exam/outside/council-pays-first.json`), on the same players and cards. The idea is dead for our best bot if the unrelated gain is then under 1 bb/100, or under 2 of its own errors when that error is 1 or less. If the error is larger than 1 the answer is "not known yet", and I say how many sessions would settle it.

Only a form that passes 1 and 2 and isn't dead by 3 gets a reading with several fresh pairs of trainings. Its own rule is written before it starts.

## The first figures (11:39 UTC, half of the answer)

a10 (all four kinds, p = 0.1) minus e0, bb/100, 24,000 sessions a table, ± the cards alone:

| Table | e0 itself | a10 minus e0 | Did a10 practise with that maker's players? |
| --- | --- | --- | --- |
| formula | +27.5 | +10.8 ± 0.3 | Yes (G) |
| amateur | +9.8 | +17.4 ± 0.4 | Yes (R) |
| learned | +32.1 | +12.4 ± 0.4 | Yes (T) |
| folk | +10.0 | +15.6 ± 0.5 | Related ones (T and D) |

- **This lab matches the trembling hand's:** its file without trembling had +27.4, +9.5 and +32.3 at the three kinds.
- **These aren't the figures that count.** Those come from gr10 and td10.
- **Among strong strangers it costs little (11:55 UTC, 400,000 deals, exact):** alone among five of them a10 is 0.26 ± 0.04 behind e0 (e0 itself +2.20). A stranger among five of a10 gets 2.98 ± 0.08 less than among five of e0. fcpa6 isn't read yet.
- a10 limps first in with 19 to 23% of its hands from the first four seats, e0 with 6 to 9%. The trembling hand's file did much the same (22 to 29%).

## The unrelated figures so far (13:05 UTC; the folk, the strangers and the attackers are still being played)

Minus e0, bb/100, 24,000 sessions a table. In bold: the file never met that table's maker.

| | formula | amateur | learned |
| --- | --- | --- | --- |
| a05, all four kinds | +5.5 ± 0.3 | +10.0 ± 0.4 | +5.9 ± 0.3 |
| a10, all four kinds | +10.8 ± 0.3 | +17.4 ± 0.4 | +12.4 ± 0.4 |
| a20, all four kinds | +21.4 ± 0.4 | +27.0 ± 0.5 | +29.8 ± 0.5 |
| gr10, G and R only | +15.8 ± 0.4 | +24.0 ± 0.5 | **+15.6 ± 0.4** |
| td10, T and D only | **+6.2 ± 0.3** | **+6.4 ± 0.4** | +9.1 ± 0.3 |

- **The gain at strangers' makers is real:** +9.4 on average at these three, 0.70 of what a10 wins there.
- **a10 seems to miss rule 2 by a hair:** it loses 0.26 alone among strangers. The trembling hand's curve says 6.4 there, and one and a half times that is 9.6. The figure is 9.4. The rule stays as it is.

## The reading: the rule, written at 12:25 UTC, before its first figure, before the pilot has chosen and before any unrelated figure

**It is only played if the pilot chooses a form (rules 1 and 2) and the council's test doesn't say dead (rule 3).** `programs/form.txt` then names the form, or says `none`.

**What is read.** Four pairs of fresh trainings. A pair is three files:

| File | Who sits at its practice table | Rounds |
| --- | --- | --- |
| Without | Nobody weak | 9,000,000 |
| The form | All four kinds, the pilot's p | As many as fit in the same time on an idle machine (from the pilot's trainings), and once more after 9,000,000 |
| The form without two kinds | Pairs 1 and 3: G and R only. Pairs 2 and 4: T and D only. The same p | As the form, equal price |

**By rounds, not by the clock.** In the trembling hand's reading two of its three failures came from machines that ran at different speeds. Here a slow machine only takes longer. The price in speed stays in: the form gets fewer rounds.

**The judges,** the same cards for every file of a pair, other cards in every pair: 200,000 deals in each seating among strangers (exact), 24,000 sessions at each of the exam's three kinds, 12,000 at the folk, 100,000 deals each against fcpa6 and off6. It is read once, when all four pairs are complete.

**The error of a figure** is the larger of two: how far the pairs lie apart, which holds the luck of the trainings, and the cards alone.

**The form passes if all of this holds, at equal price:**

| | Holds if | Why |
| --- | --- | --- |
| 1. It wins more from weak players it never met | The unrelated gain is above 2.4, 2.5 errors included. Each file without two kinds is ahead at both of its unrelated tables. The form itself is ahead at every kind of table, 2.5 errors included | 2.4 is what the trembling hand won in its reading, and it failed. The unrelated gain is the mean of pairs 1 and 3 at `learned` and `folk` and of pairs 2 and 4 at `formula` and `amateur` |
| 2. It doesn't lose alone among strangers | Above -0.4, 2.5 errors included | The trembling hand's limit, kept as it was |
| 3. A stranger among five of it doesn't win more | Below +0.4, 2.5 errors included | The same |
| 4. fcpa6 doesn't win much more | Below +5, 2.06 errors included | The same |
| 5. off6 doesn't win much more | Below +5, 2.06 errors included | New: the attackers are the price to watch, and off6 bets sizes that the file doesn't know |

If one fails, the form fails. There is no second try on other seeds.

**Reported, no rule:** the form after equal rounds; the exam's three kinds for the form itself; what the attackers win outright; and what is left of the unrelated gain with our best bot's council on top (200 sessions a table).

**What a pass would not show.** The lab trains 0.02 rounds a situation, a full-size file about 0.4, and in another tree. Practice with weak seats changes the game itself, so neither the gain nor the price should fade with more training, but nobody has measured that.

**One program does a pair:** `bash docs/research/runs/trainer_hands/weak_seats/programs/pair.sh 3` (for pair 3) from a checkout of `claude/weak-seats-1`. **READY FOR HELPERS (13:05 UTC):** tried from a clean copy with tiny sizes, to the end, with the council. Pairs 1 to 4 are free; none runs here.

- It needs 4 free cores, 15 GB of memory and 30 GB of disk. It builds, trains its own stranger and the first file (about 30 minutes), and then waits for `programs/form.txt` on this branch.
- If that says `none`, it stops, and half an hour of a machine was all it cost.
- It commits and pushes nothing. When a pair is complete it leaves `lines/pair-3.json`, which I need, unread.
- **Whether the pilot will choose a form isn't sure:** see the figures of 13:05 UTC below.

## Trade-offs (safeguard 1)

| Choice | What it may cost | How it is seen |
| --- | --- | --- |
| Weak seats make a round slower, so fewer rounds in the same time | A few tenths of a bb/100 | Files are compared at equal time. The rounds a second stand on this page |
| A lab file is trained about 0.02 rounds a situation, a full-size file 0.4 | Unknown | Not seen here. The gain comes from another game, which more training doesn't undo, and neither does it undo the price |
| The invented and the doubles guess a hand's place from 20 or 80 random hands, as in the council's play-outs | They play a little noisier than their formula says | A test measures it |

**Seeds.** 1,318,296 to 1,318,345 (`docs/research/seeds.json`, `weak-seats`). The weak kinds' players: 1,316,699 for the pilot, 1,316,666 for a later reading. The folk: 1,317,850 for the pilot, 1,317,845 for a later reading.
