# The panel: which of our files do we ask, and how do we listen?

31 December 2026, $0. **Status, 16:05 UTC: ready to start. No counted hand has been played.**

**Like you're five.** Our bot thinks, and then it may ask friends: "Is there a better move?" The friends are other files of ours. A friend who sees the cards just as our bot does makes the same mistakes, so his yes is worth nothing. So we ask friends who sorted the cards in their own way. Do we listen to the one who is most like us, to the average of four, or only to a move that nobody minds?

## Why now

- The last reading (12:15 UTC): `four-flopturn` as the second file wins +1.14 ± 0.30 bb/100 over the same bot without it, but it loses 2.06 ± 0.51 at `small`, all of it on the river. The answer was NO. It has the very same river card groups as our own file, so on the river the two aren't two opinions.
- The lab (claude/mixed-pots-1, b9f258995): on 36,000 fresh hands the mean of four files, each with card groups of its own, is 4.1 ± 1.1 bb/100 ahead of the pair and 6.8 ± 1.3 over the thinking alone.

## What is compared

**The bot is our best one,** [`next`](../../exam/told/FROZEN_NEXT.md), to the letter: its file with the mend, its council, told that it sits alone, its thinking. **Every arm is this bot with other files asked while its council is shut** (`adviser-when=shut`), **less the bot itself.** All sit in one chair on the same cards and share each solve, so the difference is the advised moves alone (`forks`, `more:A than B`).

| Arm | Asked beside our own file | The move that is played in place of the thinker's |
| --- | --- | --- |
| a) `near` | `near` | both have the same favourite, each ahead of our bot's own mix by more than one error |
| b) `mean-of-four` (the lab's) | `near`, `elder`, `other` | the move whose *mean* lead over all of them is the largest, if that is more than one error of its own. One of them may be against it |
| c) `mean-of-five` | the three and `coarse` | the same |
| d) `least-of-five` | the three and `coarse` | the move whose *smallest* lead is the largest, if every one of them has it ahead by more than one error. It needn't be anybody's favourite |
| e) `mean-of-six` | the four and `four-flopturn` | the mean again |

- Never an all-in, never a bet that only the thinking has, and nobody is asked with three or more in ([`../../pieces/README.md`](../../pieces/README.md)). 1,000 play-outs a move for each file.
- **Who they are:** [`advisers.txt`](advisers.txt) has each one's sha256 and how its card groups are built, [`arms.txt`](arms.txt) the arms. `near` and `coarse` have our file's tree with 60 and 12 groups of their own; `elder` and `other` are made by the recipes of the lab's strangers, with other bet sizes and 60 and 40 groups. None of them sits at a table.
- **`MADE=yes`:** a machine may play with copies of the first four that it made itself by the recipe (`../advisers.sh`). They are of the same kind and never the same to the byte. Then their sha256 goes into the rows, and the reader says how many machines played which way.

**The four tables, five players each:** the outside bot, `second` and `small` (the three strangers), and our own bot, which thinks (`minds:`, its council shut).

## The rule, written before any hand is played (16:05 UTC)

**Two sets, on evenings of their own.** Nobody looks at a figure before its set is whole: every evening of it at every table. Until then `read.py` shows only how many are there, the errors, and the hours that are left.

**1. The pick** (all five arms, 120 evenings of 150 hands a table).

- **`mean-of-four` goes on,** for the lab has shown it, unless another arm is ahead of it by **2 errors** over the four tables together, evening by evening on the same cards. Of several such arms the one that wins the most goes on.
- An arm that is 2 errors behind at any single table is out. If that is `mean-of-four` itself, the one of the others that wins the most goes on.
- *Added here, for the manager to strike out:* if whoever goes on wins nothing at all, the answer is NO, and no check is played.

**2. The check** (the picked arm alone, on fresh evenings, read once). **YES** if all of these hold, else **NO**:

- at all four tables together, each counted alike, at least **2.5 errors** over nothing;
- at the three strangers' tables together at least **1.5 errors** over nothing;
- at no single table 2 errors behind;
- the error of all four together is at most **0.35**.

**How long the check is** follows from the arm's error in the pick and from nothing else: so many evenings that the error comes to 0.33, at least 200 a table. `read.py` says the number with the pick. If the check is whole and its error is still over 0.35, no figure is shown, and `read.py` says once how many more it takes.

**A YES adopts nothing.** It says which form goes into the exam of the pieces. The pick's own figure is flattered; only the check's counts.

**What it can't say:** nothing about weak tables, where the council is open and nobody is asked, and nothing about an enemy who holds all of these files. Both belong into the exam.

## The sizes

**The pick: about 29 hours of machines, 2.5 hours on twelve. The check: about 35 to 70, 3 to 6 hours on twelve.** Good to a factor of one and a half; after the first round `read.py` says it from the real rows, without a figure.

| Five of | Noise of one evening of 150 hands, bb/100 (`four-flopturn` asked, 176 to 364 real evenings) | Seconds of one core for it, one arm and two files | Estimate for all five arms and six files |
| --- | ---: | ---: | ---: |
| the outside bot | 8.0 | 248 | 600 |
| `second` | 11.8 | 268 | 600 |
| `small` | 9.6 | 242 | 600 |
| our own bot, thinking | 11.4 | 561 | 900 |

