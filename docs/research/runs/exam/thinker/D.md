# The next exam: `D`, the bot that thinks on every street but stays near its book

**Status, 26 December 2026, 19:55 UTC: the first page says "ready to adopt, strangers missing" (`RESULTS_D.md`).** Strong files +4.85 ± 0.21, the outside bot alone +3.85 ± 0.30, weak tables +1.33 ± 0.33, no limit broken. No pass yet: our own two strangers still have to play. Who plays what for that stands in `LAST_PAGES.md`. Sixteen free machines, commit b0fd914f9, the first ones since 13:48 UTC. $0.

In plain words: `D` thinks on the flop, the turn and the river. But if its book almost never makes a move with a hand, `D` doesn't make it either. Among five of the outside bot it won 3.50 ± 0.37 more than the plain file, about twice what `C` wins there (`runs/anchored/full/README.md`). It also holds at the weak tables with the council on top (read at 12:51 UTC, below), so it sits this exam.

## What is different from `C`'s exam

**Two bots sit beside it, on the same cards:** our best file with the council and without search, and `C`. Nobody knows today which of them is our best bot when this is read.

| | |
| --- | --- |
| **Whom `D` has to beat** | Today's best at that moment: `C` if it passed and the owner took it, else the bot without search. It is written into the settings (`"against"`) **before any row is opened**, and the page prints it. The program refuses to read before that |
| **A clear win** | Over that one: 2.5 errors in test 1 and again in test 2, as always |
| **The limits** (2 at each weak kind, 0.75 among strong files in both seatings) | Against that one, against the bot without search, and against the fixed file R+. So they can't creep from thinker to thinker |
| **The attackers** | As for `C`: fcpa6 at most 5 more than from the plain file under the bot, wide-T at most 20 more than from R+. What they win more from `D` than from `C` stands beside it and decides nothing |
| **The other of the two** | `D`'s figures against it stand on the page too, and decide nothing |
| **Earlier tries** | `C`'s sitting is named on the page (`"tries before"`) |

Everything else is `C`'s exam: the same tables, checks, reading of the others' bets and rule, by the same program with `EXAM=D` in front (`kit/settings-D.json`, rows in `kit/rows-D/`). The program reads `C`'s page as before: 180 made-up pages came out the same, letter for letter, from this one and from 1bc86c927.

## Two switches: the new gate sits from the first hand, the patch in every bot or in none

**The gate is on** (the manager, 12:16 UTC), if it costs the whole exam at most about a tenth more (it costs 6 parts in 100, below) and the reviewer finds nothing against it.

**The patch is in our best bot since 13:25 UTC** (`runs/council/FROZEN_BIG_RAISES.md`; its last check: -0.51 ± 0.56, down to -1.64, where -2 was allowed). Its file still lies on one machine alone. That machine sends it only on the owner's own word in its chat (13:22 UTC). For this exam (the manager, 13:14 UTC) that means:

- **Its file isn't on the machines when everything else is ready,** which is how it looks: `"patch": null`. Nobody has it, the exam doesn't wait, and the page says so in its first lines.
- **It is:** `"patch": "everybody"`. Every bot has it: today's best, `D`, `C`, the one with the new gate, and `cut`. The file's whole sha256 is in the settings. A machine without that very file plays nothing and says why.

**What that means for the verdict.** The exam judges the thinking (and the new gate beside it). `D` and today's best both play without the patch, though the patch has passed its own tests and is in our best bot at the owner's table. So one thing has to be shown before `D` plays there with the patch: **that the two together do what each does alone.** `D`'s thinking begins on the flop and the patch speaks before it, so they touch in one place only: the hands that the search believes the others hold after a very big raise.

The test for that has a section of its own, "`D` with the patch".

**The manager's last word (13:39 UTC): off, for everybody.** It doesn't change after the first hand. The patch takes no more than about a tenth of the time more (0.18 against 0.16 core seconds a hand at five copies on the lab, where the same run twice differed by a quarter).

Two other pieces may be ready before `D` sits: the patch for big raises (`runs/preflop_search`, part 7) and the new gate for raises in the council (`runs/council/own_plan`, the council's word `raises=average`). Both can now be put in with one line in `kit/settings-D.json`. Every combination was played on the lab file at three tables: all run, and in none did a hand come out otherwise than its decisions say (`odd` is 0). **With both off, `C`'s page comes out the same as from its closed kit, 180 made-up pages, letter for letter.**

### The patch: clean, if `D` without its thinking sits beside it

If `D` has the patch and today's best hasn't, a win of the pair says nothing about the thinking: bad thinking could hide behind a good patch. So `"patch"` has two settings, and which one is right follows from a fact, not from a choice:

| Setting | When | What the exam then asks |
| --- | --- | --- |
| `"candidate"` | Today's best plays without the patch | `D` has it, in the council's file and in the file from which the search takes the others' hands. **One more bot sits beside it: `D` without its thinking, patch and all.** `D` has to win clearly over that one too, and every limit holds against it too |
| `"everybody"` | The owner has made the patch part of our best bot | `D`, `C`, the bot without search and `cut` all have it. The exam judges the thinking alone, and no bot more is needed. fcpa6 sits against today's best too, and his limit is counted from there: what he wins more through the patch itself is no fault of the thinking |

The plain file that all are measured with stays without the patch in both. The extra bot thinks about nothing, so it costs little. **What is known about today's best over the fixed file R+ was played without the patch,** and the page says so. It counts in one place only: the limits over R+ add `D`'s figure over today's best to it. They are far from tight (today's best is 10 to 20 ahead of R+ at the weak kinds and 1.4 among strong files), so today's best's own line is the one that binds.

