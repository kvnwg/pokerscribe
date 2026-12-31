# The panel: which of our files do we ask, and how do we listen?

31 December 2026, $0. **Status, 19:11 UTC: ready to start. Tonight f) and k) alone are played, by a rule of their own (below); g) and h) ran from 18:44 UTC on and are stopped, their rows unread. Of the first kit (commit 2727eb7ac, five arms) one machine played a part of its share; nobody looked at a row, and none of it counts here.**

**Like you're five.** Our bot thinks, and then it may ask friends: "Is there a better move?" The friends are other files of ours. A friend who sees the cards just as our bot does makes the same mistakes, so his yes is worth nothing. So we ask friends who sorted the cards in their own way. Do we do what they like best on average, or only what nobody minds? Or do we go on thinking for ourselves, and just keep in mind that the other player may well play as our friends would?

## Why now

- The last reading (12:15 UTC): `four-flopturn` as the second file wins +1.14 ± 0.30 bb/100 over the same bot without it, but it loses 2.06 ± 0.51 at `small`, all of it on the river. The answer was NO. It has the very same river card groups as our own file, so on the river the two aren't two opinions.
- The lab (claude/mixed-pots-1, b9f258995): on 36,000 fresh hands the mean of four files, each with card groups of its own, is 4.1 ± 1.1 bb/100 ahead of the pair and 6.8 ± 1.3 over the thinking alone.

- **Leaning on the files** (claude/search-road-1, `../../lean_on_several/README.md` on that branch, 16:35 UTC, 240,000 hands a table, one river decision at a time): a river solve that takes the other player for one of our files with chance 0.5 wins +1.11 ± 0.14 at the outside bot, +1.14 ± 0.17 at `second` and +0.92 ± 0.17 at `small`, with chance 0.75 +1.90, +1.88 and +1.67. The step by the mean of the same files loses 5.08 ± 0.43 at `small`. So there are arms that lean, and the rule is stricter at `small` (the manager, 16:35 UTC).
- **On fresh hands again** (the same branch, 5f9d6d3a7, 17:33 UTC): 0.75 wins +2.23 ± 0.14 and is 1.01 ± 0.10 ahead of 0.5. And leaning on our own file alone, with no other file at all, wins too: +0.77 ± 0.07 with 0.5.

## What is compared

**The bot is our best one,** [`next`](../../exam/told/FROZEN_NEXT.md), to the letter: its file with the mend, its council, told that it sits alone, its thinking. **Every arm is this bot with other files asked, or leant on, while its council is shut** (`adviser-when=shut`, `lean-when=shut`), **less the bot itself.** All sit in one chair on the same cards and share each solve that they have in common, so the difference is what the files bring and nothing else (`forks`, `more:A than B`).

| Arm | Beside our own file | What is done with them |
| --- | --- | --- |
| b) `mean-of-four` (the lab's) | `near`, `elder`, `other` | asked for a move: the one whose *mean* lead over our bot's own mix is the largest over all of them is played, if that is more than one error of its own. One of them may be against it |
| c) `mean-of-five` | the three and `coarse` | the same |
| d) `least-of-five` | the three and `coarse` | the move whose *smallest* lead is the largest, if every one of them has it ahead by more than one error. It needn't be anybody's favourite |
| f) `lean-half` | the three and `coarse` | leant on, on the river: our bot thinks as always, but the other player is one of these files with chance 0.5 and else does what hurts us most (`lean=0.5`); with `TURN=yes` on the turn as well. It keeps mixing its moves |
| g) `lean-most` | the three and `coarse` | the same with chance 0.75; with `TURN=yes` on the turn as well |
| h) `lean-own` | nobody | leant on our own file alone, with chance 0.75. It needs no other file, so any machine can play it |
| k) `half-own` | nobody | leant on our own file alone, with chance 0.5; with `TURN=yes` on the turn as well |
| i) `mean-on-lean` | as in b) and g) | both in one name: it leans as g) does, and the files of b) may put a move in the place of what comes out |

