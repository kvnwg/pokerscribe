# Which tree would the full-size training take? The plan and its rule

**The rule was written on 26 December 2026 at 06:15 UTC, before any row of the first test (`PLAN.md`) was opened, and before any file of this test was trained.** At 06:25 the manager changed what is trained, not the rule: fewer trainings, and longer ones. **At 06:59, still before any file of it was trained, the tree itself changed** (next paragraph). $0. It adopts nothing and buys nothing.

**The tree is now `six`, and it was `rich6`.** The one difference: `six` doesn't know the bet of one big blind after the flop. That bet took 1.8 of `rich6`'s 7.8 billion places, and a free rule for reading tiny bets (`tiny-check`, branch `claude/people-kind-1`) mends most of that hole at the table with any tree. (It was a pair of rules, `small-bets`, when the tree was changed. The other one costs 3.0 with ordinary people and is out.) So the tree keeps to what only a tree can give: sizes before the flop. `five` is `six` without the first raise to 6, as `rich5` was to `rich6`. **The rule below stays word for word, only the names changed.** The other session's thought of a second open on top (`six2`) is out: the first test says that `rich2` is behind `rich` by 0.80 ± 0.14 among strangers.

**Like you're five.** We know now that a bigger book of bets plays better, if it gets enough time to learn. There are two ways to make the book bigger. The plain way copies every page many times and needs a bigger, dearer machine. The shared way writes each page once and has room for more bets. Both get the same time to learn here. Is the shared book as good?

**Why now.** The look with longer trainings (`../next_tree/longer/`, 05:37 UTC) says that `wide` beats today's tree by 1.26 ± 0.11 among strangers, so a full-size training of a new tree will be proposed. This test says which tree.

| File | What it is | Places at 200 card groups |
| --- | --- | --- |
| `mwi` | Today's tree, `big-tree`'s | 8.25 billion: the 128 GB machine |
| **`wide`** | The plain bigger tree, every line its own copy. It is the measure here | 11.38 billion: the 256 GB machine |
| `rich` | Shared: re-raise of 1.25 pots, fourth bet of 1.1, five flop bets | 5.44 billion: today's machine |
| **`six`** | `rich`, and it also knows a first raise to 6 and a re-raise of 2 pots | 6.01 billion (6,012,835,315): today's machine with room to spare |
| `five` | `six` without the first raise to 6 | 5.50 billion (5,496,955,745): today's machine |

## The main test: `six` after 160 minutes against `wide` after 160 minutes

**One training a machine.** Machines 2, 3 and 4 of the longer look still have `wide` and `mwi` after 160 minutes with 36 card groups, and every row they played. `six` is trained there for the same 160 minutes and then plays the same deals, strangers, people and attackers.

- **Are they really the same hands?** `six_long.sh` proves it before it trains: it plays the first deals of every table again with `wide` and `mwi`, and compares with the old rows digit by digit. If one row differs, the two finished files play everything again with the new programs. That costs an hour and no training.
- **`wide` was chosen on these very deals,** so its luck speaks against `six`, not for it.
- **`six` trains at another hour than `wide` did,** and these machines run up to 15% faster or slower from hour to hour. The rounds stand beside the figures.
- Files after 40 and 80 minutes show the curve, if the disk has room. No rule reads them.

**What it can't see: the use of the new sizes.** Nobody here raises to 6 on purpose but the weak players and wide-T. So `six` is asked only whether it **loses** anything by knowing them. What it gains against a learner is another look: `GAIN.md`.

### The rule

Every figure is `six` minus `wide`, both after 160 minutes, on the same cards. The error over the machines is `PLAN.md`'s: the larger of how far they lie apart, and the cards' luck together with 0.2 for the luck of one pair's trainings. At least three machines. Read once by `decide.py read`, when all three are through.

**`six` may take `wide`'s place if all of this holds:**

1. **Among strangers** it isn't behind by 2 errors, and its gap less 2 errors is above -0.5.
2. **Weak tables:** on average it isn't behind by 2 errors.
3. **At every weak kind** its gap less 2 errors is above -2.
4. **Neither attacker** wins more from it by 2 errors.

**If one of them fails, `wide` stays the tree of the proposal.**

