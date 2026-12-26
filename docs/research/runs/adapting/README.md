# What do opponents win who learn while they play?

The owner's question of 26 December 2026: "How much does performance decline when the opponents play closer to equilibrium or ADAPT to the bot?" This page answers the second half. $0, offline, nothing is adopted by it and no gate changes. The plan with everything that was written before: [PLAN.md](PLAN.md).

**26 December 2026.** The curve was read at 04:24 UTC, the whole best bot with its council at 05:07, ordinary people who are told the trick against the file at 05:27. The same people against the whole best bot, the file that thinks (step I), the ordinary people who learn by themselves (part 2) and the lab file (step H) are still to come.

## The answer so far

**Somebody who starts with nothing, never sees our file and only plays against it beats it badly after about 100,000 hands, if they may bet any size. With the bet sizes that our file knows, they don't beat it even after ten million hands.**

**With today's council the bot loses far less to the one who learned for 100,000 hands, and still a lot to the one who learned for ten million** ([below](#with-the-council)).

**It doesn't take a hundred thousand hands if somebody tells you. Five ordinary players who bet one big blind whenever they would have checked after the flop turn our file's +22 bb/100 into -9** ([below](#ordinary-people-who-are-told)).

**The tiny bet can be mended for free, by two small rules and without training** ([below](#a-free-mend-for-the-tiny-bets)). After that, foreign sizes after the flop bring a learner nothing (-15 instead of +257). The big raises before the flop stay open: +372 instead of +488 with any size.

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

**Correction, 06:41 UTC.** The rows with rule 1 below were played with a fault that the manager found by reading the code: when somebody had checked, the next one bet tiny and a third one called, the file lost the thread of the hand and only called from there on (a check and a call had ended the street in our game, but not at the table). It is mended, with a test over random hands that the rule never leaves the tree where the hand stays on it without the rule, and both rules are in the file's reading now. **The word is `small-bets`** (`read=never-all-in+near-all-in+small-bets`): `tiny-check` (rule 1) and `small-folds` (rule 2) together. The rows are being played again with it. Rule 2 alone, as an instrument, didn't have the fault.

**The way the file answers bets that are smaller than any it knows can be mended without training anything, and that closes the hole after the flop completely.** Two small rules, alone and together, each against new learners (one million hands, two trainings, judged on the same 300,000 hands as all others; steps L and M, read at 05:56 and 06:26 UTC), what the learner wins from five, bb/100:

| The file | Foreign sizes only after the flop | Foreign sizes everywhere |
| --- | --- | --- |
| As it is | +257 ± 4 | +488 ± 9 |
| Rule 1: a tiny bet is read as a check | +41 ± 4 | +360 ± 19 |
| Rule 2: it folds less to small bets | **-19 ± 2** | +369 ± 12 |
| Both | **-15 ± 3** | +372 ± 14 |
| For comparison: only the file's own sizes, the file as it is | -19 ± 1 | |

- **With rule 2 foreign sizes after the flop are worth nothing any more** to a learner with a million hands. He loses as much as with our own sizes.
- **What is left is the big raises before the flop,** all of it (+389 ± 12 for a learner who may use foreign sizes only there). They need answers that the file doesn't have, so they need training.
- **Rule 1,** `read=never-all-in+near-all-in+tiny-check` (`ReadRules::tiny_check` in `engine/crates/blueprint/src/table_play.rs`, off unless named, with a test). The first bet of a street after the flop is read as a check if it lies nearer to a check than to the smallest bet that the file knows (about a third of the pot, so the border is about a seventh). The file then calls it where it would have checked, raises where it would have bet, and doesn't fold.
- **Rule 2,** `small:` (`abr6::target::Small`, a measuring instrument so far, with a test). When the last bet after the flop is smaller than the smallest that the file knows there, its folds are cut in the proportion in which such a bet should be folded to less often, and what is cut is called.
- Whoever only makes bets that the file knows never meets either rule.
- **Against ordinary people the two differ,** and practice (100 sessions) says that rule 1 matters more there: people who were told of the tiny bet cost the file 30 ± 3, with rule 1 4 ± 3, with rule 2 18 ± 3, with both nothing (+3 ± 3). The count with 2,000 sessions and the whole best bot with rule 1 come next.
- **It is a proposal. Nothing is adopted by this page.**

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
- **Not said yet:** whether the council notices. The same people play against the whole best bot next.

## What the learner does

Looked at with new cards, 100,000 hands, after ten million hands of learning with many sizes (`engine/crates/abr6/examples/moves.rs`):

- **It raises almost every hand before the flop, and big.** When nobody has raised, to 6 big blinds in 48 of 100 hands. When somebody has, to 5 to 8 times his raise in about 40 of 100. It throws away only 1 or 2 hands of 100 without a bet or a call.
- **These raises are where it starts to win:** the hands that begin with the raise to 6 bring 273 of its 590, those that begin with a big re-raise about 280.
- **After the flop it bets half the pot or the whole pot,** and very little into big pots on the turn and the river. All in on the river, everybody folds 56 times in 100.
- After 100,000 hands the learner does the same, only less well (301 ± 10 on these cards).

**Why it works, as far as I can see:** our tree knows one first raise, to 2.5 (3 from the small blind), and one re-raise, to 3 times. It answers larger ones as if they were these, short of nearly all in (`../next_tree/PLAN.md`). The figures show it: when the learner raises to 6, everybody folds 35 times in 100, and when the other learner raises to 2.5, 31 times. So our file goes on against a raise to 6 with nearly all the hands that are good enough against 2.5, and plays a pot more than twice as large with them. How much is lost at once and how much on later streets isn't measured. With our own sizes the same learner finds nothing: it bets few hands and loses a little.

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

## What this doesn't say yet

- **Nobody has learned against the whole bot,** only against its file.
- **It isn't a person.** 100,000 hands are about 1,300 hours at one table online, but only half a minute for this program. Ordinary people don't find the tiny bet by the learning that part 2 gives them (steps A to E): their four habits don't have it. They would have to be told, or to come upon it.
- **Practice says that nobody needs our bot to learn this.** A learner with 100,000 hands against my small lab file, which has the same bet sizes, won 350 ± 40 from five of `big-tree` in 10,000 practice hands. Step H counts it.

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
python3 read.py people CSV...  # the people's rows, people.tar.xz
```

The learned plays themselves (6 MB each) aren't in the repository; `curve.sh` makes them again from the seeds in PLAN.md.
