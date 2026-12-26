# How much do opponents win who learn while they play? The plan ($0, offline)

**Asked by the owner on 26 December 2026:** "How much does performance decline when the opponents play closer to equilibrium or ADAPT to the bot?" The first half is measured (`../exam/after/RESULTS.md`, section 4 on main). This is the second half. Until now nobody at any of our tables has learned while playing.

It adopts nothing, changes no gate and gives no version a pass. Written before the first counted hand (26 December 2026, 02:31 UTC).

**Our best bot** is `big-tree` with today's council (`kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5`). The file here is the small form, `big-tree-small`, sha256 `05a2ae68...`, with the 200 card groups, built here and the same as Mark 3's to the last bit.

## Part 1: somebody who starts with nothing

ABR6, repaired (T3, `../s0/abr6/PREREG_FIX.md`), learns only by playing: it sees its own cards, the public moves and what it wins. It never sees the file. It begins with almost random moves. It sits alone against five of the same file, 100 big blinds, no rake.

- **How many hands it gets:** 10,000 (8 trainings), 100,000 (8), 1 million (4) and 10 million (2). Each training knows beforehand how many hands it has, so its steps get smaller towards the end. That is the best use of so many hands, and it is **the curve**. What the 10-million training could do on the way, after 10,000, 100,000 and 1 million hands, stands beside it: somebody who doesn't know when he will be judged.
- **Which bets:** once with the file's own bet sizes (`menu`), once with many sizes (`wide-t`).
- **Against whom:** `big-tree`, and beside it my lab file (the same tree, 60 card groups, 40 minutes of training on 4 cores), to compare the curve with.
- **How it is judged:** its play is frozen and plays 50,000 deals from all six seats (300,000 hands), the same deals for every point. The two short budgets play the first 10,000 of them, because they are far from zero. All-in equity. It plays as it learned, with its mix of moves (sampled); the end of each run also with its likeliest move only (greedy).
- **What learning costs:** what it won or lost in all hands of its training, the tries included. That is what our bot earns from such an opponent meanwhile.
- **What is read:** the curve, the first of the four budgets at which the winnings are over 0 by 2.5 errors, and from which number of hands the learner has won back what it paid. The error is the larger of two: between trainings, or by deal.
- **Added at 03:43 UTC, before it ran, step F: the same learners against the whole best bot.** The learner that had 100,000 hands and the one that had 10 million (many sizes, the first seed of each) sit against five of the best bot, council and all, and on the same cards against five of the file alone: 40 sessions of 1,000 hands each, new cards. Their play is frozen and was learned from the file, not from the bot with the council, so a loss of ours that gets smaller here may grow again if somebody learns from the whole bot. Read: what they win from each, and the difference, by session. Why it was added: their purses had shown by then that many sizes win a lot, and the question is about the bot that plays, not about its file.
- **Added at 04:21 UTC, before it ran, step H: learned elsewhere.** The learners of the lab file (many sizes, all budgets) are also judged against five of `big-tree`, on the same deals: does somebody need our bot to learn from, or is a small file with the same bet sizes enough? (Practice, one learner with 100,000 hands, 10,000 hands judged: +350 ± 40.)
- **Added at 04:41 UTC, before they ran: steps I, J and K, asked for by the manager after the first page.**
  - **I. Against the file that thinks.** The same two frozen learners (many sizes, 100,000 and 10 million hands) against five of the file with search on the flop, the turn and the river, the setting of the deciding test (`over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2@blueprint:...`, code of `claude/exam-thinker-1` at `adea43cc1`), and on the same cards against five of the plain file. It takes about 4 seconds of one core a hand (practice, 100 hands), so: 5,000 hands for the learner with 10 million, 2,500 for the one with 100,000, in sessions of 100. Errors of about 42 and 60, by session. Read: what they win from each, and the share of it that thinking takes away.
  - **J. Where the learner makes its money.** The learner with 10 million hands against the file, 100 sessions of 1,000 hands, the cards of the look above. (1) What it wins street by street: hands that are over for it before the flop; in the others, what it would win if everybody checked from the flop on; and what the betting on each street adds. (2) Its raises before the flop cut to at most 3, 3.5, 4 and 5: the first raise in big blinds, the later ones in times the bet, each alone and both together. A frozen play that is cut plays a little worse than one that learned with the smaller sizes, so these are floors.
  - **K. Which half of the hole is where.** New learners, one million hands, two trainings each (the first two seeds): many sizes before the flop and only the file's own after it (`wide-t-before`), and the other way round (`wide-t-after`). Judged as all others, on the same 50,000 deals, beside +488 ± 9 with many sizes everywhere and -19 ± 1 with the file's own everywhere. Why: **practice says that the first page's explanation is not enough.** With its raises cut to 3 big blinds and 3 times, the ten-million learner still won 298 ± 19 of its 593 ± 30 in 20,000 practice hands.
  - **L. How much of the hole is tiny bets (added at 05:10 UTC, before it ran, after practice had shown it).** (1) The ten-million learner of step J on J's cards, its bets and raises after the flop under 0.1 and under 0.25 of the pot turned into checks and calls. (2) A measuring rule around the file, `small:`: when the last bet after the flop is smaller than the smallest that the file knows there, the file's folds are cut in the proportion in which a bet of that size should be folded to less often, x(1+s) / (s(1+x)) with x the bet and s the file's smallest, both as shares of the pot, and what is cut is called. Nothing else changes. New learners against five of that, one million hands, two trainings, once with many sizes everywhere and once with foreign sizes after the flop only, judged on the same 50,000 deals beside +488 ± 9 and +257 ± 4. It is an instrument, not a version: nobody adopts it by this.
  - **M. The simplest mend for the tiny bet (added at 05:34 UTC, before it ran).** A reading rule, `read=...+tiny-check` (`ReadRules::tiny_check`, off unless named, a test beside it): the first bet of a street after the flop that lies nearer to a check than to the file's smallest bet is read as a check, by the same mapping that reads every other foreign size (`abstract_game::map_size`: "put 0 first in the menu"). Not where a check would have ended the street, and not once somebody has folded to it. No training, no new file. (1) Step G's people on step G's cards, 2,000 sessions: the plain file again (it must give the same rows), the file with the rule, with `small:`, and with both; people still, tiny, both, one-tiny. (2) New learners against five of the file with the rule, and against five with the rule and `small:`, exactly as in L: one million hands, two trainings, many sizes everywhere and after the flop only, the same deals. Read once: the change against the still people for each file; what the learner still wins, beside +488 ± 9 and +257 ± 4. Practice, 100 sessions: with the rule the tiny bets cost 4 ± 3 instead of 30 ± 3, tiny bets and big raises 9 ± 4 instead of 42 ± 4, and against people who play as always it wins what the file wins (+25.0 and +25.1). (3) Added at 05:49 UTC, before it ran: the whole best bot with the rule, against the still people, tiny and both, 100 sessions on the same cards as step G's best bot (`people.sh OUT H`). It is a proposal for whoever mends the file; nothing is adopted by it.
  - **N. The mend again, without its fault (added at 06:46 UTC, before it ran).** Rule 1 of step M had a fault (README, correction), so M's rows with it don't count and M's people were never played. Both rules are now the file's own reading, `small-bets` = `tiny-check` + `small-folds`. (1) Step G's people on step G's cards, 2,000 sessions of 1,000 hands: the plain file (it must give step G's rows again), the file with `small-bets`, with `tiny-check` and with `small-folds` alone; people still, tiny, both, one-tiny, and people who bet a fifth or a quarter of the pot instead of checking, which is above the line of `tiny-check`. (2) New learners against five of the file with `small-bets`: 100,000 hands (two trainings) and one million (two), many sizes everywhere and after the flop only, judged as all others. (3) The whole best bot with and without `small-bets` against the still people, tiny and both, 100 sessions of 1,000 hands on the same cards. (4) Does anything else change? Added at 06:51 UTC, before it ran (`others.sh`): the plain file and the mended one on the same cards at the exam's three weak kinds (tuning seed 1,316,641, sessions from 300,000 on, 1,000 sessions of 300 hands each), among five copies of the plain file (300 sessions, the rule can't fire there), and alone against the attackers wide-T (22,000 deals) and fcpa6 (100,000), seed 1,319,258. Not behind by 2 errors at any weak kind, and no attacker wins more by 2 errors. Read once. **Which form is proposed, said now:** `small-bets`, unless from the still people it wins less than the plain file by 2.5 errors on (1); then the part of it that doesn't. It is said to mend the trick if the told people cost it less than a third of what they cost the plain file.
  - **O. The narrower form (added at 07:15 UTC, before it ran, after N (1) was read).** By N's own rule `small-bets` is out: it wins 1.89 ± 0.32 less than the plain file from people who play as always, and the part that costs is `small-folds` (-3.03 ± 0.29), because ordinary people's small bets are honest. `tiny-check` alone gains with everybody. New form, thought of after that reading, so judged on fresh cards: `tiny-bets` = `tiny-check` + `tiny-folds`, the folds cut only against bets and raises that are tiny by the same border. (1) The file, `tiny-bets` and `tiny-check` on new cards (seed 1,319,259, sessions from 5,000 on, so other people too), still, tiny, both and one-tiny, 3,000 sessions of 1,000 hands. (2) New learners against five of each, one million hands, many sizes after the flop only and everywhere, two trainings, as in N. (3) N (3) with the whole best bot, and N (4) with the other tables, are played with the form chosen here. **Said now:** `tiny-bets` is the proposal if it isn't behind the plain file by 2 errors with the still people and a learner after the flop wins less from it than from `tiny-check`. Else it is `tiny-check`.
- **Settings of the short budgets:** how many hands an update takes is chosen on practice seeds against the lab file only. For 1 and 10 million it is T3's own (4,096). The rest is T3's.
  - **Chosen at 03:06 UTC, before any short run against `big-tree`:** 256 hands an update for the budget of 10,000, and 1,024 for 100,000, the best mean of the two sorts of bets. Practice, four trainings each, 5,000 deals, bb/100 from five of the lab file:

    | Budget | Bets | 256 | 512 | 1,024 | 2,048 | 4,096 |
    | --- | --- | --- | --- | --- | --- | --- |
    | 10,000 | The file's own | -110 ± 22 | -104 ± 11 | -151 ± 13 | | |
    | 10,000 | Many sizes | -181 ± 17 | -196 ± 16 | -204 ± 7 | | |
    | 100,000 | The file's own | | -52 ± 7 | -47 ± 2 | -44 ± 4 | -52 ± 5 |
    | 100,000 | Many sizes | | +188 ± 17 | +207 ± 12 | +151 ± 18 | +44 ± 12 |

    4,096 is slow for 100,000 hands, so it may be slow for a million too. That stays as planned: the figures are floors.

**What it can't tell.** Except in step F the file alone sits there, without the council. A figure is a floor: a better learner wins more. Nobody human starts from random moves, so the first thousands of hands say more about the program than about people.

## Part 2: ordinary people who learn

The folk (invented people made from 1,664 real ones, `engine/crates/folk`), with four habits that each person can turn while sitting there. `engine/crates/folk/examples/adapting.rs`.

| Habit | More of it | Less of it |
| --- | --- | --- |
| Before the flop, facing a bet | Plays on (looser) | Folds (tighter) |
| Before the flop | Raises | Calls or checks |
| After the flop, facing a bet | Calls or raises (folds less) | Folds |
| After the flop, nobody has bet | Bets (bluffs more) | Checks |

**What I assumed**

- **How far a habit can turn:** its odds times or by e, from what the person always does. That is about two spreads of how real people differ in these things. So an ordinary person can become as loose as the loosest one in forty, and no further.
- **What teaches them:** close decisions only, those that the habit's two ends would have decided differently. They see what the hand brought from there on, against folding there. Who folds learns nothing. Bets and checks, raises and calls are compared with each other. They don't study us, they don't look at our cards, and they don't talk.
- **How fast:** as far as they are sure (the difference over its error, half of that, at most all the way), and slowly at first: after 20 close decisions at most half way. That is a patient and honest learner. Real people are mostly swayed by the last big pot.
- **Everybody learns at once,** from the same bot and from each other, and they begin anew at every table.

**The control:** the same people, but a coin says what each hand has taught. They change as much by luck and learn nothing.

| Step | Who sits in the seat | Others | Sessions |
| --- | --- | --- | --- |
| **A. The main one** | Best bot, and the file alone, on the same cards | still, learning | 240 of 3,000 hands |
| | The same | coin | 120 of them |
| | The same | still, learning | 800 more of 300 hands |
| B. Finer, the file alone | The file | still, learning, coin | 4,000 of 3,000 hands |
| C. What each habit is worth to them | The file | each habit fully turned from the first hand, one way and the other | 2,000 of 1,000 hands each |
| D. Very long sittings | The file | still, learning, coin | 200 of 30,000 hands |
| E. The worst that these habits can do | Best bot, and the file | all four turned the way that C says costs the file most | 100 of 1,000 hands, new cards |

- **Added at 04:21 UTC, before it ran, step G: ordinary people who are told the learner's trick.** The learner raises almost every hand to 6 big blinds, or to about 6 times a raise that stands. So: the same people, but whoever raises before the flop raises to 6 big blinds (one more for each limper), or to 6 times the bet. `big:0:0:0:0`: nothing else changes. `big:1:1:0:0`: they also play on more and raise more before the flop, both fully turned. Against the file 2,000 sessions of 1,000 hands, against the best bot and the file 100 of them, on new cards, beside the still people. (Practice, 100 sessions: the file's winnings changed by -5 ± 3 and +6 ± 4.)
  - **Widened at 05:17 UTC, before it ran, because the learner's bigger trick turned out to be the tiny bet.** `tiny:0:0:0:0`: whoever would check after the flop bets one big blind instead; all their other bets stay. `both:`: tiny bets and big raises. `one-tiny:`, `one-both:`: only one of the five was told, the others play as always. (Practice, 100 sessions: tiny bets -30 ± 3, both -42 ± 4 against the file.) Against the file alone all eight sorts, 2,000 sessions; against the best bot and the file still, tiny and both first, then the two big ones and one-both, 100 sessions. Read once, by session, on the same cards: the change against the still people, for each bot, and what each bot still wins.
- **What is read:** what the bot wins from still people and from learning ones after 300, 1,000 and 3,000 hands with the same five, and the difference on the same cards. By session. The +41.8 of the rented job is the still figure at 300 hands with other people; here everything is compared with the still people of the same table.
- **"They cost us something"** is said if the best bot wins less from learning people than from still ones by 2.5 errors at 3,000 hands. **"They have learned it"** only if also less than from the coin's people by 2.5 errors, on the file's 4,000 sessions, where the error is small. If neither, the page says how large a loss is still possible (95%).
- With 240 sessions the error of the main difference is about 1.2 bb/100 (practice: a spread of 12 to 18 a session of 3,000 hands), so a loss of 3 to 4 is seen. At 300 hands it is about 2.

**What it can't tell.** These people turn four simple habits. A good player who studies our bot does more: other bet sizes, reads on single spots, tricks against the council. Part 1 and the attackers are the far end for that. The folk come from sittings of a few hundred hands; how they play in the 3,000th hand is stretched.

## Guesses, written before

- Part 1: 10,000 and 100,000 hands lose clearly. A million is about even with our sizes. Ten million wins, more with many sizes, and far less than the 339 of an attacker who holds the file.
- Part 2: the loss is small, under 5 bb/100 at 3,000 hands, because what a hand teaches is mostly luck.

## What it may cost, and what would show it

| Choice | What it may cost | What shows it |
| --- | --- | --- |
| Two trainings for 10 million hands | The error between trainings is itself unsure | Both values are printed |
| Our file without the council in part 1 | The whole bot might lose more or less | Step F, for learners that learned from the file |
| Four habits, one way of learning | The loss from cleverer people is larger | Step E, part 1 and the attackers |
| All five learn at once | One learner alone might get further | Not measured |

## Seeds

The block 1,319,241 to 1,319,280, `adapting` in `seeds.json`: trainings 1,319,241 to 1,319,248, the evaluation's deals 1,319,249; cards of steps A and B 1,319,250 (A from session 0, its short sessions from 10,000, B from 100,000), C 1,319,251, D 1,319,252, E 1,319,253. What a learner does (`engine/crates/abr6/examples/moves.rs`, 100 sessions of 1,000 hands, a description that decides nothing, added at 03:10 UTC): 1,319,254. Step F: 1,319,255. Step G: 1,319,256 (the file from session 1,000, the best bot from session 0). Step I: 1,319,257. Step J: 1,319,254, as the look. Step K: trainings 1,319,241 and 1,319,242, judged on 1,319,249. Steps L, M and N: as G, J and K; the attackers of N 1,319,258. Step O's people: 1,319,259. Lent for practice to whoever mends the file (README, recipe): 1,319,261 to 1,319,270. Practice, never counted: 1,319,276 to 1,319,280. People: the folk's tuning people of 1,317,857, for practice 1,317,858. The sealed people stay shut.