**Added at 07:38 UTC on 26 December by the manager, before `six` had finished its training on any machine: a fifth condition, what the big raises are good for.** No strong player in this lab raises to 6 on purpose, so the four points can't see whether knowing it helps. The hole finder can (`../exam/thinker/holes/habits.sh`, branch `claude/exam-thinker-review-1`): somebody sits among five copies of a file and plays as it does but for one habit, and the forks say what the habit wins him.

5. **Among five of `six`, two habits win less than among five of today's tree (`mwi`), each by 2.5 errors:** re-raising to 5 times instead of 3 (`three=5`), and that together with opening to 6 (`open=6+three=5`). Same cards, the files of 160 minutes of machines 2, 3 and 4, the error over the machines as above.

- **If point 5 fails, the big raises have no reason to be in the tree, and `wide` is proposed.**
- Against `big-tree` the first habit wins 2.93 ± 0.07 and opening to 6 alone loses 2.89 ± 0.08. So what there is to win here is mostly the re-raise, and that is in `five` as well.
- The rows are played when the long test is through, at about 11:00 UTC. The manager joins the program with the shared trees for it. `GAIN.md` is a second look at the same question and decides nothing here.


- **Why "not worse" is enough:** `six` needs about half of the memory (6.01 against 11.38 billion places) and today's cheaper machine, and it knows two more sizes that a learner used against us.
- **What this rule lets through:** a tree that is truly 0.2 worse among strangers passes point 1 about 6 times in 10, one that is 0.5 worse 1 or 2 times in 100 (worked out for an error of 0.12).
- The answer names the tree of a proposal. Money, the job and the exam each need their own yes.

## The second main test: `five` after 160 minutes

**ANSWER (read once with machines 2, 3 and 4, 26 December 2026: points 1 to 4 at 13:18 UTC, point 5 at 13:37): `five` holds all five points. `five` is the tree of the proposal, and `wide` isn't.** All figures: [`results/five_long.txt`](results/five_long.txt), [`results/habits.txt`](results/habits.txt)

| bb/100, 160 minutes, 36 card groups | **`five` minus `wide`: the rule** | `five` minus today's tree | `wide` minus today's tree |
| --- | --- | --- | --- |
| **1. Among strangers** | **+0.14 ± 0.13** (+0.21, +0.17, +0.03): yes | **+1.36 ± 0.13** | +1.23 ± 0.13 |
| By stranger: b, third, lean | -0.24, +0.18, +0.47 (± 0.14) | +1.09, +1.27, +1.74 | +1.33, +1.09, +1.27 |
| **2. Weak tables, mean** | **+0.42 ± 0.27** (+0.66, +0.71, -0.12): yes | **+0.79 ± 0.20** | +0.37 ± 0.15 |
| **3. Folk** | -0.18 ± 0.57, less 2 errors -1.32: yes | +0.24 ± 0.47 | +0.41 ± 0.39 |
| **3. Formula, amateur, learned** | +0.58, +1.03, +0.24 (± 0.2 to 0.3): yes | +0.71, +0.80, +1.40 (± 0.2) | +0.13, -0.24, +1.16 (± 0.2) |
| **4. fcpa6 wins more** | +0.1 ± 0.7: yes | -0.1 ± 0.7 | -0.2 ± 0.7 |
| **4. wide-T wins more** | **-61 ± 5**: yes | **-90 ± 5** | -29 ± 4 |
| `lean` with resized bets (no rule) | +0.11 ± 0.21 | +2.27 ± 0.22 | +2.16 ± 0.22 |

**Point 5, what the big raises are good for.** Somebody sits among five copies of a file and plays as it does, but for one habit. What the habit wins him, bb/100:

| The habit | Among five of `five` | Among five of today's tree | Among five of `wide` (shown) | **`five` less today's** |
| --- | --- | --- | --- | --- |
| Re-raises to 5 times instead of 3 | **-0.69 ± 0.12** | +2.67 ± 0.12 | +0.37 ± 0.12 | **-3.36 ± 0.12** (-3.39, -3.20, -3.49): yes |
| That, and opens to 6 blinds | -2.08 ± 0.13 | -0.83 ± 0.13 | -1.98 ± 0.13 | **-1.25 ± 0.14** (-1.09, -1.44, -1.22): yes |

