# The big-raise patch, trained a second time (26 December 2026, $0)

**Written at 12:18 UTC, before the training began and before any number of it.** Is the first patch's result luck of one training? The same recipe again from another seed (1,319,017) on another machine.
The recipe, its page (part 7) and the scripts are those of `f4ad455db` on `claude/trainer-average-1`; the commands are those of `4e1db66fa`, for the chosen name `from=1.6` alone. No program is changed.

## The line

**The second patch agrees with the first if the learner with a million hands wins at least 100 bb/100 less from it than from the plain file, by 2.5 errors.** (The manager's words, 12:20 UTC.)

How it is worked out, fixed here:

- The learner: many sizes everywhere, 1,000,000 hands, 4 trainings (from 1,319,241), judged on 1,319,249 as it was learned ("sample"), as in question 1 of the first page.
- The plain file: 488 ± 9 there. The first patch: 339 ± 6. The plain file isn't played again.
- The error of each side is the larger of the one between trainings and the one by deal; of the difference, the two together (the rule of the first page).
- I read "at least 100 less, by 2.5 errors" in the strict way: **(488 - the learner's win - 100) / the error of the difference is 2.5 or more.** The first patch passes that itself: 149 ± 10 less, 4.9 errors above 100. If it is less than 100 + 2.5 errors, the word is "doesn't agree", with the figures beside it.
- Reported beside it, deciding nothing: 100,000 hands (8 trainings; first patch 110 ± 13, plain file 247 ± 19), and many sizes only before the flop (2 trainings; plain file 389 ± 12).

## What lies where

Here: `train-1319017.out`, `steps.txt`, and of the learners `evals/` and `runs/*/purse.jsonl`. The patch file is a piece of our bot: it stays on the machine that made it, and so does the bot's file.

## Running

Started 26 December 2026, 12:23 UTC: 5 minutes for the flops, about 17 for what they are worth, 150 for the training, so **until about 15:16 UTC**. The learners follow.

**QUESTION (nothing waits for it).** The commit's command, which the manager repeated, trains for 150 minutes. The page (part 7) says of a file made again on another machine: "give it the same rounds, not the same
minutes: `ROUNDS=1221288141 MINUTES=600`". I run the command as given. The rounds reached are in `train-1319017.out`. If the same rounds are wanted, say so before the training is over: then it has to begin again.