- a) `near` alone and e) the mean with `four-flopturn` were in the first kit and are out: they would have taught the least.
- **`TURN=yes`** is for the case that leaning on the turn says yes on claude/search-road-1 before the start. It must be the same on all machines; each row pack says which it was, and `read.py` refuses a set with both.
- Asked: never an all-in, never a bet that only the thinking has, 1,000 play-outs a move for each file. Leant on: the brake stays (no move that our file makes less than once in 100). Neither with three or more in ([`../../pieces/README.md`](../../pieces/README.md)).
- **Who they are:** [`advisers.txt`](advisers.txt) has each one's sha256 and how its card groups are built, [`arms.txt`](arms.txt) the arms. `near` and `coarse` have our file's tree with 60 and 12 groups of their own; `elder` and `other` are made by the recipes of the lab's strangers, with other bet sizes and 60 and 40 groups. None of them sits at a table.
- **`MADE=yes`:** a machine may play with copies of the four that it made itself by the recipe (`../advisers.sh`). They are of the same kind and never the same to the byte. Then their sha256 goes into the rows, and the reader says how many machines played which way.

**The four tables, five players each:** the outside bot, `second` and `small` (the three strangers), and our own bot, which thinks (`minds:`, its council shut).

## The rule, written before any hand of these arms is played (18:00 UTC)

**Two sets, on evenings of their own.** Nobody looks at a figure before its set is whole: every evening of it at every table. Until then `read.py` shows only how many are there, the errors, and the hours that are left.

**1. The pick** (all arms, 120 evenings of 150 hands a table).

