# What do opponents win who learn while they play?

The owner's question of 26 December 2026: "How much does performance decline when the opponents play closer to equilibrium or ADAPT to the bot?" This page answers the second half. $0, offline, nothing is adopted by it and no gate changes. The plan with everything that was written before: [PLAN.md](PLAN.md).

**26 and 27 December 2026.** The curve was read at 04:24 UTC on the 26th, the whole best bot with its council at 05:07, ordinary people who are told the trick against the file at 05:27. The mend of the tiny bets was read at 08:35, the whole best bot with it at 09:39. Ordinary people who learn by themselves were read against the file at 13:17, and what each habit is worth at 13:24. The same against the whole best bot (step A) was read on the 27th at 02:54, the big raises (step R) and the worst that these habits can do (step E) at 03:27, the file that thinks (step I) at 05:08, the learners of the lab file at 06:39, today's best bot (step T) at 07:19. On the 28th at 03:36 the first who learned from a bot that thinks (step U), at 06:20 the two settings of the thinking (step V), at 09:57 today's best bot with a rule that rests after strange bets (step W), at 19:39 what such resting costs at the exam's tables (step X). On the 29th at 08:28 the second who learned from a bot that thinks, starting from nothing (step U). **With that every step of the plan is read.**

**Which bot is meant.** "The best bot" on this page is the one of the morning of 26 December: `big-tree` with its council. Since then it has got three more things, each with the owner's yes: `tiny-first`, the mend for big raises (`big-raises.patch`), and since that evening it thinks the hand through on the flop, the turn and the river (`../exam/thinker/FROZEN_EVERY_STREET.md` on main). That one is called today's best bot here, and steps T, U and W are about it. Since the evening of 27 December the same bot stands on a new strategy file, `five` (`FROZEN_FIVE.md` there). That file isn't on this machine and nothing here was measured with it; the words in its name that this page is about are the same.

## The answer so far

**Somebody who starts with nothing, never sees our file and only plays against it beats it badly after about 100,000 hands, if they may bet any size. With the bet sizes that our file knows, they don't beat it even after ten million hands.**

**With today's council the bot loses far less to the one who learned for 100,000 hands, and still a lot to the one who learned for ten million** ([below](#with-the-council)).

