# Big pots: ask our other files when three or more are in

**Read once, 1 January 2027, 17:29:13 UTC: YES. Asking the other files with three or more in wins +1.46 ± 0.24 bb/100 in whole evenings at four strong tables,** six errors over nothing, 120 evenings of 150 hands a table on fresh cards, today's best bot with this one piece against itself without it:

| Table | bb/100 | flop | turn | river |
| --- | ---: | ---: | ---: | ---: |
| the outside bot | +0.38 ± 0.44 | +0.11 ± 0.13 | +0.27 ± 0.39 | -0.01 ± 0.15 |
| `second` | +2.24 ± 0.61 | +1.12 ± 0.21 | +1.05 ± 0.52 | +0.07 ± 0.17 |
| `small` | +1.52 ± 0.36 | +1.04 ± 0.20 | +0.04 ± 0.21 | +0.44 ± 0.29 |
| five of ours, who think | +1.72 ± 0.47 | +0.54 ± 0.15 | +0.97 ± 0.39 | +0.21 ± 0.14 |
| **all four** | **+1.46 ± 0.24** | | | |
| the three strangers | +1.38 ± 0.28 | | | |

All three points of the rule say yes. Most of it (+0.5 to +1.5 a table) comes from steps that our own file mixes anyway. It costs about a tenth of a second a move. The piece goes into the arm `everything` ([evenings](../../lean_on_several/evenings/README.md)) and, if that holds, into the next exam. What an enemy who knows our whole way of playing wins from it is still not measured; [ATTACKER.md](../../lean_on_several/ATTACKER.md)'s `fcpa6` is asked about the whole form now. The rows lie on the seventeen machines' branches (`big_pots/rows/test/`).

31 December 2026, $0. What follows is the plan as it stood before the first hand.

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

(Written 20:47 UTC; the number of evenings 22:47 UTC.) One set, **120 evenings of 150 hands a table**. Nobody looks at a figure before it is whole: every evening at every table. Until then [`read.py`](read.py) shows only how many are there, the errors, and the hours that are left. **YES** if all of these hold, else **NO**:

1. at all four tables together, each counted alike, at least **2.5 errors** over nothing;
2. at the three strangers' tables together at least **1.5 errors** over nothing;
3. at no single table 2 errors behind.

**A YES adopts nothing.** It says that this piece goes into the exam of the pieces, which decides on fresh cards.

**What it can't say:** nothing about weak tables, where the council is open and nobody is asked; nothing about somebody who holds all of these files; and nothing about `many=`, the thinking with three or more in, which wins a part of the same money and doesn't go with this word.

## Can it be seen, and how long does it take?

**Yes, easily.** Two bots are held against each other on the same cards, and they differ only in 5 or 6 of 100 hands. So nearly all of the luck falls away.

**Practice in the lab** (8 evenings of 150 hands a table with the kit itself, lab files, practice cards, never counted; twelve were planned, and I stopped after eight to free the machine for the next count):

| Five of | Noise of one evening, bb/100 | Seconds of one core for it | The figure (practice, it says nothing) |
| --- | ---: | ---: | ---: |
| the outside bot | 1.8 | 87 | +0.7 ± 0.6 |
| the lab's stranger B | 2.9 | 65 | +1.3 ± 1.0 |
| the lab's coarse stranger | 2.6 | 57 | +1.9 ± 0.9 |
| our own bot, thinking | 2.7 | 204 | +2.6 ± 1.0 |

The panel's arms have a noise of 8 to 12 an evening, so this is about 15 times cheaper to see. All four together: +1.6 ± 0.5 in whole evenings, where the count of one move at a time said +1.3 to +1.5. Eight evenings are few, but the two ways agree.

**What it takes on the real files.** I reckon with twice the lab's seconds and one and a half times its noise, because the files are bigger; a third is added for loading and waiting.

| Evenings a table | Error at all four tables together | A true gain of 1 bb/100 is | Hours of machines (4 cores) | On nine machines |
| ---: | ---: | ---: | ---: | ---: |
| 40 | 0.30 | 3.3 errors | 3.5 | 25 minutes |
| **120** | **0.17** | **5.8 errors** | **10** | **1.2 hours** |