- **Noise and time of one arm are measured on the real files:** the rows of the last reading, which was read at 12:15 UTC. With them 240 evenings a table give an error of 0.33 for all four together, and 120 one of 0.47.
- **What five arms cost more is measured in the lab** (7 evenings at the lab's `second`, 520 seconds with five arms and four files; a file more is about 45). Without the shared play-outs it was 1,300.
- **The forms with a mean are noisier,** because they play other moves more often and may go against one of the files: in the lab's 7 evenings 1.2 times in one form and 4 times in another, nearly all of that from a single evening. That is why the check's length is left to the pick's error.
- Waiting and loading add about a third.

**Seeds** (block 1,322,141 to 1,322,180, in [`seeds.json`](../../../seeds.json)): the clock 141; the pick's tables 142 (the outside bot), 143 (`second`), 144 (`small`), 145 (our own); the check's 146 to 149 in the same order; practice 161 to 170, never counted. Evenings are numbered from 1,000 on at every table.

## The start

Each machine (4 cores, 15 GB of memory, 5 GB of disk, $0) needs `five` in its small form with its mend, the five advisers in their small form, `small`, `second` and the outside bot with its cards, in `~/bots/NAME` or where the exams put them. All are looked for by their sha256. If one is missing the kit says which and stops, because every machine of a set has to play the same. Card groups that aren't in `~/abstraction` are built.

```
git fetch origin <COMMIT>; git worktree add --detach ~/panel-tree <COMMIT>; cd ~/panel-tree
SET=pick COMMIT=<COMMIT, whole> MACHINE=K/12 BRANCH=<a branch of its own> bash docs/research/runs/strong_map/panel/play.sh
SET=pick bash docs/research/runs/strong_map/panel/play.sh look
SET=pick bash docs/research/runs/strong_map/panel/play.sh stop
```

- **The check:** the same line with `SET=check PICK=<the arm> EVENINGS=<the number>`, both as `read.py` said them. Machine 1 of it first measures the seconds a move with and without the picked files (about 5 minutes).
- **One machine may play several shares:** when `MACHINE=1/12` is over, the same line with `2/12`, and so on.
- The rows are pushed every 15 minutes, unread, one file on top of what the branch holds (`rows/pick/machine-K-of-12.tar.xz`). The last headline says that they are all there.
- A file is never played with other card groups than its own (the engine compares the checksums), and two hands with every arm are played first, so that such a thing shows in the first minutes.
- **After any stop** the same line goes on. **If a machine is gone for good,** another takes its share over: the same `MACHINE=K/12`, its own `BRANCH=`, and `ROWS_OF=<the branch of the one that is gone>`.
- **A try on the real files, never counted:** `SET=try` (8 evenings a table of practice, all five arms), then `read.py` on its rows says noise and hours.

**To read a set, once, when every share's last headline is there:** `python3 -B docs/research/runs/strong_map/panel/read.py rows/pick/*.tar.xz`. It says the pick and the next start line, or for the check YES or NO.

## What is new in the engine

- **`adviser-form=least`** (arm d), and `adviser-and=`, `adviser-form=mean` from claude/mixed-pots-1 (fc043364f), together with `adviser-when=shut`. All off unless named.
- **The rows say which steps the figure comes from** (`--steps yes`, `Sums::first` in `engine/crates/exam/src/forks.rs`): each hand's part stands under the first step in which the panel leaves our bot's own mix: the street, what it is (fold, check, call, raise), and how often our bot makes it itself (under 1 in 100, under 1 in 10, more often). What follows from a step stands there too. So the pick's rows can say what a bot would win that never takes the rare steps: `read.py` prints it under its answer. **It decides nothing here;** a rule named after it needs evenings that nobody has seen. It costs no time and changes no figure.
- **The ruler plays each file out once for all arms that ask it** (`PlayOuts` in `engine/crates/search/src/adviser.rs`), instead of once for every arm.

## What shows that it works

- **`least`:** what all files pick is its answer too; it speaks more often than plain agreement and never with a move that one of them has behind (`the_smallest_lead_counts_and_nobody_may_be_against_it` in `engine/crates/search/tests/adviser.rs`).
- **Shared play-outs change nothing:** six advisers in all forms say the same with and without them (`whoever_shares_the_play_outs_says_the_same`), and three evenings of the ruler with five arms give the same rows to the byte (9,777 decisions, 5,103 forks), 2.6 times faster.
- **Old names play as before:** the program before and this one gave the same rows to the byte for `next` with a second file and `adviser-when=shut` (480 decisions).
- **All pieces in one name:** `the_pieces_together` has the panel's form in it, and the whole name of our best bot opens with it in every form (`engine/crates/exam/tests/whole.rs`).
- **The sum by first steps** loses nothing, and each class is what a bot with that step alone wins (`a_sum_by_first_steps_says_what_each_step_wins` in `engine/crates/exam/tests/forks.rs`). With it and without it, the kit's four tables gave the same rows to the last digit (16 evenings of practice, 1,175 decisions), so machines on the kit's first commit (2727eb7ac) and on this one play one and the same set. Rows of the first commit just don't say the steps.
- **The kit with lab files** (short evenings, practice, never counted): shares 1/2 and 2/2, a stop and going on, other files than before refused, the rows of a machine that is gone taken over, the check with its clock, pushes to a copy of the repository. The reader was tried on made-up rows for every branch of the rule.
- **Not tried here:** the real files. If one of them isn't the right one, the first headline says so.