- **`mean-of-four` goes on,** for the lab has shown it, unless another arm is ahead of it by **2 errors** over the four tables together, evening by evening on the same cards. Of several such arms the one that wins the most goes on.
- An arm that is 2 errors behind at any single table is out, **and at `small` one that is more than 1 error behind** (the manager's change, 16:35 UTC). If that is `mean-of-four` itself, the one of the others that wins the most goes on.
- **An arm that leans on other files (f, g, i) goes on only if it is also 2 errors ahead of `lean-own` (h);** else `lean-own` goes on in its place, because it is simpler and asks for nothing (the manager, 17:36 UTC, for g; I hold i to the same, and f to `half-own` (k), which leans as much as f does). This holds even if `lean-own` itself isn't 2 errors ahead of `mean-of-four`. If `lean-own` is out, it is in nobody's way.
- If whoever goes on wins nothing at all, the answer is NO, and no check is played.

The pick is whole when each of the arms has all its evenings. If one was never to be played, whoever decides so says it here before a figure is read, and reads with `--only`.

**2. The check** (the picked arm alone, on fresh evenings, read once). **YES** if all of these hold, else **NO**:

- at all four tables together, each counted alike, at least **2.5 errors** over nothing;
- at the three strangers' tables together at least **1.5 errors** over nothing;
- at no single table 2 errors behind;
- the error of all four together is at most **0.35**.

**How long the check is** follows from the arm's error in the pick and from nothing else: so many evenings that the error comes to 0.33, at least 200 a table. `read.py` says the number with the pick. If the check is whole and its error is still over 0.35, no figure is shown, and `read.py` says once how many more it takes.

**A YES adopts nothing.** It says which form goes into the exam of the pieces. The pick's own figure is flattered; only the check's counts.

**What it can't say:** nothing about weak tables, where the council is open and nobody is asked, and nothing about an enemy who holds all of these files. Both belong into the exam.

## Tonight: f) and k) alone (the manager, 31 December 2026, 19:12 UTC, before any row was read)

**What is played tonight:** the pick's evenings at each of the four tables with `lean-half` (f: chance 0.5 on the four files beside our own) and `half-own` (k: chance 0.5 on `five` alone) and nobody else, both on the turn and the river (`ARMS=f,k TURN=yes`).

- **Why no longer 0.75:** the enemy is read since (claude/search-road-1, 042a9ceec, 18:57 UTC). Somebody who knows everything about us wins 11.2 ± 0.2 bb/100 more on the river from a bot that leans with 0.75 than from today's thinking, and only 2.2 ± 0.1 more from one that leans with 0.5. And 0.5 still wins 1.14 ± 0.06 of the 1.88. So 0.75 is out as our bot's form.
- **g) and h) were the plan from 18:06 UTC on** (also the manager's) and were played from 18:44 UTC until this change. They are stopped, and their figures aren't read. I have looked at their errors alone, for the number of evenings below.
- **Why these arms and not the others:** in 480,000 hands a table leaning wins at every table, where the step by the mean loses 4.8 at `small`; the arms that lean are far calmer; and one set of them fits before tonight's exam. When b, c, d and i are played, on the same evenings, is the manager's word.

**The rule for tonight, in the place of the one above** (word for word the one of 18:06 UTC, with f in g's place and k in h's):

1. An arm that is more than 1 error behind at `small`, or 2 errors behind at any table, is out.
2. f goes on over k only if it is **2 errors ahead of it,** evening by evening on the same cards; else k.
3. What the one that goes on wins at all four tables together, each counted alike, over nothing: **at least 3 errors: straight into the exam of the pieces,** whose strong part has two tests on fresh cards of its own, and no check is played. **Between 2 and 3: the check decides,** as written above. **Less than 2: NO.**
4. If the turn says NO for 0.5 on claude/search-road-1 (read there at about 20:10 UTC), these rows aren't used for the exam's form, whatever they say, and the form that leans on the river alone goes into the exam on the river's own figures.

- *How I read the first point (mine):* if one of the two is out, the other goes on alone and has to pass the third point by itself. If both are out, the answer is NO.
- *What no check means (mine):* the figure that sends an arm into the exam is the pick's own, the better of two that much resemble each other, so it is flattered a little. Nothing is adopted by it; the exam decides on fresh cards.

**80 evenings or 120.** The manager asks for 80 if they bring the error to 0.3 at the four tables together. The rows of g and h can't say that for f and k: with 0.75 one evening has a noise of 5 to 7 bb/100 (8 evenings at `second`, 4 at `small`, errors only), so 80 would give 0.3 to 0.4; with 0.5 it was less than half of that in the lab. So their own errors say it. **The machines play 120 in order. As soon as the first 80 of both arms are there at all four tables, and each arm's error with them is at most 0.3, these 80 are the set and are read; evenings after them don't count, even if some are there. If not, the set is all 120.** `read.py --tonight` does this by itself, and says the errors without a figure.

**To read it, once:** `python3 -B docs/research/runs/strong_map/panel/read.py --tonight rows/pick-2/*-fk-*.tar.xz`. It refuses rows without `TURN=yes`, and shows no figure before the set is whole.

**The machines don't all hold every file,** so each says which tables it plays (`TABLES=`). The shares are counted within them:

| Machines | Tables | Shares |
| --- | --- | --- |
| shared-tree-1, exam-four-1 (with the outside bot, without `small`) | `TABLES=bot` | 1/2, 2/2 |
| cheaper-safety-1, next-tree-lines-2, big-pots-1, exam-thinker-lines-6, one-bot-lines-amateur, better-reading-1, exam-thinker-review-1 | `TABLES=second,small,think` | 1/7 to 7/7, in this order |

The start line of each, with its own K/N and its own branch:

```
SET=pick ARMS=f,k TURN=yes MADE=yes TABLES=bot COMMIT=<COMMIT, whole> MACHINE=K/2 BRANCH=<its own> bash docs/research/runs/strong_map/panel/play.sh
SET=pick ARMS=f,k TURN=yes MADE=yes TABLES=second,small,think COMMIT=<COMMIT, whole> MACHINE=K/7 BRANCH=<its own> bash docs/research/runs/strong_map/panel/play.sh
```

About 2 to 2.5 hours for each of the nine for 120 evenings, 1.5 for 80 (from the first real rows: 350 seconds of one core for an evening of two arms at `second`, 330 at `small`). For the check it is the same line with `SET=check PICK=... EVENINGS=...` in the place of `SET=pick ARMS=f,k`.

## The sizes

**The pick: about 35 hours of machines, 3 hours on twelve and 3.5 on ten; with `TURN=yes` about 40, 3.5 and 4. The check: about 30 for an arm that leans, 2.5 hours on twelve, and up to 70 for one that is asked, 6 hours on twelve.** Good to a factor of one and a half; after the first round `read.py` says it from the real rows, without a figure.

| Five of | Noise of one evening of 150 hands, bb/100 (`four-flopturn` asked, 176 to 364 real evenings) | Seconds of one core for it, one arm and two files | Estimate for all seven arms and five files |
| --- | ---: | ---: | ---: |
| the outside bot | 8.0 | 248 | 700 |
| `second` | 11.8 | 268 | 700 |
| `small` | 9.6 | 242 | 700 |
| our own bot, thinking | 11.4 | 561 | 1,050 |

- **Noise and time of one arm are measured on the real files:** the rows of the last reading, which was read at 12:15 UTC. With them 240 evenings a table give an error of 0.33 for all four together, and 120 one of 0.47.
- **What six arms cost more is measured in the lab** (4 evenings at the lab's `second`, 660 seconds with leaning on the turn too; the first kit's five arms were 520). Half of it is the first arm that asks; each arm that leans is about a tenth, since one solve answers for all hands at once. The step from there to the real files is an estimate. **`lean-own` alone** (`ARMS=h`): about 14 hours of machines for its 120 evenings, but then the bot itself is thought through once more; beside the others it costs a tenth.
- **The arms that lean are much calmer** than those that are asked: in the same 4 evenings a noise of 2 (0.5) and 5 (0.75) for one evening, against 13 and 17 for the means. Their check will most likely be the shortest one, 200 evenings.
- **The forms with a mean are noisier,** because they play other moves more often and may go against one of the files: in the lab's 7 evenings 1.2 times in one form and 4 times in another, nearly all of that from a single evening. That is why the check's length is left to the pick's error.
- Waiting and loading add about a third.

**Seeds** (block 1,322,141 to 1,322,180, in [`seeds.json`](../../../seeds.json)): the clock 141; the pick's tables 142 (the outside bot), 143 (`second`), 144 (`small`), 145 (our own); the check's 146 to 149 in the same order; practice 161 to 170, never counted. Evenings are numbered from 1,000 on at every table.

## The start

Each machine (4 cores, 15 GB of memory, 5 GB of disk, $0) needs `five` in its small form with its mend, the four files in their small form, `small`, `second` and the outside bot with its cards, in `~/bots/NAME` or where the exams put them. All are looked for by their sha256. If one is missing the kit says which and stops, because every machine of a set has to play the same. Card groups that aren't in `~/abstraction` are built.

```
git fetch origin <COMMIT>; git worktree add --detach ~/panel-tree-3 <COMMIT>; cd ~/panel-tree-3
SET=pick COMMIT=<COMMIT, whole> MACHINE=K/12 BRANCH=<a branch of its own> bash docs/research/runs/strong_map/panel/play.sh
SET=pick bash docs/research/runs/strong_map/panel/play.sh look
SET=pick bash docs/research/runs/strong_map/panel/play.sh stop
```

- **The check:** the same line with `SET=check PICK=<the arm> EVENINGS=<the number>`, both as `read.py` said them. Machine 1 of it first measures the seconds a move with and without the picked files (about 5 minutes).
- **Only some arms: `ARMS=h`,** or `ARMS=b,c,d`, by letter or name. A machine needs only the files that its arms use, so **`ARMS=h` starts without `near`, `elder`, `other` and `coarse`**. The rows join the others': the same evenings, the same cards, and to the last digit the same figures, whoever sat beside them. Each group of arms has shares of its own (say `ARMS=h` 1/4 to 4/4 and `ARMS=b,c,d,f,g,i` 1/8 to 8/8). Say `ARMS=` with `look` and `stop` too.
- **Only some tables: `TABLES=bot`,** or `TABLES=second,small,think`. Only these tables' files are asked for, the shares are counted within them, and folder and pack have their names in them (`rows/pick-2/machine-1-of-2-fk-bot.tar.xz`). Say `TABLES=` with `look` and `stop` too. Each evening's cards hang on its table and its number alone, so it doesn't matter who plays it.
- **One machine may play several shares:** when `MACHINE=1/12` is over, the same line with `2/12`, and so on.
- The rows are pushed every 15 minutes, unread, one file on top of what the branch holds (`rows/pick-2/machine-K-of-12.tar.xz`). The last headline says that they are all there.
- A file is never played with other card groups than its own (the engine compares the checksums), and two hands with every arm are played first, so that such a thing shows in the first minutes.
- **After any stop** the same line goes on. **If a machine is gone for good,** another takes its share over: the same `MACHINE=K/12`, its own `BRANCH=`, and `ROWS_OF=<the branch of the one that is gone>`.
- **A try on the real files, never counted:** `SET=try` (8 evenings a table of practice, all arms), then `read.py` on its rows says noise and hours.

**To read a set, once, when every share's last headline is there:** `python3 -B docs/research/runs/strong_map/panel/read.py rows/pick-2/*.tar.xz`. It says the pick and the next start line, or for the check YES or NO.

## What is new in the engine

- **`lean=SHARE`, `lean-on=FILE?tables=CARDS`** (as often as there are files), `lean-streets=`, `lean-known=`, `lean-when=shut`, from claude/search-road-1 (a4d089eb3 to 570f366b2) unchanged, together with the panel's words. Off unless named. `lean=` doesn't go with a second gear that holds on to the file on the river (`gear=...step=`): such a name is refused.
- **`adviser-form=least`** (arm d), and `adviser-and=`, `adviser-form=mean` from claude/mixed-pots-1 (fc043364f), together with `adviser-when=shut`. All off unless named.
- **The rows say which steps the figure comes from** (`--steps yes`, `Sums::first` in `engine/crates/exam/src/forks.rs`): each hand's part stands under the first step in which the panel leaves our bot's own mix: the street, what it is (fold, check, call, raise), and how often our bot makes it itself (under 1 in 100, under 1 in 10, more often). What follows from a step stands there too. So the pick's rows can say what a bot would win that never takes the rare steps: `read.py` prints it under its answer. **It decides nothing here;** a rule named after it needs evenings that nobody has seen. It costs no time and changes no figure.
- **The ruler plays each file out once for all arms that ask it** (`PlayOuts` in `engine/crates/search/src/adviser.rs`), instead of once for every arm.

## What shows that it works

- **Nothing moved in the arms that stayed:** `mean-of-four`, `mean-of-five` and `least-of-five` gave the same rows to the last digit with the first kit's program and with this one (4 lab evenings at each table, 680 decisions). And `lean-own` by itself on a machine without the other files gave the same rows as beside the six others (335 decisions).
- **The two engines together:** in `the_pieces_together` (`engine/crates/search/tests/yardstick.rs`) a bot that leans plays as the one without the word everywhere but on a river of two while the council is shut, and one that is also given moves by the files is the leaning one with their moves in it. The kit's own names, in every form, with `TURN=yes` and without, open on the whole bot (`engine/crates/exam/tests/whole.rs`). The tests that came with leaning pass on this tree (`engine/crates/search/tests/lean.rs`).
- **`least`:** what all files pick is its answer too; it speaks more often than plain agreement and never with a move that one of them has behind (`the_smallest_lead_counts_and_nobody_may_be_against_it` in `engine/crates/search/tests/adviser.rs`).
- **Shared play-outs change nothing:** six advisers in all forms say the same with and without them (`whoever_shares_the_play_outs_says_the_same`), and three evenings of the ruler with five arms give the same rows to the byte (9,777 decisions, 5,103 forks), 2.6 times faster.
- **Old names play as before:** the program before the panel and the first kit's gave the same rows to the byte for `next` with a second file and `adviser-when=shut` (480 decisions).
- **All pieces in one name:** `the_pieces_together` has the panel's form in it, and the whole name of our best bot opens with it in every form (`engine/crates/exam/tests/whole.rs`).
- **The sum by first steps** loses nothing, and each class is what a bot with that step alone wins (`a_sum_by_first_steps_says_what_each_step_wins` in `engine/crates/exam/tests/forks.rs`). With it and without it, the kit's four tables gave the same rows to the last digit (16 evenings of practice, 1,175 decisions).
- **`TABLES=`:** with a stand-in for the ruler that only writes down how it is called, the nine shares above (1/2 and 2/2, 1/7 to 7/7) play the same 120 blocks as one machine alone, each block once and with the same words. Files of tables that aren't named are never asked for. With the real program a share of `TABLES=bot` played on a lab machine without `second` and `small`.
- **Tonight's rule** was tried on made-up rows for every way it can go: f far ahead, f a little ahead, 80 evenings enough and not enough, one of the two out, both out, 3 errors, between 2 and 3, under 2, an evening missing, rows without `TURN=yes`.
- **The kit with lab files** (short evenings, practice, never counted): shares 1/2 and 2/2, a stop and going on, other files than before refused, the rows of a machine that is gone taken over, the check with its clock, pushes to a copy of the repository. The reader was tried on made-up rows for every branch of the rule.
- **Memory:** with g and h, `TURN=yes`, a whole block of the kit's size took 4.5 GB after 180 seconds at the lab's five who think and was still growing slowly; a shorter one at a lab stranger's table 5.8 GB at its peak. What it keeps is bounded by number, not by time. The machines have 15 GB. If the ruler is killed for memory all the same, `ARMS=g` and `ARMS=h` one after the other need less, and their rows join.
- **The real files:** this container has none of them. The kit has played on them with g and h since 18:44 UTC on the machines above. Before a machine counts anything it plays two hands of practice with all its arms at its own first table; `look` then says "the first two hands of practice played". If one of the files isn't the right one, the first headline says so.