### The new gate: clean, and it can sit from the first hand

The question was the order: all tables but the weak ones first, and the weak ones once the gate's own test is read? **Better: let it sit beside `D` at every table from the first hand, and look at it only if three things have happened, in this order:**

1. Its own test (read about 15:15 UTC) said yes. That answer is written into the settings when it is there (`"second's own test"`). It is the only line about it that may be written after the first hand.
2. `D` without it has passed this exam.
3. It wins clearly **over `D` itself** at the weak tables, 2.5 errors in both tests, and breaks no limit against anybody.

Then it is the better one and takes `D`'s place. Else the page names the reason, and in the first two cases it shows no figure of it at all.

- **It isn't a second chance.** `D`'s word is given first and stays as it is, whatever the gate does. A bot that is no better can't come in through the gate, because the gate is only asked about after `D` has passed.
- **Nobody waits, and nothing is switched in the middle.** Playing the weak tables last would make two halves with different bots, and ten machines would stand still until 15:15.
- **It costs little.** Both are the same thinker under the council. So what `D` has thought about is used again: the second one's thinking fell from 114 to 4 thousandths of a second a hand on the lab, and a decision that both make alike is priced once. First estimate: a fifth more at the weak tables, under a tenth of the whole exam. The clean figure comes with the size. It changes no figure: a test in the engine holds every bot's figures beside others against the same bot alone, where nothing is shared, among weak players and strong ones and in the other seating (`what_a_bot_wins_doesnt_depend_on_who_else_is_asked`), and at `amateur` and `learned` the lab's rows are those of `C`'s engine to the last digit.
- **What it can't show:** an attacker is a stranger to the council, so there the new gate never opens and the two play alike. Before the gate is adopted it needs the test against somebody who fools the notes (`runs/one_bot/safety.sh`) for itself.

## The size: the strong and the weak tables apart

The manager asked at 11:00 UTC: what does it cost if the strong tables and the weak ones get sizes of their own? **About a quarter less for the same chance to pass.** Fixed in writing here, before any hand:

- **The aim stays the one in `PLAN.md`:** a bot truly 1 better among strong players and level at the weak tables passes 90 times in 100 (95 since 11:19 UTC). New is only that the strong tables, the weak ones and the seating with one strong file among five of ours may get different sizes, never under 50,000 each. The cheapest three that reach the aim are taken (`python3 sizes.py apart`).
- **It makes nothing easier.** Every win and every limit is counted in the errors of its own table. A bot that is no better, or bad at one weak kind, gets through no more often than before. Fewer hands only make it harder for a good bot.
- **The aim isn't loosened because `D` looks better than 1.** It won 1.9 more than `C` at one table, the outside bot's. Among the other three strong files nobody knows it yet.

**The three sizes: 75,000 hands a table and test among strong players, 100,000 at the weak tables (`amateur` 200,000), 50,000 in the seating with one strong file among five of ours.** They come from the measured noise by the same two rules, before the first hand. The aim is 95 of 100 now instead of 90 (the manager, 11:19 UTC), because the faster search makes that cheap.

**The strong tables had 50,000 until 13:26 UTC.** That stood on 0.90 for our two strangers, and this page said: if the lab's own stranger comes out louder, the sizes are worked out again. He did, 1.16 over the council and 1.40 over `C`. With the larger one counted for both strangers, 50,000 would let a bot that is truly 1 better through 81 times in 100, and 75,000 is the cheapest that reaches 95. It costs 22 core hours, about 20 minutes on 16 machines.

| Sizes (strong / weak / one among five) | 1 better, level at the weak tables | 1 better, 0.5 worse | 0.5 better at both | 1.9 better, 0.5 worse | No better | 3 better, 2 worse | Core hours at the tables |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50,000 / 100,000 / 50,000, until 13:26 | 81 | 71 | 12 | 87 | 0 | 0 | 269 |
| 75,000 / 75,000 / 50,000, the cheapest for 90 | 91 | 73 | 21 | 75 | 0 | 0 | 260 |
| **75,000 / 100,000 / 50,000, the cheapest for 95** | **96** | **84** | **23** | **87** | **0** | **0** | **291** |
| 100,000 / 100,000 / 50,000 | 98 | 86 | 36 | 87 | 0 | 0 | 313 |