- **The easy win by large re-raises is gone.** Against today's tree anybody who simply re-raises bigger wins 2.67. Against `five` he loses 0.69.
- **Opening to 6 is still as foreign to `five` as to today's tree.** That hole stays open, as written before.

**What points 1 to 4 say besides:**

- **"As good as `wide`", not "better":** +0.14 ± 0.13 is one error. But the rule asked only for that, because `five` needs half the memory and the cheaper machine.
- **My guess was wrong.** At 09:40 I gave `wide` two chances in three (`CHOICE.md`). `five`'s lead over today's tree went from 0.48 after 40 minutes (60 card groups) to 1.36 after 160 (36 groups). Those two didn't run the same race, so how much of that is time and how much is coarser cards can't be told apart.
- **No weak kind is under -1 against today's tree.** The folk are the least sure: +1.05, +0.24 and -0.59 on the three machines.
- **On machine 4 `five` got little practice.** Million rounds, machines 2, 3, 4: `five` 114, 77, 62, `wide` 102, 75, 102. So there it made only 0.6 of `wide`'s rounds in the same 160 minutes. Probably the machine was slower at that hour; the cause isn't checked. It speaks against `five`, not for it, and it is also the machine where `five` did worst.
- **What it means for the last word** (worked out at 13:21 UTC with `last_word.py`, changes no rule): if `five` is the tree, and `wide`'s lead with 60 card groups is just the 0.5 that is asked (± 0.16), the exam would take `five` with a chance of 0.78, and of 0.63 against `big-tree` with its patch. Both are above one half, and a larger lead only raises them. So then point 5 and the finer cards decide, and the chance is no further hurdle.
- **Beside the rule:** `wide` was chosen on these very deals, so its luck speaks against `five` too. On the other side, `five` is the best of five shared trees that were tried.

**Written on 26 December 2026 at 08:16 UTC, before a row of the quick test or of the long test of `six` was opened** (asked by the manager, 08:14). **Why:** knowing a first raise to 6 cost another bot 2.41 at one weak kind. If it costs `six` as much, the exam would refuse it 99 times in 100, whatever it wins among strong players (`../next_tree/one_tree/REVIEW.md`, branch `claude/next-tree-1`). `five` doesn't have that piece. So it gets its own long training now, not after everything else.

- **What runs:** `five_long.sh`. The same machines 2, 3 and 4, the same 160 minutes, deals, strangers, people and attackers as `six`. It takes `six_long.sh`'s programs and its proof that they play the old hands.
- **When:** as soon as the long test of `six` is through on a machine, **unless** by then `six` has been read, holds all five points, and has no weak kind under -1 against today's tree (its own figure, not less errors).
- **Its rule is the one above, word for word, with `five` in place of `six`:** five points, against `wide`. Read once by `TREE=five decide.py read`, when all three machines are through.
- **What the habits can show for `five`, said before any row:** it knows the re-raise of 2 pots and not the open to 6. To `five` an open to 6 is as foreign as to today's tree, and both read it alike. So `open=6+three=5` asks almost the same as `three=5` alone, and I expect about the same gap. **If `five` holds point 5, that speaks for the re-raise only.** It says nothing about what an answer to large opens would be worth: that hole stays as open as today, and `GAIN.md` measures it.

**Changed at 09:22 UTC on 26 December, after the quick test and before a row of either long test was opened: `five` goes first** (the manager, 09:17).

- **Machine 4 stops `six`** (its training had begun again at 08:49 after a restart) and trains `five` at once. **Machines 2 and 3** finish training `six`. If the manager sends the second command, they train and play `five` next, and the games of `six` come after that.
- **`five`'s rule doesn't change:** three machines, the same deals, one reading.
- **`six` then has two machines, and its rule asks for three. So its long test gets no answer,** its figures are only shown. The quick test has already taken it out.
- **`six-nearest` is dropped too** (the manager, 09:38, before a hand of it was played): the first raise to 6 is out for good after the quick test and the learners' look (`GAIN.md`). `readings.sh` isn't played. So nothing is left of `six` but its long rows, which are only shown.