**So the manager's 0.3 costs about 3.5 hours of machines, and I plan 120 evenings, because that is still only an hour and a quarter on nine machines.** Then even half of the lab's gain would be seen. If the first round shows that an evening takes far longer than that, nothing changes but the end: the number of evenings stays.

**The time for a move:** 0.09 seconds at half of these decisions and 0.22 at the longest of 40 (lab files, one core), where our bot takes no time at all today. The clock on the real files runs with machine 1/7's share.

**Memory:** the ruler holds our file, the four that are asked and the table's own. In the lab it took 7.5 GB at the outside bot's table, most of that the big file itself, which can be let go. **Nothing else of that size may run beside it:** one practice evening here was killed for memory while another count ran (it was played again).

## The start

Each machine (4 cores, 15 GB of memory, $0) needs what tonight's panel needs: `five` with its mend, the four files made by `../advisers.sh`, and the files of the tables that it plays.

| Machines | Tables | Shares |
| --- | --- | --- |
| the two that have the outside bot | `TABLES=bot` | 1/2, 2/2 |
| the seven others | `TABLES=second,small,think` | 1/7 to 7/7 |

```
git fetch origin <COMMIT>; git worktree add --detach ~/big-pots-tree <COMMIT>; cd ~/big-pots-tree
SET=test MADE=yes TABLES=bot COMMIT=<COMMIT, whole> MACHINE=K/2 BRANCH=<its own> bash docs/research/runs/strong_map/big_pots/play.sh
SET=test MADE=yes TABLES=second,small,think COMMIT=<COMMIT, whole> MACHINE=K/7 BRANCH=<its own> bash docs/research/runs/strong_map/big_pots/play.sh
```

`look` and `stop` in the place of nothing at the end of the same line, with the same `SET=` and `TABLES=`. After any stop the same line goes on. Stops, pushes every 15 minutes and shares of a machine that is gone work as in the panel's kit, of which this is a copy with another arm. Before anything counts, a machine plays 40 hands of practice at its first table; `look` then says so.

**To read it, once, when every share's last headline is there:** `python3 -B docs/research/runs/strong_map/big_pots/read.py docs/research/runs/strong_map/big_pots/rows/test/*.tar.xz`. It shows no figure before the set is whole, and then YES or NO.

**Seeds** (block 1,322,641 to 1,322,680): the test's tables 641 (the outside bot), 642 (`second`), 643 (`small`), 644 (our own); the clock 645; practice 651 to 654 and 660.

## What shows that it works

- **Off is today's bot,** to the last bit: `the_word_changes_nothing_where_it_has_nothing_to_say` and the other tests of the asked files pass unchanged (`engine/crates/search/tests/adviser.rs`).
- **Asked where it should be, and nowhere else:** `with_the_word_they_are_asked_with_three_or_more_in` counts 266 questions with three or more in and 209 other moves, and with `only` none in pots of two; `the_pieces_together` has it beside every other piece; the nightly test opens our best bot's whole name with it, alone and with leaning in the same name.
- **It is refused beside `many=`,** which thinks in these pots itself.
- **The ruler leaves early:** a hand is left as soon as only two are in and both bots have played it alike, because nothing can differ any more (`--from-three yes`). In its test the figures are the same to the last digit as without it (`hands_in_which_two_cannot_differ_are_left`). With a council there is one small thing: in the hands that are left it plays on without thinking, so its notes on the others come partly from hands played so. The exams' ruler has done the same in small pots all along.
- **The nine shares** (1/2 and 2/2, 1/7 to 7/7) were run with a stand-in that plays nothing and only writes down how it is called: together they ask for all 120 evenings at each table, none twice, the clock runs once, the rows arrive on nine branches of a copy of the repository, and the reader shows no figure before the last share is there.
- **The kit with lab files** played 32 practice evenings with a stop and going on. What it hasn't seen are the real files: this container has none of them.
- All 726 tests of the searcher, the exam, the arena and play pass.

## Trade-offs

- **Asking plays one move for sure where the file mixes.** An enemy who knows our whole way of playing can use that. The step has a mean lead over five files behind it and is never an all-in, but what such an enemy wins from it here isn't measured. It is a question for the exam of the pieces.
- **`many=` is the other way to win here,** and the two don't go together. Which of the two goes into the bot, if both say yes, is the exam's question too.