(How many of 100 such bots pass, in 4,000 made-up exams, the attackers not counted.) **What the small size gives up:** a bot that is only half a point better is mostly missed. That is the aim of `PLAN.md`, and `D` was measured at more than that.

### What the practice said (two machines, 12:27 to 13:05 UTC, big-tree, 12 sessions of 300 hands a part, four at once)

| Table | Core seconds a hand | Of that `D`'s thinking (`full` took) | `D`'s noise over the council / over `C`, big-tree | The same on the lab file | Counted with |
| --- | ---: | ---: | ---: | ---: | ---: |
| Five copies | 0.38 and 0.36 | 0.18 and 0.16 (0.68 and 0.53) | 0.85 / 0.72 | 0.90 / 0.76 | 0.90 |
| `formula` | 0.52 and 0.56 | 0.12 and 0.13 (0.47 and 0.32) | 0.93 / 0.85 | 1.20 / 1.24 | 1.24 |
| `amateur` | 0.49 | 0.10 | 1.77 / 1.61 | 1.86 / 1.89 | 1.89 |
| `learned` | 0.53 | 0.15 | 1.31 / 1.48 | 2.16 / 1.87 | 2.16 |
| One copy among five of the bot | 0.89 | 0.19 (0.74) | 0.56 / 0.61 | 1.04 / 0.72 (8 sessions) | 1.4 |
| fcpa6, wide-T | 0.43, 2.68 | 0.38, 2.34 (0.99, 5.93) | see below | | |
| People who bet the least | 0.49 | 0.13 (0.56) | 1.29 / 1.18 | | |

- **The two machines gave the same figures to the last digit** in all 24 sessions that both played.
- **Thinking takes a quarter to two fifths of the time it took,** not a sixth, with four sessions at once. The manager had said so.
- **The new gate costs little:** 4 parts in 100 among copies, 8 to 10 in 100 at the weak tables, about 6 in 100 of the whole exam. That is inside the manager's tenth. `C` costs about as much, `cut` a little more.
- **The strangers' tables haven't been played by `D` beside the council on the real files.** Among five of the outside bot, over the plain file, its noise was 0.74, and 0.78 over `C` (40,000 hands, `runs/anchored/full`), so 0.90 is counted there. The lab's own stranger gave 1.16 over the council and 1.40 over `C` (3,600 hands), so 1.40 is counted for both of ours. In the other seating 1.4 is counted for all four, which was `full`'s; the lab's stranger gave 0.87 and 0.92 there (4,800 hands).
- **The gate over `D`:** noise 2.3 at `formula`, 1.4 at `amateur`, 2.1 at `learned`. At these sizes the mean of the three has an error of 0.35 in one test. So the gate can only take `D`'s place if it is worth about 1 bb/100 or more at the weak tables. If it is worth less, `D` stays as it is.

### The attackers

fcpa6 keeps his 100,000 hands: his noise was 3.6, so a bot from which he wins no more than from today's best passes him 99 times in 100.

**wide-T gets 80,000 hands instead of 40,000.** The rule was written at 13:10 UTC, before the longer look: he gets the first of 40,000, 80,000 and 120,000 hands with which 90 of 100 harmless bots pass him. Two machines then played 200 sessions of him (4,000 hands, practice seeds). Only the noise was taken: **9.9** (the first twelve sessions alone had said 23, because one of them was very large; the plan had counted 10.6). With that, 86 of 100 harmless bots would pass with 40,000 hands and 98 with 80,000. The rows are on `claude/one-bot-lines-amateur` (edb7a3a32) and `claude/search-road-lines-2` (81ffc09e7), in `rows-practice-D/`.

### The hours

378 core hours in all. **With the sixteen machines the manager named, and the five that come later: 5.1 h until all is there but our own two strangers' parts, 6.4 h for everything,** counted from 13:48 UTC.

| Machines, none late | Until all is there but our own two strangers' parts | Everything |
| --- | ---: | ---: |
| 14 | 5.6 h | 7.1 h |
| 15 | 5.2 h | 6.6 h |
| 16 | 4.9 h | 6.2 h |
| 17 | 4.6 h | 5.9 h |

