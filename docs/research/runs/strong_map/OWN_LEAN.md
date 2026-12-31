# Leaning on our own four advisers, on the river

**Status, 31 December 2026, 16:42 UTC: THE PLAN, written before the first counted hand.** $0, one free machine, about four hours. It adopts nothing.

**Like you're five:** our bot thinks on the last card as if the other player were perfect. Now it may think: "he is probably like one of my friends, but maybe not." The first test did that with friends who sit in our exam, and it won at every table. Our real bot can't take those friends along. So here it asks the four that we made for it.

## Why

claude/search-road-1 read its first test at 16:35 UTC (`../lean_on_several/README.md` there): a river solve in which the others follow several files with chance p wins +1.06 ± 0.09 bb/100 at p = 0.5 and +1.82 ± 0.13 at 0.75 over today's river thinking, at each of three tables, also at `small`, where playing the files' favourite move outright loses 5. But it leaned on `second` and `small`, and those sit in our exam. The bot can only lean on files of its own: [ADVISERS.md](ADVISERS.md).

## What is played

The same program and engine as there (`strong_map`, commit 8964e0e06), the same three tables: five of the outside bot, of `second`, of `small`. River decisions in pots of two; each form is paid for its mix of moves by 4,000 play-outs against whoever really sits there. [own_lean.sh](own_lean.sh).

| Form | What it is |
| --- | --- |
| today | today's river thinking, the zero |
| the step | the move with the best mean lead over all five files, played outright |
| lean 0.5, lean 0.75 | on `near`, `elder`, `other` and `coarse` beside our own file |
| lean 1 | the end of the dial: "he surely is one of them". A look: how far does it still pay? |
| lean 0.75 without `coarse` | A look: does the coarse one help? |

**240,000 hands a table,** six blocks of 40,000 that take turns over the tables, seeds 1,322,441 (the outside bot), 1,322,442 (`second`), 1,322,443 (`small`). Read once, when all blocks are there; before that only counts and seconds.

## What counts as a yes

For lean 0.5 and lean 0.75, each by itself: **over today's thinking by 3 errors at the three tables together, and behind it at none.** If both say yes, 0.75 goes on if it is ahead of 0.5 by 2 errors together and behind it at no table; else 0.5. A yes goes on to the turn and to whole evenings (the panel's pick, claude/fresh-eyes-1), and from there to an exam. The two looks decide nothing.

## What it can't say

One decision at a time; what an enemy makes of it who knows p and the files (the program `truth` with `attack` is there for that, and it has to be asked before any exam adopts a leaning bot).