**Point 5 for `five`: who plays it, written at 11:00 UTC before a hand that counts.** `habits_long.sh` on machines 2, 3 and 4, with main's own program (242b9a527 has the habits and the shared trees), 60 table numbers of 500 hands on each file, the same cards for both. Read by `habits_long.py`. Tried on machine 1's young files with 4 table numbers, so the direction there has been seen (re-raises +1.7 from today's tree, -0.6 from `five`). The rule was fixed at 08:16, before that. **All that is needed for the last step stands on [`LAST_WORD.md`](LAST_WORD.md),** still empty.

**Which tree is proposed, in this order:**

1. **`six`,** if it holds all five points, has no weak kind under -1 against today's tree, and the quick test doesn't take the 6 out.
2. **`five`,** if it holds all five points, and the quick test doesn't put `rich` in its place.
3. **`wide`.**

`six-nearest` keeps its own narrow way in (below), and it needs a second run on fresh cards. Every further candidate is one more try for luck at a bar of "not worse". So whichever tree it is, the proposal says how many were tried: `six`, `six-nearest` and `five`.

## Beside it, the quick test: what does the first raise to 6 cost?

**ANSWER (read once with machines 1, 2 and 4, 26 December 2026, 09:10 UTC): it costs 3.0 ± 0.2 bb/100 at the weak tables, so `five` takes the place of `six`.** All figures: [`results/quick.txt`](results/quick.txt)

| bb/100, 40 minutes, 60 card groups | `six` minus `five`: what the 6 does | `five` minus `rich`: the 2-pot re-raise | `five` minus today's tree |
| --- | --- | --- | --- |
| **Weak tables, mean** | **-3.02 ± 0.20** (-2.82, -2.96, -3.29) | -0.13 ± 0.19 | +0.82 ± 0.20 |
| Folk, formula, amateur, learned | -4.26, -2.72, -3.60, -1.51 (± 0.3 to 0.7) | +0.61, -0.50, -0.44, -0.19 (± 0.3 to 0.4) | +0.88, +0.56, +0.52, +1.31 (± 0.3 to 0.4) |
| **Among strangers** | -0.16 ± 0.16 | +0.17 ± 0.15 | +0.48 ± 0.16 |
| fcpa6 wins more | -1.7 ± 1.0 | +0.3 ± 1.0 | +1.5 ± 1.1 |
| wide-T wins more | **-64 ± 6** | **-41 ± 6** | -82 ± 7 |

- **Step 1: `six` is 15 errors behind `five` at the weak tables. The 6 goes out.** Step 2: `five` isn't behind `rich`. **`five` stays.**
- **So `six` as it stands can't be proposed any more, whatever its long test says.** `five` goes first now (above).
- **`six` still finishes its training on machines 2 and 3.** Whether another reading of raises to 3 or 4 would give the loss back isn't tried any more (above).
- **What the 6 is good for is real too:** the attacker who holds the whole file and bets any size wins 64 ± 6 less when the file knows the 6. That is the price of leaving it out, and the hole for a large first raise stays open.
- **The re-raise of 2 pots costs nothing that shows,** and wide-T wins 41 ± 6 less with it.
- Shown, no rule: against today's tree `five` holds four of the first test's five points. It is ahead by 3.0 errors among strangers, but at `third` only by 1.1 (2 asked).
- Million rounds, machines 1, 2, 4: `six` 23.5, 19.0, 22.9, `five` 23.9, 20.1, 24.5. `five` had 5% more, which can't explain 3 bb/100.

### The rule, as it was written before

`six.sh` on machines 1, 2 and 4 of `PLAN.md`: `six` and `five`, 40 minutes, 60 card groups, on the same deals as `mwi`, `rich` and the others there. `five` is there because the 6 is the doubtful piece at the weak tables.

**It can only make the tree smaller, in this order** (read once by `six.py read`, over the machines that are complete, at least two; the error as above):

1. **`five` instead of `six`** if `six` is behind `five` by 2 errors at the weak tables on average, or among strangers.
2. **`rich` instead of the one that is left** if that one is behind `rich` by 2 errors at the weak tables on average, or among strangers.

- **`rich` never had a long training.** If the quick test ends at `rich`, the proposal says that it was never held against `wide` that way, and asks for that first. For `five` the second main test does it.
- **Shown, no rule:** the five points of `PLAN.md` for both against `mwi`.
- 40 minutes with 60 card groups are a young file. A bigger tree looks worse there than it will be. So this test may drop the 6 wrongly, but hardly keep it wrongly.

## Which reading of foreign bets decides what

**Overtaken at 09:38 UTC on 26 December:** the 6 is out for good, so the other readings aren't played. The plain reading decides, as written.

**Written on 26 December 2026 at 07:04 UTC, before a row of either test existed.** A file must read a bet that it doesn't know as one that it knows. Every rule on this page stands on **the plain reading**, `read=never-all-in+near-all-in`, for all files alike. It draws lots between the two nearest sizes.

**Two more readings are played beside it, on the same cards, with the same files, without any training** (`readings.sh`):

| | What it is | Where | What it decides |
| --- | --- | --- | --- |
| **`six-nearest`** (`+nearest`) | A foreign size is always read as the nearer one. **Why:** with 2.5 and 6 on the menu, the lots take a first raise to 3 blinds for the 6 in 24 of 100 cases, one to 3.5 in 43, one to 4 in 58. So the file may fold too much against exactly the raises that weak players make. With `nearest` the border is at 3.7 blinds | Every table and both attackers, in both tests | Only what the next lines say |
| `six-tiny`, `wide-tiny` (`+tiny-check`) | The free rule for tiny bets after the flop: a bet nearer to a check than to the smallest one known is read as a check. The file of a proposal would play with it | Main test: resized bets, the weak tables, wide-T | **Nothing.** Shown |

- **`six` is judged as it is,** by the four points above and no other reading.
- **Only if `six` fails point 2 or 3 and no other, and `six-nearest` holds all four points,** the proposal may be `six` with that reading. **First both play once more on fresh cards** (the same files, no training), and `six-nearest` has to hold the four points there again. If not, `wide` stays.
- **An attacker can aim at a fixed border.** So fcpa6 and wide-T count against `six-nearest` as they do against `six`.
- The quick test's two steps stand on the plain reading too. `six-nearest` is shown there.

**And the first test comes first:** if `PLAN.md`'s reading says that sharing itself costs strength (`mwi-s` behind `mwi` by 2 errors among strangers, and `rich` not ahead), I say so at once, and the manager decides whether the main test goes on.

**That reading is done (06:47 UTC, `README.md`): sharing costs nothing visible among strangers** (`mwi-s` +0.10 ± 0.13), **and `rich` is a near miss** (+0.30 ± 0.14, no pass). So the main test goes on, and its rule stays as it was written.

## Commands

**The main test,** on machines 2, 3 and 4 of the longer look, as root, from the checkout of that machine's branch (`claude/next-tree-lines-3` here). About 3 and a half hours (estimated):

```
git pull --no-rebase --no-edit origin claude/shared-tree-1
M=3 setsid nohup bash docs/research/runs/shared_tree/six_long.sh > ~/six-long.txt 2>&1 < /dev/null &
sleep 30; tail -3 ~/six-long.txt      # says "build", or what is missing
```

- **It checks first:** that nothing else of a lab runs, every file and row it needs, the card tables' sum, 6 GB of disk (13 with the files on the way), 13 GB of memory. If something is missing it says what and stops within seconds.
- **It deletes nothing** and writes only into `~/next-tree-lab/longer/six`. If the disk has under 13 GB it leaves out the curve and goes on.
- Its lines go to `claude/next-tree-lines-M`, folder `shared_tree/lines/long-M`.

**The second main test,** on the same machines once `six_long.sh` has said "finished". About 3 hours and 20 minutes (estimated):

```
git pull --no-rebase --no-edit origin claude/shared-tree-1
M=3 setsid nohup bash docs/research/runs/shared_tree/five_long.sh > ~/five-long.txt 2>&1 < /dev/null &
# machine 4, now: it stops six_long.sh by itself, whatever that does, and trains `five`
STOP_SIX=now M=4 setsid nohup bash docs/research/runs/shared_tree/five_long.sh > ~/five-long.txt 2>&1 < /dev/null &
# machines 2 and 3, may be started now: it waits for the end of six's training, stops six_long.sh before its games, trains and plays `five`, then lets six_long.sh play
STOP_SIX=trained M=2 setsid nohup bash docs/research/runs/shared_tree/five_long.sh > ~/five-long.txt 2>&1 < /dev/null &
sleep 30; tail -3 ~/five-long.txt     # says "train five", or what is missing
```

- **The way of machines 2 and 3 (`STOP_SIX=trained`) was tried from 09:25 to 09:38 UTC** in the same miniature, from the first line to the last: it waited, stopped `six_long.sh` before its games, trained and played `five`, and then `six_long.sh` played its own games. The way of machine 4 (`STOP_SIX=now`) worked there for real at 09:22.
- **Tried on 26 December, 08:31 to 08:51 UTC,** in a miniature of the longer lab with the practice seeds: `six_long.sh` with its new tree from the build to the end, then `five_long.sh` with its training, every table, both attackers and the curve. The old hands came out digit for digit, no illegal move.

**The quick test,** on machines 2 and 4 of `PLAN.md` once `run.sh` has said "finished" (mine is number 1), from the checkout of `claude/shared-tree-lines-2` or `-4`. About 2 hours (estimated):

```
git pull --no-rebase --no-edit origin claude/shared-tree-1
M=2 setsid nohup bash docs/research/runs/shared_tree/six.sh > ~/six.txt 2>&1 < /dev/null &
sleep 30; tail -3 ~/six.txt           # says "train ...", or what is missing
```

- It needs 12 GB of disk. If there is less it says which old files nothing reads any more, and deletes none by itself.

- **Tried on 26 December, 06:48 to 06:55 UTC,** with trainings of a minute and few hands (seeds 1,319,111 to 1,319,120, never counted): both trainings, every table, the first attacker and the reader ran, no illegal move.

**The other readings** (no training, so they may wait for a free machine, but never beside a training). The same checkout, after the test there has said "finished":

```
M=2 setsid nohup bash docs/research/runs/shared_tree/readings.sh quick > ~/readings.txt 2>&1 < /dev/null &     # quick test's machines, about 25 minutes (estimated)
M=3 setsid nohup bash docs/research/runs/shared_tree/readings.sh long > ~/readings.txt 2>&1 < /dev/null &      # main test's machines, about 45 minutes (estimated)
```

- **Tried on 26 December, 08:51 to 09:06 UTC,** both ways, practice seeds, no illegal move. With the plain reading the programs with the new rule play the test's own hands digit for digit; the script proves that again on every machine before it counts anything.
- Read by `readings.py quick` or `readings.py long`, after `six.py` or `decide.py`.

The trainings: nothing else may run beside them, the trainings go by the clock. The same command goes on after a stop. Start them detached as above, and keep one waiting command open so that the container stays awake.

## Limits

- 36 or 60 card groups instead of 200, on 4 cores. A full-size file gets about 1.5 to 2 times as many rounds for each card group as the main test's (818 million over 200 groups, against 75 to 100 million over 36; estimated).
- One of the strangers has the sizes that `rich` was given.
- Equal time, not equal memory: here all of them fit.

## Trade-offs (safeguard 1)

| Choice | Possible cost, bb/100 | How it is seen |
| --- | --- | --- |
| Sharing forgets how the pot came about | The first test's `mwi-s` minus `mwi` | Points 1 to 4 |
| Knowing a first raise to 6 | Up to 1.38 at the weak tables (`../outside_bot/FOREIGN_AT_WEAK_TABLES.md`) | Points 2 and 3, and the quick test |
| `six` raises 0.75 of the pot after the flop, `wide` 0.4 and 1 | Not known | Point 1 |

## Seeds

- **Main test:** the longer look's block. Machine M has S = 1,318,801 + 8 (M - 1): the training of `six` is its held S+6, the training of `five` its S+7, and everything else is what was played there.
- **Quick test:** `PLAN.md`'s S = 1,319,041 + 12 (M - 1): trainings `six` S+10 and `five` S+11, both held until now. Cards as in `PLAN.md`.
- **Readings:** the cards of the test they stand beside. If the run on fresh cards is needed, machine M (2 to 4) takes S = 1,319,092 + 4 (M - 2): deals S, weak tables S+1, fcpa6 S+2, wide-T S+3.
- 1,319,089 to 1,319,091 are the learners' (`GAIN.md`), 1,319,104 to 1,319,110 held.
- Point 5: 1,319,092 to 1,319,094 (machines 2 to 4), practice 1,319,111. They had been kept for `six-nearest`'s fresh cards, which are not played any more.