- **Any number of machines will do,** as long as every machine is told the same one. The manager names it at the start.
- **A machine may begin the moment it is free:** which sessions it plays hangs on its number alone.
- **A machine that comes half an hour late** gives the same command with its own number when it comes. Nobody waits for it. If the manager knows it before the first hand, he writes `LATE="16=0.5"` into the block, the same on every machine. Then number 16 is dealt that much less and all end together. If nobody knew it, it ends half an hour after the others, and a machine that is done can take over the end of its last part (`PART=... SHARE=...`); a session that two machines played counts once and has to come out the same.
- **Machine 7 is the last one (its own word, 17:44 UTC): it ends about 22:00 instead of 19:00.** `alone-copies-1` takes twice the time there that was counted, and the first page waits for its rows. **So three free machines take over four pieces (the manager's yes, 17:53 UTC),** from b0fd914f9. Expected between 19:10 and 19:40. Machine 7 goes on as it is.

  | Machine | In front of `bash docs/research/runs/exam/thinker/kit/kit.sh` | Its rows |
  | --- | --- | --- |
  | claude/shared-tree-1 | `EXAM=D SHARE=120-143 PART=alone-copies-1` | `kit/rows-D-piece-1/` |
  | claude/next-tree-lines-4 | `EXAM=D SHARE=144-166 PART=alone-copies-1` | `kit/rows-D-piece-2/` |
  | claude/next-tree-lines-2 | `EXAM=D SHARE=0-47 PART=copies-2`, then `SHARE=48-95` | `kit/rows-D-piece-3/` |

  The start line is right for a machine that had no number: with `PART=` the kit asks for none, and `LATE` and `FETCH` only matter for the dealing out. Its rows lie in `~/thinker-exam/rows-D` there if `W` isn't set. What is played twice does no harm: the reader holds both against each other, and stops if they differ.
- **Machine 9 is later still (my own count at 17:50 UTC, from the clocks and times of the pieces, no result looked at): about 22:10.** Its line "3.4 of about 5 hours" was time on the clock; of `amateur-2` it had 96 of 364 sessions. Machines 3, 5, 10 and 15 end between 19:25 and 19:45. Eight others have all that the first page needs between 17:30 and 18:20, and would then play what it doesn't need (`tiny`, our own two strangers). **They play these pieces first (the manager's yes to all eight, sent to the machines at 17:56 UTC). Then everything for the first page is there at about 19:20 (estimated).** Each pushes at once when its piece is done. The manager gathers the rows with `gather.py` and reads the first page, once.

  | Machine | Free at about | In front of `bash docs/research/runs/exam/thinker/kit/kit.sh` | Minutes | Instead of |
  | --- | --- | --- | --- | --- |
  | 16 exam-thinker-lines-6 | 17:30 | `SHARE=308-363 PART=amateur-2` | 45 | 9 |
  | 4 anchored-1 | 18:00 | `SHARE=252-307 PART=amateur-2` | 45 | 9 |
  | 1 search-road-1 | 18:10 | `SHARE=192-251 PART=amateur-2` | 50 | 9 |
  | 6 search-road-lines-2 | 18:10 | `SHARE=60-119 PART=learned-2` | 45 | 10 |
  | 8 shared-tree-lines-4 | 18:15 | `SHARE=0-59 PART=learned-2` | 45 | 10 |
  | 12 big-pots-1 | 18:20 | `SHARE=2960-3171 PART=wide-t` | 55 | 15 |
  | 11 shared-tree-lines-2 | 18:15 | `SHARE=168-249 PART=copies-1`, then `SHARE=0-47 PART=formula-1` | 70 | 3 |
  | 2 exam-four-1 | 18:20 | `SHARE=480-539 PART=amateur-1` | 50 | 5 |

  **19:46 UTC: every row for the first page is there.** Gathered with `gather.py` and counted with `kit.py times`, no result looked at: every part it needs is whole, one commit (b0fd914f9), one settings mark (c9565daea), one engine (34dac8ac7), and the 32 sessions that two machines played came out the same. The last three machines pushed within two minutes of being asked.

  **How:** once a machine's own parts for the first page are whole (its log then says `tiny` or a stranger's name), it stops its program, gives the piece in the same folder and with the same words as at its start (`cd ~/thinker-judge-D`, `EXAM=D W=~/thinker-judge-D-rows`), and afterwards its own start line again. A stop costs one piece of ten minutes. Then `kit.py pack` as always, into its usual `rows-D/`. Machines 3, 5, 9, 10 and 15 change nothing and go on.
- **`FETCH=0`** says that the first machines have the outside bot's file already, from `C`'s exam. Without it they are dealt 50 minutes less.

**What `D-open` beside it would have cost** (asked at 11:19 UTC, no longer needed, since `D` alone sits): probably about as much time as the gate, because both think with the same searcher. That wasn't measured. The dearer price is the rule's: two equal candidates are two chances, so the chance that a bot which is no better slips in would double.

## Start: one block for each machine

**Sent by the manager and begun at 13:48 UTC, from commit b0fd914f9.** `LATE` got one word more than the closed page had (`14=0.7`), the same on every machine.

**As it was:** the first eight blocks (machines 5 to 12) left the manager's hands at 13:48 UTC. The reviewer's word "nothing stops the playing" was pushed at 13:52:19 UTC (f84b592e3). It is the same commit, the reviewer's tests on it had all ended at 13:44, and the word changed nothing in the kit. If a piece was finished before 13:52:19 it counts all the same and is named on the page of the results. The archives keep each piece's clock, and `kit.py times` names the first one.

 **Every machine stays on that commit to the end:** each row carries it, and rows of two commits aren't read together.

