# Big pots: ask our other files when three or more are in

31 December 2026, $0. **Status: the plan is being written. Nothing is played yet that counts.**

**Like you're five.** When only one other player is left in a hand, our bot stops and thinks. When two or more others are left, it doesn't: that is too much to think about, so it plays what it once learned by heart. In our small lab we tried something cheap there: our bot asks four friends, other files of ours, "What would you do, and how good is it?" In the lab that won. Now we want to know if it also wins with the real, big files.

## Why

- **The figure behind it** ([`../README.md`](../README.md), "The same with three or more in"): in the lab, one move at a time, over the file alone, asking other files wins about 1 bb/100 at every kind of table, with the coarse file among them +1.3 ± 0.2.
- **Our best bot leaves these hands alone today.** The panel ([`../panel/README.md`](../panel/README.md)) asks and leans where two are left, and never here. So whatever is won here comes on top.
- **How often** (the lab's count): our bot has about 8 decisions of this kind in 100 hands. The step by the mean is another than the file's in 5.6 of 100 hands, the step that two agree on in 2.5.

## What is compared

**The bot is our best one,** [`next`](../../exam/told/FROZEN_NEXT.md), to the letter. **The arm is this bot, which asks the other files on every street after the flop that begins with three or more in, while its council is shut** (`adviser-many=only`, `adviser-when=shut`), **less the bot itself,** in one chair on the same cards (`forks`, `more:A than B`).

**The form: the move with the largest mean lead over all five files** (our own, `near`, `elder`, `other` and `coarse`), if that lead is more than one error of its own (`adviser-form=mean`). It was picked in the lab by a rule written beforehand ([`../README.md`](../README.md), "Which form goes to the real files?", read 22:16 UTC): **+1.34 ± 0.18 at three tables together and +1.53 ± 0.14 at a coarse stranger's,** where the step that two files agree on wins +0.99 ± 0.16 and +0.52 ± 0.10.

- Asked: never an all-in, 1,000 play-outs a move for each file, as in the panel.
- **Who they are:** the panel's four ([`../panel/advisers.txt`](../panel/advisers.txt)), made by each machine itself (`MADE=yes`, `../advisers.sh`). None of them sits at a table.

**The four tables, five players each:** the outside bot, `second` and `small` (the three strangers), and our own bot, which thinks (its council shut).

## The rule, written before any hand of the test is played

One set, EVENINGS evenings of 150 hands a table. Nobody looks at a figure before it is whole: every evening at every table. Until then [`read.py`](read.py) shows only how many are there, the errors, and the hours that are left. **YES** if all of these hold, else **NO**:

1. at all four tables together, each counted alike, at least **2.5 errors** over nothing;
2. at the three strangers' tables together at least **1.5 errors** over nothing;
3. at no single table 2 errors behind.

**A YES adopts nothing.** It says that this piece goes into the exam of the pieces, which decides on fresh cards.

**What it can't say:** nothing about weak tables, where the council is open and nobody is asked; nothing about somebody who holds all of these files; and nothing about `many=`, the thinking with three or more in, which wins a part of the same money and doesn't go with this word.