**Nobody needs our bot to learn this.** Who practises against a small file of their own with the same bet sizes, 40 minutes of training on four cores, then wins as much from ours: 486 ± 9 after a million hands, where the one who learned from ours wins 488 ± 9 ([below](#learned-elsewhere)).

**Today's best bot beats the learners that beat our file.** The one with ten million hands loses 316 ± 55 to five of it, on the same cards where he wins 562 ± 56 from five of the file. He had never met it ([below](#todays-best-bot)).

**Somebody who starts from nothing against our file that thinks doesn't get there in 100,000 hands: he loses 38 ± 11 to it and 42 ± 11 to today's best bot.** The same 100,000 hands against the plain file make a winner of 247 ± 19. What he learned is to stay out of the way ([below](#somebody-who-starts-from-nothing)).

**And when the one with ten million hands goes on learning against our file that thinks, 100,000 hands more, he gets to about even, not ahead.** He then loses 19 ± 21 to it, where he lost 204 ± 38 before, and 49 ± 22 to today's best bot. While he learned he paid 216 ± 11 bb/100. Against the file with `tiny-first` that doesn't think, the same 100,000 hands made him a winner of 240 to 277 (practice). Whether he would win after millions of hands isn't measured, and he was still getting better at the end ([below](#somebody-who-learns-from-the-bot-that-thinks)).

**It is the thinking that does it: when our file thinks during the hand, the same learners lose.** The one with ten million hands wins 562 ± 56 from five of the file and loses 336 ± 56 to five that search on the flop, the turn and the river. Again he had never met it ([below](#against-the-file-that-thinks)).

**Ordinary people who learn by themselves cost our best bot nothing that we can see.** After 3,000 hands at the same table the whole bot wins 43.7 ± 1.5 bb/100 from those who learn and 43.5 ± 1.5 from the same people as they always play. The file alone, where we could measure more finely, loses 0.6 ± 0.2 of 23.3 ([below](#ordinary-people-who-learn-by-themselves)).

**It doesn't take a hundred thousand hands if somebody tells you. Five ordinary players who bet one big blind whenever they would have checked after the flop turn our file's +22 bb/100 into -9** ([below](#ordinary-people-who-are-told)).

**The tiny bet is mended for free, by one word in the bot's name, `tiny-first`** ([in five rows](#for-the-owner-tiny-first-in-five-rows), [in full](#a-free-mend-for-the-tiny-bets)). For the big raises before the flop the best bot has a mend of its own since 26 December, `big-raises.patch`; calling them less often by a simple rule was tried here and is no good ([below](#big-raises-before-the-flop-calling-less-is-no-mend)).

One learner sits against five of `big-tree`'s file, 100 big blinds, no rake, without the council. What the learner wins, in bb/100, when it has stopped learning and is judged:

| Hands of experience | Only our file's bet sizes | Any of many bet sizes | Trainings each |
| --- | --- | --- | --- |
| 0 (random moves) | -348 ± 13 | -323 ± 17 | 8 |
| 10,000 | -101 ± 13 | -107 ± 16 | 8 |
| 100,000 | -40 ± 3 | **+247 ± 19** | 8 |
| 1 million | -19 ± 1 | **+488 ± 9** | 4 |
| 10 million | -16 ± 1 | **+568 ± 10** | 2 |

± is one standard error, the larger of two: between trainings, or by deal (300,000 hands, 60,000 for the first three rows, the same deals for all). With its likeliest move only, instead of its mix, the learner is a little better: +312, +524 and +590 with many sizes after 100,000, 1 million and 10 million hands, and -12 ± 1 at best with our sizes.

- **The winnings come from five seats:** 568 is about 114 from each of ours.
- **What learning costs:** in its first 10,000 hands the learner loses about 190 to 230 bb/100. With many sizes it has won everything back after about 100,000 hands (+7 ± 8 in all hands up to there, tries included), and it is far ahead after a million (+240 ± 3). With our sizes it never gets back what it paid: still -78 over ten million hands.
- **Somebody who doesn't know when he will be judged** learns more slowly, because he keeps trying longer. The ten-million training stood at -246 after 10,000 hands, +22 ± 17 after 100,000 and +256 ± 22 after a million.

**The far end that we had was too low.** The attacker who holds our whole file wins 338.5 ± 5.3 with many sizes (`../exam/after/RESULTS.md`, section 4). He looks only one step ahead. A learner who never sees the file finds 1.7 times as much. It still is a floor: a better learner would win more.

## For the owner: `tiny-first` in five rows

Our bot folds far too often to a bet of one big blind after the flop, because it takes it for a third of the pot. `tiny-first` is one word in the bot's name that reads such a bet as what it is, nearly a check. No training, no new file, no cost. bb/100, ± one standard error:

| | Today | With `tiny-first` | |
| --- | --- | --- | --- |
| Our file against ordinary people as they always play | wins 22.7 ± 0.8 | wins 23.6 ± 0.8 | +0.9 ± 0.2, and at the exam's weak players +0.35 ± 0.04 |
| Our file against ordinary people who know the trick | **loses 7.6 ± 0.7** | **wins 26.7 ± 0.8** | +34.3 ± 0.6 |
| Somebody who starts from nothing, plays a million hands against our file and may bet any size after the flop | **wins 257 ± 4** | **loses 24 ± 3** | |
| Two attackers who hold our whole file. The one who may bet tiny, and the one who only has the file's own sizes | the first wins 328.4 | the first wins 270.5 | -57.9 ± 3.3; the second: exactly the same. Among copies of our file nothing changes either (claude/quick-bot-1) |
| **The whole best bot with its council:** people as always, and people who know the trick | wins 36.3 ± 3.8, and 13.7 ± 3.3 | wins 36.5 ± 3.8, and **37.9 ± 3.9** | +0.1 ± 0.9, and +24.2 ± 2.6 |

**What it does not mend:** big raises before the flop. Somebody who may bet any size on every street still wins 372 ± 12 of the 488 ± 9.

## With the council

The same two learners (many sizes, their play frozen) against five of the whole best bot, and on the same cards against five of the file alone. 40 sessions of 1,000 hands each, bb/100, ± by session:

| The learner has played | wins from five of the best bot | from five of the file | what the council takes away |
| --- | --- | --- | --- |
| 100,000 hands | **+30 ± 16** | +281 ± 15 | -251 ± 12 |
| 10 million hands | **+427 ± 19** | +588 ± 19 | -161 ± 10 |

- **Against the short learner the council takes away nine tenths.** What is left is under 2.5 errors, so it isn't sure that he still wins anything. He plays almost every hand, and players like that are what the council was built for.
- **Against the long learner it takes away a quarter.** He still wins 85 bb/100 from each of our five seats.
- **This is the kind side of the question.** Both learned against the file and had never met a council. Somebody who learns from the whole bot would find what is still open there. How much isn't measured: the council remembers its table, so the learner's fast practice table can't seat it.

## A free mend for the tiny bets

**The proposal: `tiny-first`, in full `read=never-all-in+near-all-in+tiny-first`. One word in the name of our file takes the whole worth out of the trick, and costs nothing with people who don't know it. No training, no new file.** Read at 08:35 UTC (step Q). Nothing is adopted by this page.

What the file alone wins from ordinary people, 2,000 sessions of 1,000 hands, the same people and cards in every column, bb/100, ± by session:

| Who sits there | The file as it is | With `tiny-first` | What the word changes |
| --- | --- | --- | --- |
| The folk as they always play | +22.7 ± 0.8 | +23.6 ± 0.8 | **+0.94 ± 0.19** |
| **Whoever would check after the flop bets one big blind** | **-7.6 ± 0.7** | **+26.7 ± 0.8** | **+34.3 ± 0.6** |
| Tiny bets, and big raises before the flop | -17.8 ± 0.8 | +24.3 ± 0.9 | +42.2 ± 0.7 |
| Only one of the five makes tiny bets | +13.9 ± 0.8 | +22.9 ± 0.8 | +9.0 ± 0.4 |

And at the exam's kinds of weak players, 10,000 sessions of 300 hands each, the same people and cards ([weak.txt](weak.txt)):

| Kind | The file as it is | What `tiny-first` changes | Sessions that it changes |
| --- | --- | --- | --- |
| `amateur` | +16.39 ± 0.58 | -0.04 ± 0.05 | 1,352 |
| `folk` | +22.77 ± 0.67 | +1.13 ± 0.14 | 6,448 |
| `learned` | +32.67 ± 0.58 | +0.33 ± 0.06 | 2,801 |
| `formula` | +29.73 ± 0.48 | 0, it never makes such a bet | 0 |
| **Mean of the four** | | **+0.35 ± 0.04** | |

**What the word does,** two rules (`ReadRules` in `engine/crates/blueprint/src/table_play.rs`, off unless named, with tests). Whoever only makes bets that the file knows never meets either:

1. **`tiny-check`: a tiny bet is read as a check.** The first bet of a street after the flop, if it lies nearer to a check than to the smallest bet that the file knows there (a third of the pot or more, so the border is at a seventh or above). The file then calls it where it would have checked, raises where it would have bet, and doesn't fold. A street on which it was only called was a street that was checked, so the pot in the file's head stays right. Where a check can't be answered so (our seat had checked before it, or somebody has folded to it), it stays the smallest bet.
2. **`tiny-first-folds`: there the folds are cut to what the price deserves.** Somebody who risks x to win what lies there needs x / (x + what lies there) folds to break even. The file folds as if its smallest bet had been made; its folds are cut in that proportion, and what is cut is called.

**How the form was chosen.** Four forms were tried, each on cards that were fresh for it, and what would decide was written before ([PLAN.md](PLAN.md), steps N to Q):

| Form | The folk as always | Told the tiny bet | The weak kinds, mean of four | |
| --- | --- | --- | --- | --- |
| `small-bets`: both rules, folds cut against every bet under the smallest one | -1.9 ± 0.3 | +29.4 ± 0.7 | not played | Out: people's small bets are mostly honest |
| `tiny-check` alone | +0.88 ± 0.18 | +26.8 ± 0.6 | +0.29 ± 0.04 | Good, but what is left of the trick is still worth 4.5 ± 0.6 to them, 10.1 ± 0.8 with the big raises |
| `tiny-bets`: both rules, folds cut against tiny raises too | +0.19 ± 0.23 | +33.0 ± 0.6 | +0.01 ± 0.05 | Out by a hair: 0.16 ± 0.05 and 0.21 ± 0.06 behind the plain file at `amateur`. Tiny raises are honest too |
| **`tiny-first`** | **+0.94 ± 0.19** | **+34.3 ± 0.6** | **+0.35 ± 0.04** | Behind nowhere, and at least as good as `tiny-check` in every row |

(What each changes against the plain file. The first row is from step N, the others from step Q, all four columns on the same cards.)

- **Tiny raises.** People who, where they would fold after the flop, raise the least instead win nothing by it: the file wins 54.5 ± 1.1 from them as it is (step O), more than from the folk as they always play. So nothing has to be done there.
- **A quarter of the pot stays as it was** in every form: it lies nearer to a third than to nothing. These people bet it with the hands with which they would have checked, and the file takes it for an honest third (+5.3 ± 0.8 as it is, +7.0 ± 0.8 with `tiny-check`, step N). With a fifth of the pot it is mended (+1.6 ± 0.8 to +22.1 ± 0.9).

**What a new learner with one million hands wins** from five of the file, bb/100, two trainings, judged on the same 300,000 hands as all others:

| The file | Foreign sizes only after the flop | Foreign sizes everywhere |
| --- | --- | --- |
| As it is | +257 ± 4 | +488 ± 9 |
| With `tiny-check` | +18 ± 9 | +353 ± 14 |
| With `tiny-bets` | -20 ± 2 | +358 ± 18 |
| With `small-bets` | -16 ± 1 | +374 ± 11 |
| **With `tiny-first`** | **-24 ± 3** | +372 ± 12 |
| For comparison: only the file's own sizes, the file as it is | -19 ± 1 | |

- **So the hole after the flop is a matter of tiny bets, and nothing else. With `tiny-first` it is closed:** a learner with foreign sizes after the flop loses as much as one who only has the file's own. With its likeliest move only it does a little better, -4 ± 7. What is left is the big raises before the flop, all of it (+389 ± 12 for a learner who may use foreign sizes only there). They need answers that the file doesn't have, so they need training.
- **A learner with 100,000 hands and any size** wins 247 ± 19 from the file as it is, and 17 ± 20 with `small-bets`.
- **Two corrections on the way** (the manager found both by reading the code). Until 06:41 UTC `tiny-check` lost the thread of a hand when somebody had checked, the next one bet tiny and a third one called; the rows from before were played again, and a test over random hands now holds the rules to the tree. Until 07:20 UTC the folds to a raise were cut without the call that the raiser risks too; that touches only `small-bets` in these tables.
- **Together with the big-raise patch** (`../preflop_search/README.md`, part 7, on claude/trainer-average-1): the two work in one name today, `patched:blueprint:FILE?tables=CARDS&read=never-all-in+near-all-in+tiny-first&map=1|PATCH?from=1.6`. The patch answers the big raises before the flop, the word the tiny bets after it. Tried at 09:10 UTC in a copy of both branches joined (one conflict, in a comment), with a made-up patch; [the test](with_the_patch.diff) belongs beside theirs once both are in one place.
- **The whole best bot** gains as much by it ([below](#ordinary-people-who-are-told)). **Among copies nothing changes,** the rule never fires there (300 sessions, claude/quick-bot-1). **The two attackers** hold: the one who may bet tiny (LBR6-wide-T, 22,000 deals) wins 270.5 instead of 328.4 (-57.9 ± 3.3), the one with the file's sizes (LBR6-fcpa6) exactly the same (both read there at 10:06 UTC). The owner had said yes to the word at 09:28 UTC, if they hold.

## Ordinary people who learn by themselves

**They cost our file almost nothing: 0.6 of 23.3 bb/100 after 3,000 hands with the same five.** Five invented people sit with our file for 3,000 hands. After every close decision each one remembers what it brought, and turns four habits the way that has paid: play on more or less, raise more or less, call more or less, bet more or less. Nobody tells them anything. 4,000 tables, the same people and cards in every row, the file alone, bb/100, ± by table (step B, read at 13:17 UTC):

| Who sits there | The file wins in the first 300 hands | in 1,000 | in 3,000 |
| --- | --- | --- | --- |
| The folk as they always play | +24.1 ± 1.1 | +23.3 ± 0.6 | +23.3 ± 0.3 |
| **They learn** | +24.0 ± 1.0 | +22.5 ± 0.6 | +22.6 ± 0.3 |
| They change as much, but by a coin (the control) | +23.9 ± 1.1 | +23.6 ± 0.6 | +24.0 ± 0.3 |
| Learning less as always | -0.1 ± 0.6 | -0.8 ± 0.4 | **-0.6 ± 0.2** |
| Learning less coin | +0.1 ± 0.6 | -1.1 ± 0.4 | **-1.3 ± 0.3** |

- **They do learn something real,** by the rule written before (2.5 errors against the coin's people; it is 4.9). After 3,000 hands they throw away more hands before the flop (a quarter of the way), and they call and bet more after it (a quarter and a fifth of the way).
- **Half of it is the wrong lesson.** The table below says what each habit is worth when it is turned fully from the first hand: throwing away more hands before the flop pays, calling more after it costs them. They learn from every hand between a habit's two ends, so good calls make them believe in bad ones. Real people do that too. *(Corrected at 13:24 UTC: at 13:17 this page called all they learn right.)*
- **It is small because a hand teaches little.** Most of what a single hand brings is luck, and 3,000 hands are about 40 hours at one table online.
- **They only turn what they already do.** None of them comes upon a new trick. Whoever is told the tiny bet takes 30 at once ([below](#ordinary-people-who-are-told)), fifty times as much as 3,000 hands of learning bring.
- **Ten times as long changes little.** After 30,000 hands with the same five, about 400 hours, the file wins 21.8 ± 0.6 from those who learn and 23.2 ± 0.6 from the same people as they always play: 1.4 ± 0.4 less (200 tables, step D, read at 13:30 UTC).

**The whole best bot with its council: no loss to be seen** (step A, read once on 27 December at 02:54 UTC). 240 tables of 3,000 hands and 800 more of 300, the same people and cards in every row, bb/100, ± by table. It is the bot before `tiny-first`: the plan and the first sessions are older than the word.

| Who sits there | in the first 300 hands | in 1,000 | in 3,000 |
| --- | --- | --- | --- |
| The best bot wins from the folk as they always play | +43.0 ± 2.3 | +45.4 ± 2.6 | **+43.5 ± 1.5** |
| **from those who learn** | +42.9 ± 2.1 | +46.4 ± 2.5 | **+43.7 ± 1.5** |
| Change | 0.0 ± 1.4 | +1.0 ± 1.6 | **+0.2 ± 1.1** |
| The file alone at the same tables, change | -0.2 ± 1.1 | +1.9 ± 1.6 | -0.1 ± 1.1 |

- **By the rule written before, "they cost us something" can't be said.** How large a loss is still possible: 2.0 bb/100 after 3,000 hands (95%). The file's own small loss (0.6) was only seen with 4,000 tables. Something of that size may be there too, and these 240 tables can't show it.
- **No sign that the council is easier to learn from than the file.** The best bot wins 21.3 ± 0.9 more than the file from people as they always play, and 21.6 ± 1.1 more from those who learn (3,000 hands; the lead changes by +0.3 ± 1.1).
- **They learn the same things from it as from the file:** fewer hands before the flop (a quarter of the way), more calls and more bets after it (a fifth of the way).
- **With the coin's people** (120 of the tables) it wins 42.0 ± 2.3, 0.4 ± 1.6 less than as always.

**The worst that these habits can do: 6.5 ± 3.4 of the best bot's 45.7 ± 4.3** (step E, read at 03:27 UTC on 27 December). All five play fewer hands before the flop and bet more after it from the first hand on, both fully turned, the two turns that step C found to cost the file something. 100 tables of 1,000 hands: the best bot still wins 39.2 ± 4.1 from them. The file alone wins 19.2 ± 3.8 instead of 23.6 ± 3.9 (-4.4 ± 3.2). Neither change is as large as 2 errors, so all that can be said is that it is less than about 13 (95%), and that people who do this still lose clearly.

**What each habit is worth when all five turn it fully** (step C, read at 13:24 UTC, 2,000 tables of 1,000 hands, the file alone, which wins 23.8 ± 0.8 from them as they always play):

| The habit | Turned down | Turned up |
| --- | --- | --- |
| Play on before the flop instead of folding | **the file wins 2.8 ± 0.6 less** | 1.3 ± 0.7 more |
| Raise before the flop instead of calling | 0.3 ± 0.5 more | 0.4 ± 0.5 more |
| Play on against a bet after the flop | 1.5 ± 0.5 more | 4.4 ± 0.5 more |
| Bet after the flop instead of checking | 1.2 ± 0.5 more | 0.4 ± 0.5 less |

**So the best that one of these habits can do is 2.8 of 23.8,** and it is the oldest advice there is: play fewer hands. Six of the eight turns bring them nothing or cost them money.

## Ordinary people who are told

**One sentence is enough: "after the flop, bet one big blind instead of checking". Ordinary people who do nothing else differently take 31 bb/100 from our file, more than it wins from them.** The big raises, told alone, bring them almost nothing.

The folk (invented people made from 1,664 real ones), 2,000 sessions of 1,000 hands, the same people and cards in every row, our file alone in one seat, bb/100, ± by session:

| Who sits there | The file wins | Change |
| --- | --- | --- |
| The folk as they always play | **+21.9 ± 0.8** | |
| Whoever raises before the flop raises to 6 big blinds, or 6 times | +17.0 ± 0.9 | -4.9 ± 0.6 |
| The same, and they play and raise more hands | +22.2 ± 1.0 | +0.3 ± 0.9 |
| **Whoever would check after the flop bets one big blind** | **-9.2 ± 0.7** | **-31.1 ± 0.7** |
| Tiny bets and big raises | **-20.3 ± 0.8** | -42.3 ± 0.8 |
| Tiny bets, big raises, and more hands | -19.6 ± 0.9 | -41.5 ± 0.9 |
| Only one of the five makes tiny bets | +13.1 ± 0.8 | -8.8 ± 0.4 |
| Only one of the five makes tiny bets and big raises | +9.4 ± 0.8 | -12.6 ± 0.5 |

- **Why the tiny bet is worth so much:** our file reads a bet of one big blind as a third of the pot and folds as often as against that. The one who bets pays one blind and wins the pot each time. They need no good cards, no judgement and no knowledge of our file.
- **It is the first thing to mend, and [the mend is free](#a-free-mend-for-the-tiny-bets).** It costs more against ordinary people than anything else on this page, and it may happen by accident: some people do make such bets. How often real ones do isn't looked at here; the folk's own bets are in the first row.

**The council doesn't notice.** The same against the whole best bot, 100 sessions of 1,000 hands, the same people and cards in every column (step H, read at 09:39 UTC):

| Who sits there | The file alone | The best bot as it is | The best bot with `tiny-first` |
| --- | --- | --- | --- |
| The folk as they always play | +17.0 ± 3.4 | +36.3 ± 3.8 | +36.5 ± 3.8 |
| **Whoever would check after the flop bets one big blind** | -11.1 ± 3.6 | **+13.7 ± 3.3** | **+37.9 ± 3.9** |
| Tiny bets and big raises | -25.0 ± 3.6 | **0.0 ± 3.9** | **+30.3 ± 4.5** |

- **The trick costs the best bot nearly as much as the file:** 22.7 ± 3.5 against 28.1 ± 3.3. The council still adds its 19 to 25, but it doesn't see that the tiny bets are the reason. More than half of what the best bot wins from ordinary people is gone, all of it with the big raises.
- **With the word it is all back:** people who know the trick lose 1.4 ± 3.1 more than those who don't. The word brings 24.2 ± 2.6 against them, 30.3 ± 3.5 if they raise big too, and costs nothing against the others (+0.1 ± 0.9).

## What the learner does

Looked at with new cards, 100,000 hands, after ten million hands of learning with many sizes (`engine/crates/abr6/examples/moves.rs`):

- **It raises almost every hand before the flop, and big.** When nobody has raised, to 6 big blinds in 48 of 100 hands. When somebody has, to 5 to 8 times his raise in about 40 of 100. It throws away only 1 or 2 hands of 100 without a bet or a call.
- **These raises are where it starts to win:** the hands that begin with the raise to 6 bring 273 of its 590, those that begin with a big re-raise about 280.
- **After the flop it bets half the pot or the whole pot,** and very little into big pots on the turn and the river. All in on the river, everybody folds 56 times in 100.
- After 100,000 hands the learner does the same, only less well (301 ± 10 on these cards).

**Why it works, as far as I can see:** our tree knows one first raise, to 2.5 (3 from the small blind), and one re-raise, to 3 times. It answers larger ones as if they were these, short of nearly all in (`../next_tree/PLAN.md`). The figures show it: when the learner raises to 6, everybody folds 35 times in 100, and when the other learner raises to 2.5, 31 times. So our file goes on against a raise to 6 with nearly all the hands that are good enough against 2.5, and plays a pot more than twice as large with them. How much is lost at once and how much on later streets isn't measured. *(27 December: going on less often, all hands alike, [doesn't mend it](#big-raises-before-the-flop-calling-less-is-no-mend).)* With our own sizes the same learner finds nothing: it bets few hands and loses a little.

## Where the money is made: not only in the big raise

**A file that learns good answers to big raises before the flop closes only a part of the hole. Our own sizes before the flop and foreign ones after it still win 257 from five of the file.** (Steps J and K, read at 05:07 UTC. Against the file alone.)

**New learners, one million hands each, foreign sizes allowed on one side of the flop only.** Two trainings each for the mixed ones, judged on the same 300,000 hands:

| Before the flop | After the flop | The learner wins |
| --- | --- | --- |
| Our file's sizes | Our file's sizes | -19 ± 1 |
| Our file's sizes | **Many sizes** | **+257 ± 4** |
| **Many sizes** | Our file's sizes | **+389 ± 12** |
| **Many sizes** | **Many sizes** | **+488 ± 9** |

So each half is a hole by itself, and they don't add up: closing one leaves more than half of the winnings.

**The ten-million learner, street by street** (100,000 hands, bb for 100 of all its hands):

| | As it learned | Raises before the flop cut to 3 blinds and 3 times |
| --- | --- | --- |
| Hands that are over for it before the flop (won, folded or all in) | +171 ± 3 | +126 ± 2 |
| The others, if everybody checked from the flop on | -321 ± 4 | -149 ± 2 |
| Betting on the flop | +183 ± 6 | +77 ± 4 |
| Betting on the turn | +309 ± 7 | +153 ± 4 |
| Betting on the river | +248 ± 6 | +96 ± 4 |
| **Together** | **+590 ± 12** | **+302 ± 8** |

It pays 321 to see flops with weak hands in large pots, and the betting after the flop brings back 740. Before the flop it wins only what the folds give it.

**From which size on does it hurt? From the first one.** There is no size below which the file is safe. The same learner with its raises cut (100,000 hands each, the same cards, ± 8 to 12):

| Cut to at most | The first raise, in big blinds | Later raises, in times the bet | Both |
| --- | --- | --- | --- |
| no cut | +590 | +590 | +590 |
| 5 | +520 | +542 | +472 |
| 4 | +484 | +505 | +399 |
| 3.5 | +453 | +486 | +348 |
| 3 | +425 | +464 | +302 |

A frozen play that is cut plays worse than one that learned with the smaller sizes, so these are floors.

**The largest single piece: tiny bets.** The learner bets the least that is allowed into big pots: on the turn about 20 times in 100 hands, into 94 big blinds on average, and everybody folds at once 26 times in 100. Nobody should fold a quarter of the time to a bet that costs almost nothing. Our file does, because its smallest bet after the flop is about a third of the pot and it reads every smaller one as that (`read_action` in `engine/crates/blueprint/src/table_play.rs`). A quarter is the right share of folds against a third of the pot.

**In practice, on 20,000 hands, that is almost everything this learner has:** with its bets and raises under a tenth of the pot turned into checks and calls, and nothing else changed, it loses 64 ± 38 instead of winning 593 ± 30. It had never learned to do without them, so a new learner would find other ways. What is left when the file answers tiny bets sensibly: [below](#a-free-mend-for-the-tiny-bets).

## Learned elsewhere

**What beats our file doesn't have to be learned from our file.** (Step H of part 1, read once on 27 December at 06:39 UTC.) My lab file has the same bet sizes as `big-tree`, but only 60 card groups instead of 200, and 40 minutes of training on four cores. The same learners, many sizes, the same seeds and deals. What they win, bb/100:

| Hands of experience | Learned from the lab file, against the lab file | Learned from the lab file, **against ours** | Learned from ours, against ours |
| --- | --- | --- | --- |
| 10,000 | -71 ± 16 | -73 ± 16 | -107 ± 16 |
| 100,000 | +285 ± 19 | **+275 ± 19** | +247 ± 19 |
| 1 million | +503 ± 9 | **+486 ± 9** | +488 ± 9 |
| 10 million | +591 ± 9 | **+563 ± 9** | +568 ± 10 |

- **They lose nothing on the way that can be seen:** no difference between the last two columns is as large as 2 errors.
- **The hole is in the bet sizes, not in the cards or the training.** Our file has more than three times the card groups and far more training, and the ten-million learner still wins 568 from it where it wins 591 from the small one. So more training of the same tree is unlikely to close it. Reading foreign sizes better (`tiny-first`, the big-raise mend) or thinking during the hand does.
- **With only the file's own sizes** the lab file isn't beaten either: -111, -38, -22 and -16 after 10,000, 100,000, a million and ten million hands (ours: -101, -40, -19, -16).
- **So keeping the file secret protects little.** Somebody who guesses our bet sizes can practise at home. Whether it also works with other bet sizes than ours isn't measured.

## Against the file that thinks

**Thinking takes away everything that the learners win, and more.** (Step I, read once on 27 December at 05:08 UTC.) The same two frozen learners, many sizes, against five of the file as it is, and on the same cards against five of the file that searches on the flop, the turn and the river, the setting of the deciding test of 26 December (`over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2`, code of claude/exam-thinker-1 at `adea43cc1`), without the council and without `tiny-first`. It is how today's best bot thinks, but for one limit that came later (`known=0.01`: never a move that the file makes less than one time in a hundred). Sessions of 100 hands, bb/100, ± by session:

| The learner has played | wins from five of the file | from five that think | Change | Hands |
| --- | --- | --- | --- | --- |
| 100,000 hands | +319 ± 57 | **-571 ± 63** | -890 ± 75 | 2,500 |
| 10 million hands | +562 ± 56 | **-336 ± 56** | -897 ± 56 | 5,000 |

Where the change comes from, for the learner with ten million hands (it plays the same before the flop, so those rows are the same):

| | Against the file | Against the file that thinks |
| --- | --- | --- |
| Hands that are over for it before the flop | +165 ± 14 | the same |
| The others, if everybody checked from the flop on | -306 ± 17 | the same |
| What the betting on the flop adds | +203 ± 28 | -116 ± 35 |
| on the turn | +259 ± 32 | -76 ± 22 |
| on the river | +241 ± 31 | -3 ± 17 |

- **All that this learner wins, it wins by betting after the flop.** Its big raises steal some pots and then leave it with worse cards in a big pot: up to the flop it is 141 behind. As far as I can see the file then plays those pots badly because it takes both the pot and the bets for smaller or larger ones that it knows. A bot that thinks starts from the pot and the bets as they are.
- **That also says where the big raises cost the file most:** after the flop, in the pots that they make. It fits step R, where calling them less often didn't help.
- **The most important limit: these learners had never met the thinking file.** They learned from the plain one, and what they do against a bot that answers right is far from their best. Somebody who learns from the thinking file itself will lose less, or may even win. That isn't measured: it took about 4 seconds of one core a hand, so 100,000 hands of learning would have been about 28 hours on this machine. *(28 December: measured now with a faster engine, [below](#somebody-who-learns-from-the-bot-that-thinks). He loses less and doesn't win.)*
- **It is few hands** (5,000 and 2,500), but the change is 16 and 12 errors.

### Today's best bot

**It beats both learners, as clearly as the thinking file does.** (Step T, read once on 27 December at 07:19 UTC.) Five of today's best bot by its full name, in the form that sat the exam (council, `tiny-first`, thinking on three streets; without `big-raises.patch`, which isn't on this machine), the same learners and the same cards as above. The newer engine first gave the plain file's session 0 again, to the last digit.

| The learner has played | wins from five of the file | from five that think | **from five of today's best bot** |
| --- | --- | --- | --- |
| 100,000 hands | +319 ± 57 | -571 ± 63 | **-589 ± 70** |
| 10 million hands | +562 ± 56 | -336 ± 56 | **-316 ± 55** |

- **The council takes the pots before the flop, the thinking those after it.** The ten-million learner wins 165 ± 14 in the hands that are over for it before the flop when it sits with the file, and loses 75 ± 21 there with today's best bot. All the betting after the flop, worth 703 to it against the file, now costs it 50.
- **The bot of yesterday morning, with the council but without the thinking, still lost 427 ± 19** to this learner ([above](#with-the-council), other cards and longer sessions).
- **A frozen learner that loses is no proof that nobody can win.** Practice shows how fast that can change: against the file with `tiny-first` alone the frozen ten-million learner loses 72 ± 29 too, and after only 100,000 more hands against it he wins 240 to 277 (30,000 hands judged, two trainings).
- **So the next question is what somebody wins who learns from a bot that thinks.** That is step U, right below.
- 5,000 and 2,500 hands, in sessions of 100: the council has little time to get to know anybody.

### Somebody who learns from the bot that thinks

**After 100,000 hands against it he has learned a lot, and doesn't beat it.** (Step U, the first of two learners, read once on 28 December at 03:36 UTC.) The learner with ten million hands against our plain file went on learning, now against five of the file with `tiny-first` that think on three streets, the second half of today's best bot's name. Then he was judged with his play frozen, 100 sessions of 100 hands, beside himself as he was before, on the same cards. What he wins, bb/100, ± by session:

| Against five of | before | **after 100,000 hands more** | Change | By the rule written before |
| --- | --- | --- | --- | --- |
| our file that thinks, which he learned from | -204 ± 38 | **-19 ± 21** | +185 ± 35 | he has learned something against it; it isn't shown that he beats it |
| today's best bot, with its council | -319 ± 35 | **-49 ± 22** | +270 ± 33 | the same |

- **He is about level with the bot that he learned from.** A copy of it in his seat would win 0. What he could still win from it, at 95%: up to 23; from today's best bot nothing (between 6 and 92 lost).
- **What he paid while he learned:** 302 ± 41 bb/100 in the first 10,000 hands, 212 ± 24 around the middle, 116 ± 17 in the last 30,000, and 216 ± 11 over all of them. That is more than his frozen play loses, because a tenth of his moves are tries while he learns.
- **He became an ordinary careful player.** Before, he bet or raised in 99 of 100 hands and saw the flop with 59; now he bets or raises in 42, folds 57 at once and sees the flop with 26. In the hands that are over before the flop he now wins 51 ± 6 (against the thinking file). In the others he is 66 ± 6 behind when the flop comes, and all the betting after it changes nothing that can be seen (-4 ± 19).
- **The same lesson against a bot that doesn't think goes the other way:** there 100,000 more hands took him from -72 ± 29 to +240 and +277 (practice, two trainings). There was a big hole to find; here he found none in that time.
- **What it doesn't say.** He was still getting better when he stopped, so a million hands may bring more; that would be about six days of this machine. It is one training. He learned without the council in the room, so today's best bot was a little new to him.
- As a check, the 50 sessions of step T were played again here and came out the same to the last digit.
- **Something else turned up on the way:** the old learner loses less to this thinking file than to the one of step I, 198 ± 62 instead of 336 ± 56 on the same 50 sessions. Step V asked which of its settings does that, right below.

### Somebody who starts from nothing

**After 100,000 hands against the bot that thinks he still loses to it, clearly.** (Step U, the second learner, read once on 29 December at 08:28 UTC.) He began with random moves, knew nothing of poker or of our file, and played against the same five. Judged with his play frozen, on the same 100 sessions as the first learner. What he wins, bb/100, ± by session:

| Against five of | **who started from nothing** | who came with ten million hands | the ten-million learner before |
| --- | --- | --- | --- |
| our file that thinks, which both learned from | **-38 ± 11** | -19 ± 21 | -204 ± 38 |
| today's best bot, with its council | **-42 ± 11** | -49 ± 22 | -319 ± 35 |

- **By the rule written before:** he has learned something against both (he wins 166 ± 37 and 277 ± 35 more than the ten-million learner did before), and it isn't shown that he beats either. In fact he is behind by 3.6 and 3.9 errors.
- **Against the plain file the same 100,000 hands are worth +247 ± 19,** eight trainings ([the first table](#the-answer-so-far)). Against the file with `tiny-first` that doesn't think they bring about nothing (+29 and -16, practice).
- **What he learned is to stay out.** In 81 of 100 hands he neither bets nor calls, and he goes on after the flop with 9. Somebody who folds every hand loses exactly 25, his blinds. He loses 13 to 17 more than that, which is within two errors, so nothing shows that he is better than folding everything.
- **What he paid while he learned:** 390 ± 33 bb/100 in the first 10,000 hands, 114 ± 11 in the last 30,000, 203 ± 8 over all of them. A tenth of his moves are tries.
- **What it doesn't say:** it is one training of one kind of learner, and he was still getting better. A million hands would take this machine more than a week. He learned without the council in the room.

### The rule against rare moves helps whoever bets strange sizes

**One word of today's best bot, `known=0.01`, costs the thinking file 163 ± 26 bb/100 against the ten-million learner. `tiny-first` is not the cause, it helps.** (Step V, read once on 28 December at 06:20 UTC, on 100 sessions of 100 hands that nobody had played before.) `known=0.01` says: never make a move that the file makes less than one time in a hundred with this hand. What the frozen ten-million learner wins from five of the thinking file, bb/100, ± by session:

| The thinking file | without `tiny-first` | with `tiny-first` | `tiny-first` changes |
| --- | --- | --- | --- |
| without `known` | -401 ± 30 | **-420 ± 30** | -19 ± 11 |
| with `known=0.01` | **+106 ± 36** | -256 ± 31 (the form in today's best bot) | -362 ± 20 |
| `known` changes | +507 ± 31 | **+163 ± 26** | |

- **By the rule written before:** the two settings together cost something against this learner (+145 ± 28, 5.2 errors), and it is `known` (main effect +335 ± 27). `tiny-first` takes away 190 ± 13.
- **Why, as far as I can see:** the rule asks the file which moves are normal. After a bet of a size that it doesn't know, the file answers for another bet, so the rule forbids what the search has rightly found. Without `tiny-first` it even turns the learner into a winner again. This is a reading of the figures, not yet a test.
- **The rule was bought for good reasons, and they stand.** With it the thinking file wins 1.25 ± 0.47 more at the outside bot's table (`../anchored/full/README.md` on main), and on the river, at three weak tables without the council, it makes +0.30 ± 0.19 over the plain file into +1.79 ± 0.11 (`../council_river/README.md` on main). That it leaves holes was known from single rivers there. How much it costs against somebody who plays strange sizes on every street wasn't.
- **How bad is it?** The thinking file still beats this learner, with the rule too. But it wins 33 bb/100 less from him in each of its five seats. He is an extreme player: he bets or raises in 99 of 100 hands.
- **What it doesn't say:** nothing here has the council in it, nothing is about ordinary people, and nothing was measured on `five`. Step W asked the first, right below.

### Letting the rule rest after strange bets mends all of it

**Today's best bot loses 91 ± 26 bb/100 through this rule to the ten-million learner, and 90 ± 26 of that comes back when the rule rests after strange bets.** (Step W, read once on 28 December at 09:57 UTC, on 100 sessions of 100 hands that nobody had played before.) The new form, `known=0.01&unless=odd`, keeps the rule until somebody else raises by a size that the file doesn't make there, more than 10% off all of its sizes, and lets it go for the rest of that hand. What the frozen learner wins from five of today's best bot with its council, on `big-tree`, bb/100, ± by session:

| Today's best bot | The learner wins | Less than from today's form |
| --- | --- | --- |
| with the rule, as today | -327 ± 34 | |
| **the rule rests after strange raises** | **-417 ± 35** | **90 ± 26** |
| without the rule | -418 ± 35 | 91 ± 26 |

- **By the rule written before, both can be said:** today's best bot loses something through the rule against this learner (3.5 errors), and resting mends it (3.4 errors).
- **The loss is on the flop:** 127 ± 16 there. Before the flop and on the river the rule helps us a little, by about two errors (19 ± 9 and 28 ± 12).
- **How bad was it?** Today's best bot beats him clearly with the rule too. Each of its five seats wins 18 bb/100 less from him than it could.
- **The new form plays him just like the bot without the rule,** because he bets strange sizes in nearly every hand. So this says nothing about the rule's good side against ordinary players, who bet strange sizes now and then. **Step X asked that on eight free machines, and the answer is no** ([x/README.md](x/README.md), read once on 28 December at 19:39 UTC): resting costs 0.82 ± 0.12 at the exam's weak kinds (`amateur` 3.28 ± 0.22) and 0.32 ± 0.06 among strangers. So the rule stays as it is.
- **What it doesn't say:** nothing here was measured on `five`, and the mend for very big raises before the flop was off in all three. Nothing is adopted by it.

## Big raises before the flop: calling less is no mend

**The simple mirror of `tiny-first` doesn't work for big raises. The learner still wins 379 where he won 389, and it costs with ordinary people.** (Step R, read once on 27 December at 03:27 UTC.) The file reads a raise bigger than its menu's biggest as that biggest one, and goes on as often as against that. An instrument (`big:NAME`, `abr6::target::Big`) cut its calls in the proportion that the bigger price deserves, on top of `tiny-first`:

| bb/100 | Calls as today | Calls cut |
| --- | --- | --- |
| A learner with a million hands and foreign sizes before the flop only wins | +389 ± 12 | +379 ± 8 |
| The same learner with foreign sizes everywhere wins | +372 ± 12 | +323 ± 8 |
| The file wins from ordinary people as they always play | 24.7 ± 0.8 | 23.4 ± 0.8 (**-1.3 ± 0.4**) |
| from people who raise big | 20.9 ± 0.9 | 19.7 ± 0.8 (-1.3 ± 0.6) |
| from people who raise big and play more hands | 25.6 ± 1.0 | 22.5 ± 0.8 (-3.1 ± 0.7) |
| from people who raise big and bet tiny | 24.1 ± 0.9 | 21.2 ± 0.8 (-2.9 ± 0.6) |

- **It fails both halves of the rule written before.** The learner should have won at least 100 less than 389, and ordinary people shouldn't win from the change.
- **Calling less often, all hands alike, isn't enough.** What the file loses to big raises must hang on more than that: on which hands it goes on with, how often it raises back, or how it plays the bigger pot after the flop. This step doesn't say which; [step I](#against-the-file-that-thinks) points at the pots after the flop. A file that has learned such raises would keep its best hands and drop the others.
- With foreign sizes everywhere the learner wins 49 less, but 323 is still far too much.
- **What is left:** a bot that thinks after the flop, a patch trained on such raises (`../preflop_search/README.md`, part 7), or a tree with bigger raises in it. No reading rule for big raises is proposed from here.
- 2,000 tables of 1,000 hands for the people, the same cards in both columns. The two columns of the learner: two trainings each, the same deals. The first row's left figure is against the file without `tiny-first`, which that learner can't use anyway: after the flop it only has the file's own sizes.

## What this doesn't say yet

- **Nobody has learned against the whole bot with its council,** only against plain files and, for 100,000 hands, against the file that thinks. What millions of hands against the thinking bot would teach isn't measured.
- **It isn't a person.** 100,000 hands are about 1,300 hours at one table online, but only half a minute for this program. Ordinary people don't find the tiny bet by the learning that part 2 gives them: their four habits don't have it. They would have to be told, or to come upon it.
- **A learner who practised against a file with other bet sizes than ours** isn't measured. The small file has our tree.

## Recipe: train and judge a learner against any agent

For whoever mends the file. **Train a fresh learner against the mended file.** One that learned from the plain file knows only the old holes and is too kind to the mend.

```
# Once: the binding (47 seconds after a first build), a python with torch and numpy, and the two programs.
python3 -m pip install ./engine/crates/py
(cd engine && cargo build --release -p abr6 --example moves)

# NAME: any agent of search::agents, for example  blueprint:FILE?tables=CARDS&read=never-all-in+near-all-in&map=1
# Train, about 5 minutes on one core for a million hands; two or four seeds side by side.
OMP_NUM_THREADS=1 python3 docs/research/runs/adapting/learn.py --against "any:$NAME" --grid wide-t --hands 1000000 --seed $SEED --out $OUT/learner-$SEED

# Judge, half a minute on four cores: five of NAME, 100 sessions of 1,000 hands, by session, street by street and bet by bet.
engine/target/release/examples/moves --policy $OUT/learner-$SEED/policy-1000000.json --five "$NAME" --seed $CARDS_SEED --sessions 100 --out $OUT/judged.csv
```

- **Practice seeds for you:** trainings 1,319,261 to 1,319,268, cards to judge on 1,319,269 and 1,319,270. They are from this block and I don't use them. For a figure that counts, register your own.
- **What to compare with:** the plain file loses 488 ± 9 to a learner with a million hands. Train at least two seeds: four seeds gave 482 to 499.
- **To see one half only:** `--grid wide-t-before` (foreign sizes before the flop only: +389) or `--grid wide-t-after` (after it only: +257).
- **`any:` plays the same hands** as naming the file directly: checked over 50,000 hands, the same to the last digit and as fast. An agent must be able to say its chances, and it is asked as if it had just sat down: right for a file, wrong for a council, and far too slow for a file that thinks (about 4 seconds a hand).
- Memory: about 2 GB for each training, most of it the file, which is shared.

## Reading it again

```
python3 read.py curve DIR      # DIR: this folder's curve.tar.xz, unpacked
python3 read.py thinks DIR     # the file that thinks, the same folder
python3 read.py learned DIR    # step U: who learned from a bot that thinks, the same folder
python3 read.py settings DIR   # step V: which setting of the thinking gives the tiny bettor more
python3 read.py rests DIR      # step W: today's best bot with that rule, with the rule resting after odd raises, without it
python3 read.py people CSV...  # the people's rows, people.tar.xz
python3 read.py weak DIR       # the weak kinds of steps P and Q, weak-p and weak-q in people.tar.xz
```

The learned plays themselves (6 MB each) aren't in the repository; `curve.sh` makes them again from the seeds in PLAN.md.