```text
C=b0fd914f9; export M=3/16 LATE="2=0.4 13=0.5 14=0.7 15=0.6 16=0.6" FETCH=0     # the commit, this machine's number, who comes later by how many hours: the same C, LATE and FETCH on all
export EXAM=D W=~/thinker-judge-D-rows
git fetch origin claude/exam-thinker-1 && git worktree add --detach ~/thinker-judge-D $C && cd ~/thinker-judge-D
mkdir -p ~/thinker-exam/cards $W && ln -sfn ~/thinker-exam/cards $W/cards; [ -d ~/thinker-exam/B ] && ln -sfn ~/thinker-exam/B $W/B
MACHINE=$M setsid nohup bash docs/research/runs/exam/thinker/kit/kit.sh > ~/thinker-judge-D.txt 2>&1 < /dev/null &
sleep 60; tail -3 ~/thinker-judge-D.txt
```

- **Who is which number** (the manager, 13:39 UTC): 1 search-road-1, 2 exam-four-1, 3 better-reading-1, 4 anchored-1 (these four have the outside bot's file from `C`'s exam), 5 one-bot-lines-amateur, 6 search-road-lines-2, 7 search-road-lines-1, 8 shared-tree-lines-4, 9 cheaper-safety-1, 10 quick-bot-1, 11 shared-tree-lines-2, 12 big-pots-1, 13 week-bot-1, 14 pluribus-yardstick-1, 15 people-kind-1, 16 exam-thinker-lines-6.
- **It needs** what `C`'s exam needed: `big-tree`'s locked copy at `~/bots/big-tree/strategy.bps`, 4 cores, 15 GB of memory, 15 GB of disk. Nothing else runs beside it, `C`'s own last parts neither.
- **After a stop:** the first two lines, `cd ~/thinker-judge-D`, and the last two lines again, all with the same words. It costs one piece, about ten minutes.
- **The rows** are packed at the end, unread, in `docs/research/runs/exam/thinker/kit/rows-D/` there. `python3 docs/research/runs/exam/thinker/kit/kit.py pack` packs what is there at any time (after the second line). Copy that folder into the machine's own checkout, commit it on the machine's own branch, push. **Nobody opens a row.**
- **A word left over from the dry run** (`PRACTICE`, `SMALL` and so on) would play something else. The reviewer asked for an `unset` line. The blocks were sent without it, but each machine starts them in a fresh shell. A row doesn't carry these words, so here is what each would leave behind:

| Word | What it would do | How the reading sees it |
| --- | --- | --- |
| `PRACTICE` | Other seeds, few sessions | The kit writes and packs such rows into folders of their own (`practice-D`, `rows-practice-D`), never into `rows-D`. The machine's share would be missing, and then there is no verdict |
| `SMALL` | Nothing without `PRACTICE` | |
| `LEFT_OUT` | Another dealing out of the parts | Sessions are missing, and then there is no verdict. One that is there twice has to be the same to the last digit |
| `SHARE`, `PART` | Nothing: `MACHINE` sets the one and doesn't look at the other | |
| `BIN` | Other programs | The kit refuses to play |
| `SETTINGS` | Other settings | Every archive carries the settings' mark. Another mark than c9565dae... is named, and there is no verdict |
| `T` | Another number of threads | Nothing changes but the time |

- **Our own two strangers' parts** come last on every machine, as in `C`'s exam. Without a file the machine says "WAITS" and goes on.

## The engine

`engine/` on this branch is now main's of 12:11 UTC (`claude/gifted-hypatia-gvgjrh`: the patch, the new gate, the faster search) and one thing more, the shared spots and prices of "Two switches" above: four files, 82 lines. **`C`'s machines don't see it:** they play from their own checkout of 0a654b59c, and `C`'s page is read from there too.

## The practice on `big-tree`: two machines, about half an hour

It gives what the size and the hours hang on: `D`'s seconds with the faster search **with four sessions at once on four cores, as the exam plays**, its noise on the real file against each bot beside it, and whether two machines give the same figures. The manager measured about 2.5 times less thinking that way, the author 5 to 6 times alone on one core: the large tables wait for memory. So no hour below is planned with "a sixth" before this is back. The new gate sits there too, so its price is measured with the same hands. The seeds are the practice's and are never counted; nothing is taken from it but times and noise (`kit.py` prints no figure).

```text
C=a19d22b92; git fetch origin claude/exam-thinker-1 && git worktree add --detach ~/thinker-practice-D $C && cd ~/thinker-practice-D
sed -i 's/"second": null/"second": "raises=average"/' docs/research/runs/exam/thinker/kit/settings-D.json
mkdir -p ~/thinker-exam/cards ~/thinker-practice-rows-D && ln -sfn ~/thinker-exam/cards ~/thinker-practice-rows-D/cards
export EXAM=D PRACTICE=1 SMALL=12 W=~/thinker-practice-rows-D
PART="copies-1 formula-1 amateur-1 alone-copies-1" bash docs/research/runs/exam/thinker/kit/kit.sh                       # machine 1
PART="again-copies-1 again-formula-1 learned-1 fcpa6 wide-t tiny" bash docs/research/runs/exam/thinker/kit/kit.sh        # machine 2
python3 docs/research/runs/exam/thinker/kit/kit.py times                                                                 # both: seconds and noise
```

