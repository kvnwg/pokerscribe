# What do opponents win who learn while they play?

The owner's question of 26 December 2026: "How much does performance decline when the opponents play closer to equilibrium or ADAPT to the bot?" This page answers the second half. $0, offline, nothing is adopted by it and no gate changes. The plan with everything that was written before: [PLAN.md](PLAN.md).

**First page, 26 December 2026, 04:24 UTC.** Part 1's curve is read. The ordinary people who learn (part 2), the whole best bot with its council (steps F and G) and the lab file (step H) are still to come.

## The answer so far

**Somebody who starts with nothing, never sees our file and only plays against it beats it badly after about 100,000 hands, if they may bet any size. With the bet sizes that our file knows, they don't beat it even after ten million hands.**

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

## What the learner does

Looked at with new cards, 100,000 hands, after ten million hands of learning with many sizes (`engine/crates/abr6/examples/moves.rs`):

- **It raises almost every hand before the flop, and big.** When nobody has raised, to 6 big blinds in 48 of 100 hands. When somebody has, to 5 to 8 times his raise in about 40 of 100. It throws away only 1 or 2 hands of 100 without a bet or a call.
- **These raises are where it starts to win:** the hands that begin with the raise to 6 bring 273 of its 590, those that begin with a big re-raise about 280.
- **After the flop it bets half the pot or the whole pot,** and very little into big pots on the turn and the river. All in on the river, everybody folds 56 times in 100.
- After 100,000 hands the learner does the same, only less well (301 ± 10 on these cards).

**Why it works, as far as I can see:** our tree knows one first raise, to 2.5 (3 from the small blind), and one re-raise, to 3 times. It answers larger ones as if they were these, short of nearly all in (`../next_tree/PLAN.md`). The figures show it: when the learner raises to 6, everybody folds 35 times in 100, and when the other learner raises to 2.5, 31 times. So our file goes on against a raise to 6 with nearly all the hands that are good enough against 2.5, and plays a pot more than twice as large with them. How much is lost at once and how much on later streets isn't measured. With our own sizes the same learner finds nothing: it bets few hands and loses a little.

**Added at 04:41 UTC: that explanation is not enough.** In practice (20,000 hands) the same learner still won 298 ± 19 with its raises before the flop cut to 3 big blinds and 3 times, sizes that our file nearly knows. So about half of the hole is after the flop. Steps J and K of the plan measure it.

## What this doesn't say yet

- **It isn't the whole bot.** The council wasn't there. Step F seats the same learners against five of the best bot with its council. It runs now.
- **It isn't a person.** 100,000 hands are about 1,300 hours at one table online, but only half a minute for this program. Whether ordinary people get anything out of learning, or of raising to 6 like the learner, is part 2 (steps A to E and G).
- **Practice says that nobody needs our bot to learn this.** A learner with 100,000 hands against my small lab file, which has the same bet sizes, won 350 ± 40 from five of `big-tree` in 10,000 practice hands. Step H counts it.

## Reading it again

```
python3 read.py curve DIR      # DIR: this folder's curve.tar.xz, unpacked
```

The learned plays themselves (6 MB each) aren't in the repository; `curve.sh` makes them again from the seeds in PLAN.md.
