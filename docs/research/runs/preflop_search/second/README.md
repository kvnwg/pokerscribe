# The big-raise patch, trained a second time (26 December 2026, $0)

**Written at 12:18 UTC, before the training began and before any number of it.** Is the first patch's result luck of one training? The same recipe again from another seed (1,319,017) on another machine.
The recipe, its page (part 7) and the scripts are those of `f4ad455db` on `claude/trainer-average-1`; the commands are those of `4e1db66fa`, for the chosen name `from=1.6` alone. No program is changed.

## Result: it agrees (26 Dec 2026, 19:29 UTC)

**The second patch agrees with the first.** The learner with a million hands wins **339 ± 6** bb/100 from the file with the second patch, against 488 ± 9 from the plain file. That is 149 ± 11 less, and **4.6 errors above the 100** that the line asks for (2.5 needed).

| What the learner wins, bb/100 | Plain file | First patch | **Second patch** |
|---|---|---|---|
| **A million hands, many sizes everywhere (4 trainings): decides** | 488 ± 9 | 339 ± 6 | **339 ± 6** (336, 343, 333, 344) |
| 100,000 hands, many sizes everywhere (8 trainings) | 247 ± 19 | 110 ± 13 | 127 ± 13 |
| A million hands, many sizes only before the flop (2 trainings) | 389 ± 12 | 20 ± 7 | 21 ± 7 |

- The figures of the plain file and the first patch are the first page's; neither was played again. All were judged on the same deals (1,319,249), so the errors by deal are partly shared.
- Here the error by deal is the larger one in all three rows. No program made an illegal move, and no run failed.
- **What it doesn't say:** two trainings aren't many, and this is one kind of learner. How the second patch does at the exam's tables wasn't asked here.
- `reading.txt` is the output of `../../adapting/read.py curve` on this folder; the plays themselves are in `evals/`, and what the learners won on the way in `runs/`.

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

**The same rounds as the first training: 1,221,288,141** (`ROUNDS=1221288141 MINUTES=600`; the program stops at the rounds itself). The manager's answer of 12:28 UTC to my question, because the commit's command said
150 minutes and the page asks for the same rounds: a repeat has to be the same training on other cards, and minutes depend on the machine. Minutes only stop the program, they change nothing in the training.

A first start at 12:23 UTC with 150 minutes was stopped after a minute and a half, in the step that lists the flops, before the training. Started again from nothing at 12:25 UTC. Rounds and minutes both go beside the figures.
If it would run past 17:30 UTC, a headline says so.

12:53 UTC: the training step began at 12:40, and in its second six minutes it played 76 million rounds. This machine is faster than the first (about 100 minutes instead of 150), so it ends at **about 14:20 UTC**. The learners follow.

14:07 UTC: **trained.** 1,221,288,141 rounds in 87 minutes (the first training: the same rounds in 150 minutes on its machine), 14,961,614 bytes, sha256 5af5076b... The file stays on this machine.

**No word on "agrees" yet.** The manager put D's exam first (13:50 UTC), so the learner against this patch is played after it, or on another machine. The line above stays as it is.

26 Dec 2026, 19:07 UTC: D's exam is through on this machine, and nobody else had taken this job, so **the learners against the second patch are playing now** (`../learn.sh`, `from=1.6`, commit f4ad455db). The line above is unchanged.