The rows lie in `docs/research/runs/exam/thinker/kit/rows-practice-D/` there. Each machine commits that folder on its own branch. Nothing else may run on it meanwhile, or the clock is worth nothing.

## The whole dry run

Two machines, each one half, on the practice's seeds, two sessions a part: that every command goes through as it will on the day, on the real files. It gets a checkout and rows of its own, so `~/thinker-exam-code` and `~/thinker-exam` of `C` stay as they are for the strangers' parts. The outside bot's and our two strangers' parts are left out: their files, words and card tables are those of `C`'s kit, unchanged, and that bot's file would take an hour to fetch.

```text
C=4d2150f96; git fetch origin claude/exam-thinker-1 && git worktree add --detach ~/thinker-exam-D $C && cd ~/thinker-exam-D
mkdir -p ~/thinker-exam/cards ~/thinker-dry-D && ln -sfn ~/thinker-exam/cards ~/thinker-dry-D/cards
export EXAM=D PRACTICE=1 SMALL=2 W=~/thinker-dry-D LEFT_OUT="small second bot"
MACHINE=1/2 bash docs/research/runs/exam/thinker/kit/kit.sh        # the other half: MACHINE=2/2
python3 docs/research/runs/exam/thinker/kit/kit.py times
```

The fourth command ends with "machine 1/2: ALL DONE". Commit the folder `docs/research/runs/exam/thinker/kit/rows-practice-D/` on the machine's own branch, unread. The page itself was made on the lab's files on this session's machine, where every part is there but the outside bot's and `second`'s (12:41 UTC, two sessions of ten hands a part): both halves went through, what was played twice came out the same, without `"against"` the program refuses to read, and with either answer the page comes out.

## What is still open

| What | How it is settled |
| --- | --- |
| Whether `D` sits at all | **Settled, 12:51 UTC: `D` itself sits, not `D-open`.** The manager read its test under the council once, every session there (95, 82 and 100): `D` less the council alone is +0.54 ± 0.49 at `formula`, +1.14 ± 0.96 at `amateur` and +3.34 ± 0.60 at `learned`. No kind is near the limit of -2, the error counted 2.5 times |
| **The size** | Settled above |
| The faster search | **In the kit's engine** (`claude/weak-seats-1`, steps 1 to 3, e607d24be). Its answers are the same to the last digit: here at `formula` (11 sessions of 300 hands), `amateur` (4) and `learned` (4), at the manager's at `learned` under the council (4), and at the author's over 1,161 decisions. All 581 tests of the exam, the search and the council pass with it |
| Seeds | **Settled, 11:00 UTC.** Deals: 1,319,791 to 1,319,820. Weak players: 1,316,727 and 1,316,728, kept for this exam alone. The people of the row `tiny`: 1,317,857 again, the folk's open ones. They stand under `"judging"` in `settings-D.json` |
| `"against"` | See the next section |

## How it is read

**As `C`'s exam, in two steps** (`kit/README.md`, "How it is read at the end"): a first page when all but our own two strangers' parts are there, which can refuse and can't let through, and the whole page once with every row, which alone is the verdict. New are four things, written here at 13:57 UTC, when the first machines had been playing for ten minutes and nobody had opened a row:

1. **`"against"` and `"second's own test"` go in as a commit of their own each,** one line, before anybody reads a row, and the page names the commit and its time (the reviewer's wish). The program refuses a line that isn't committed or came together with another one. They go into the copy that reads; the machines stay where they are.
2. **The new gate's bot gets a word of caution on the page:** nobody has tried to fool its notes. It needs that test for itself before it can become our best bot (the reviewer's wish).
3. **Whom `D` has to beat is settled by `C`'s last page alone** (the manager, 14:00 UTC): `C` if it passes there, the bot without search if it doesn't. It isn't a new rule, only one open place less. The owner gave the word in advance, at 12:53 UTC, before any row of `D` existed: the thinking bot becomes the best bot if it passes its exam. So nobody's yes is left that could be given with an eye on `D`'s figures.
4. **The first page is read against the bot without search** if `C`'s last page isn't there yet (the manager, 14:49 UTC, as the reviewer asks; before that I had planned to print it for both cases). What `D` wins more than `C` stands on it as a table beside the exam and decides nothing. The last page is never read before `"against"` has been written anew, after `C`'s last page.

**The review of the reading is done** (`REVIEW.md`, 14:10 UTC): nothing lets a bad bot through, and the rows may be opened once three lines are written and pushed. They are, before anybody has opened a row:

