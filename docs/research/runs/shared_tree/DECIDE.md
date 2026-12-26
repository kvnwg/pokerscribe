# Which tree would the full-size training take? The plan and its rule

**Written on 26 December 2026, 06:15 to 06:30 UTC, before the first test's rows were opened and before any file of this one was trained.** $0. It adopts nothing and buys nothing. It starts only if the first test (`PLAN.md`) doesn't speak against sharing.

**Like you're five.** We know now that a bigger book of bets plays better, if it gets enough time to learn. There are two ways to make the book bigger. The plain way copies every page many times and needs a bigger, dearer machine. The shared way writes each page once and has room for more bets. Both get the same time to learn here. Is the shared book as good?

**Why now.** The look with longer trainings (`../next_tree/longer/`, 05:37 UTC) says that `wide` beats today's tree by 1.26 ± 0.11 among strangers, so a full-size training of a new tree will be proposed. This test says which tree.

## What is trained

36 card groups for all, as in that look, so that a training of the lab comes closer to a finished one. 80 minutes each, on 4 cores, by the clock, with a file after 40. `trees.txt` has the menus.

| File | What it is | Places at 200 card groups |
| --- | --- | --- |
| **`wide`** | The plain bigger tree, every line its own copy. It is the measure here | 11.38 billion: the 256 GB machine |
| **`rich`** | Shared: re-raise of 1.25 pots, fourth bet of 1.1, five flop bets | 5.44 billion: today's machine |
| **`rich6`** | `rich`, and it also knows a first raise to 6, a re-raise of 2 pots, and a bet of one big blind heads-up after the flop | 7.80 billion: today's machine |

- **Today's tree isn't trained again.** After 80 minutes `wide` was 1.17 ± 0.14 ahead of it among strangers and 0.27 ± 0.20 at the weak tables, in that look and on other cards.
- The order of the three changes from machine to machine.

## What is played

The opponents of `PLAN.md` with fresh cards: the outside bot, `third` and `lean` both ways, 2 million deals a table; the four weak kinds, 30,000 tables of 300 hands each that nobody played before (from the 100,001st on); fcpa6 and wide-T as before.

**What it can't see: the use of the new sizes.** Nobody here raises to 6 or bets one big blind on purpose but the weak players and wide-T. So `rich6` is asked only whether it **loses** anything by knowing them. What it gains against people who were told the trick, and against a learner, is read separately on my machine and has no rule (`../adapting/` has the programs).

## The rule

Every figure is a shared tree minus `wide`, both after 80 minutes, on the same cards. The error over the machines is `PLAN.md`'s. At least three machines. Read once by `decide.py read`, when all that were started are through, or at 14:00 UTC with those that are.

**A shared tree may take `wide`'s place if all of this holds:**

1. **Among strangers** it isn't behind by 2 errors, and its gap less 2 errors is above -0.5.
2. **Weak tables:** on average it isn't behind by 2 errors.
3. **At every weak kind** its gap less 2 errors is above -2.
4. **Neither attacker** wins more from it by 2 errors.

**Which one:** `rich6` if it passes. `rich` if only `rich` passes, or if both pass and `rich6` is behind `rich` by 2 errors among strangers or at the weak tables. **`wide` if neither passes.**

- **Why "not worse" is enough:** the shared trees need half to 0.7 of the memory and today's cheaper machine, and `rich6` knows three more sizes that a learner used against us.
- **What this rule lets through:** a shared tree that is truly 0.2 worse among strangers passes point 1 about 6 times in 10, one that is 0.5 worse 1 or 2 times in 100 (worked out for an error of 0.12 over four machines).
- The answer names the tree of a proposal. Money, the job and the exam each need their own yes.

## Limits

- 80 minutes on 4 cores and 36 card groups. A full-size file gets about three times as many rounds for each card group (818 million over 200 groups, against about 50 million over 36 here; estimated).
- One of the strangers has the sizes that `rich` was given.
- Equal time, not equal memory: here all three fit.

## Trade-offs (safeguard 1)

| Choice | Possible cost | How it is seen |
| --- | --- | --- |
| Sharing forgets how the pot came about | The first test's `mwi-s` minus `mwi` | Points 1 to 4 |
| Knowing a first raise to 6 | Up to 1.38 at the weak tables (`../outside_bot/FOREIGN_AT_WEAK_TABLES.md`) | Points 2 and 3, and `rich6` minus `rich` |
| `rich` and `rich6` raise 0.75 of the pot after the flop, `wide` 0.4 and 1 | Not known | Point 1 |

## Seeds

From the block `shared-tree`. Machine M has U = 1,319,089 + 5 (M - 1): trainings `wide` U, `rich` U+1, `rich6` U+2, deals among strong files U+3, cards at weak tables U+4. fcpa6 S+10 and wide-T S+11, with `PLAN.md`'s S = 1,319,041 + 12 (M - 1). These were the long pair's and the held ones. Trial, never counted: 1,319,111 to 1,319,117.