| The reviewer asks for | Where it stands |
| --- | --- |
| Whom `D` has to beat when its page is read in two steps: the bot without search on the first page, because `C` hasn't passed; `C`'s last page is read before `D`'s last one and decides, whatever `D`'s first page looked like | Here, in the settings since commit 2f9601660, and on the page that the program prints |
| `"against"` and the gate's own test as commits of their own, named on the page | The program refuses anything else |
| `C`'s sitting in `"tries before"` | A commit of its own, right before this one |

The five wrong sentences that the review found are put right, in this exam only. `C`'s page comes out as before, letter for letter.

**What the review's check didn't find, and mine did.** Among its 600 made-up exams no bot that had "failed for good" on the first page passed the last one. Among 400 of mine, where the tables differ more from each other, 15 of 257 did: far behind against the outside bot, and good enough against our own two strangers to make up for it. The rule of 10:46 UTC (`kit/README.md`, "How it is read at the end") is clear about that: "A bot that failed for good in step 1 stays refused." But the program didn't remember it, and its last page would have said "passes". Now it looks back at the first page's rows and says no. That can only turn a yes into a no, and for `C`, whose first page refused nothing, it makes no difference.

**How the rows come together.** `kit.py` reads one folder only, `kit/rows-D/` beside itself, and two machines may have packed different sessions under one name (`copies-2.from-0`). So don't copy the folders over each other. This gathers all of them from every branch, unread, keeps both archives where the names clash, and says what is still missing for the first page:

```text
git fetch origin && git worktree add --detach ~/read-D 7e641e3fc                  # the commit that reads
git checkout claude/exam-thinker-1                                                # or any checkout that has gather.py
K=docs/research/runs/exam/thinker; python3 $K/gather.py ~/read-D/$K/kit/rows-D    # "Everything is there for the first page."
cd ~/read-D && EXAM=D python3 $K/kit/kit.py times                                 # whole, and what was played twice came out the same
EXAM=D python3 $K/kit/kit.py read --strangers-missing                             # once
```

**Which commit reads: 7e641e3fc,** settings and `kit.py`, both of `D`'s pages. If one of them has to change again before a page is read (the hole finder's line may come in), the new commit is named here first. The program is the one that brought the answer to the review (162599221), with these changes since: four lines that Python 3.11 can read too (f1c0cded5), parts that only the exam of `five` has (818e6029a and 21acfb0e3, `FIVE.md`), and the mend below (7e641e3fc). After the first two 144 made-up pages of `C` and `D` came out the same byte for byte, and all 120 commands. `C`'s last page stays with 0a654b59c. The rule for the verdict is that of b0fd914f9, with the look back at the first page as the one thing more, and the engine and the settings are held against every row. The settings' mark is still c9565dae..., because the lines that may come in later aren't in it. `C`'s page comes out as before, letter for letter.

**Which commit reads `D`'s last page: 2adbfcd76** (named at 21:32 UTC, 26 December, while 385 sessions of it were still missing). `C` passed on its last page at 21:30 UTC, so `D` is held against `C`: `"against"` since 6b97bf8cf, `"tries before"` since 2adbfcd76, one line each, both before `D`'s last rows are gathered. The settings have two more lines than 7e641e3fc, which read the first page: what the hole finder said (345e8527e) and the small form of `second` (0060fb32d). `kit.py` was put in order for the exam of `five` in between (26b9ea666): 60 made-up last pages of `D` against `C` came out the same from both, letter for letter, and so did 144 pages before that. The program refuses to read while a session is missing (tried at 21:32 UTC).

```text
git fetch origin && git worktree add --detach ~/read-D-last 2adbfcd76
K=docs/research/runs/exam/thinker; python3 $K/gather.py ~/read-D-last/$K/kit/rows-D    # from a checkout of claude/exam-thinker-1: "Everything is there for the last page."
cd ~/read-D-last && EXAM=D python3 $K/kit/kit.py times                                  # every part whole, and what was played twice came out the same
EXAM=D python3 $K/kit/kit.py read                                                       # once: the verdict
```

**One line mended at 16:30 UTC, before anybody has opened a row** (`REVIEW.md` on claude/exam-thinker-review-1, c1f4dd96c). The last page looks back at the first one. If `C` had passed in between, it held the first page's rows against `C`, though that page was read against the bot without search. So it could say "the first page refused it for good" about a page that had said "ready". No bad bot got through by it, but a good one could have been refused for something that no page had said (23 of the reviewer's 800 made-up exams). Now it looks back at that page as it was read, and names whom it was read against. On the 144 made-up pages only last pages against `C` change, 6 of them. `D`'s first page is the same with 03d5eeadb.

**Fooling the council's notes: passed** (claude/one-bot-1, commit ebeaf5cf4, 15:45 UTC; `runs/one_bot/FOOLED.md`). A cheat who fools the notes wins -0.10 ± 0.08 big blinds a hand more from `D` than from today's best with one strike and +0.01 ± 0.06 with the other. It went into the settings as commit 03d5eeadb, one line, before anybody has opened a row.

**The gate's own test says no** (14:01 UTC, `runs/council/own_plan`): +0.35 ± 0.37 at the weak tables where 2.5 errors are asked, and `amateur` clearly behind, by 2.70 ± 0.93. It went into the settings as commit ccf03bfa8. So the bot with the gate isn't judged here. The machines play it on, because they stay on their commit.

## `D` with the patch

**Why:** the exam plays without the patch for very big raises, and our best bot at the owner's table has it. Before `D` plays there with the patch, one thing has to be shown: the two together do what each does alone. **$0, one free machine, about half an hour, before `D`'s last page.** It adopts nothing.

**The two lines, 6,000 hands on fresh cards** (3,000 at `amateur`, 3,000 among five of the outside bot, sessions of 300; a hand counts as one with a very big raise if the file with the patch alone does something else in it than the file):

1. **The thinking alone, without the council.** With and without the patch, every hand without a very big raise comes out the same to the last digit. If 5,000 are the same, fewer than 1 in 1,600 can differ (95 in 100).
2. **The whole bot, council and all.** In every session the first hand in which the two differ is one with a very big raise, or one in which the council alone differs too.

**Read once on 26 December, 18:48 UTC: both lines hold, so it is shown** (played by claude/trainer-average-1's machine; `results/D/with-patch.txt`, its rows beside it; the page comes out the same here). Alone, none of 5,692 hands without a very big raise differs, and in 299 of them `D` thinks its way to another move. Under the council all 20 sessions differ somewhere, the first time in a hand with a very big raise in 15, in one where the council alone differs too in 5, in any other never. In the hands with such a raise the thinking wins -8.9 ± 10.4 big blinds per 100 of them more with the patch at `amateur`, and +41.3 ± 17.2 among five of the outside bot, where there were 21 of them. That decides nothing.

The rule was: both hold, shown. A single hand against either line: not shown, and that hand is looked at. What thinking wins more or less in the hands with a very big raise stands beside it and decides nothing.

**Changed at 14:15 UTC, before any hand of the test.** At 13:57 I had written one line for the whole bot: every hand without such a raise the same. The manager agreed to it at 14:00. A look on the lab's files showed that it asks for something the council can't do, for two reasons that are no fault. The council looks ahead, and in some of the futures that it tries out somebody raises very big, so there it may choose otherwise without such a raise on the table. And it remembers: once a hand has gone another way, its notes are other notes for the rest of the session. The thinking has neither, so there the old line stands as it was. On the lab, 2,107 such hands at `amateur` came out the same, 92 of them hands in which `D` thinks its way to another move.

**The whole test was tried on the lab's files first** (practice cards, 14:46 UTC, 31 minutes on four busy cores): both lines hold. None of 5,714 hands without a very big raise differs, 264 of them hands in which `D` thinks its way to another move. Under the council 10 of 10 sessions at `amateur` differ somewhere, for the first time in a hand with such a raise in 9 and where the council alone differs too in 1. The lab's strong file never raises like that, so its table says nothing about the raises; the outside bot is there for that.

```text
git fetch origin claude/exam-thinker-1 && git worktree add --detach ~/with-patch b0fd914f9 && cd ~/with-patch
git checkout origin/claude/exam-thinker-1 -- docs/research/runs/exam/thinker/with_patch.sh docs/research/runs/exam/thinker/with_patch.py
(cd engine && cargo build --release -p exam --example forks)
export OURS=~/bots/big-tree/strategy.bps TABLES=~/thinker-exam/cards/k200 PATCH=WHERE/big-1319016.patch B="WHERE/B-small.plcp?tables=WHERE/buckets-200"
X=engine/target/release/examples OUT=~/with-patch-rows bash docs/research/runs/exam/thinker/with_patch.sh
python3 docs/research/runs/exam/thinker/with_patch.py ~/with-patch-rows          # once, when it says "finished"
```

- **WHERE** is that machine's own folder of the patch and of the outside bot (`runs/preflop_search/judge.sh` took both under the same names). sha256: the patch 22933d05c84d43b05dc46999e1b02b3f5c3b882da717163e674111d3388295ed, the outside bot 5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03, our file 05a2ae6814f43a49e8a1cc17c04909ca39b1ba1e10170a34ea6a7f74404d154c.
- **The bots:** `D` is `both:council:...|over:...@blueprint:...`; with the patch the council has `patch=...?from=1.6` and the searcher stands on `patched:blueprint:...|...`. The script writes the names.
- **Seeds:** deals 1,319,819 (`amateur`) and 1,319,820 (the outside bot), the two of this exam's block that no part uses. Weak players 1,316,601, from the tuning range.
- Without the outside bot's file, `PARTS=amateur` plays the first table, and another machine that has the file and may have the patch plays `PARTS=bot`.
