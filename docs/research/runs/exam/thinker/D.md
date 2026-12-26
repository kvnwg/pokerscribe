# The next exam: `D`, the bot that thinks on every street but stays near its book

**Status, 26 December 2026, 13:25 UTC: being prepared, no counted hand is played.** The practice is done; the review, one more look at an attacker's noise and the lab stranger's are open. The kit can start with the big-raise patch in every bot or in none. `C`'s exam (the river alone) plays now. $0.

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

**The patch passed its last check at 13:10 UTC** (-0.51 ± 0.56, down to -1.64, where -2 was allowed), and the manager passed on the owner's yes, so today's best bot gets it. For this exam (the manager, 13:14 UTC) that means:

- **Its file is on the machines when everything else is ready:** `"patch": "everybody"`, and the file's whole sha256 under `"files"`. Every bot has it: today's best, `D`, `C`, the one with the new gate, and `cut`. Without the sha256 the kit refuses to begin and says so. Without the file on a machine, that machine plays nothing.
- **It isn't:** `"patch": null`. Nobody has it, and the exam doesn't wait.

The manager writes the last word before the first hand. After that it doesn't change.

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

**The three sizes: 50,000 hands a table and test among strong players, 100,000 at the weak tables (`amateur` 200,000), 50,000 in the seating with one strong file among five of ours.** They come from the measured noise by the same two rules, before the first hand. The aim is 95 of 100 now instead of 90 (the manager, 11:19 UTC), because the faster search makes that cheap.

| Sizes (strong / weak / one among five) | 1 better, level at the weak tables | 1 better, 0.5 worse | 0.5 better at both | 1.9 better, 0.5 worse | No better | 3 better, 2 worse | Core hours at the tables |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50,000 / 75,000 / 50,000, the cheapest for 90 | 93 | 74 | 27 | 75 | 0 | 0 | 238 |
| **50,000 / 100,000 / 50,000, the cheapest for 95** | **97** | **86** | **28** | **87** | **0** | **0** | **269** |
| 100,000 / 100,000 / 50,000 | 99 | 87 | 73 | 87 | 0 | 0 | 313 |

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
- **The strangers' tables haven't been played by `D` beside the council.** Among five of the outside bot, over the plain file, its noise was 0.74, and 0.78 over `C` (40,000 hands, `runs/anchored/full`). So 0.90 is counted there. In the other seating 1.4 is counted for all four, which was `full`'s. The lab's own stranger is being measured at both tables now. If it comes out louder than that, the sizes are worked out again before the first hand.
- **The gate over `D`:** noise 2.3 at `formula`, 1.4 at `amateur`, 2.1 at `learned`. At these sizes the mean of the three has an error of 0.35 in one test. So the gate can only take `D`'s place if it is worth about 1 bb/100 or more at the weak tables. If it is worth less, `D` stays as it is.

### The attackers

fcpa6 keeps his 100,000 hands: his noise was 3.6, so a bot from which he wins no more than from today's best passes him 99 times in 100.

**wide-T's 40,000 hands may be too few.** The plan counted with a noise of 10.6 (82 of 100 harmless bots pass him then). Twelve sessions of 20 hands with `D` say 23, but one session alone makes most of it. At 23, luck would refuse seven of ten harmless bots. More hands make him kinder to a harmless bot and harder on a bad one. **The rule, written at 13:10 UTC before the longer look:** the two practice machines play 200 sessions of him (4,000 hands, practice seeds, only the noise is taken). He gets the first of 40,000, 80,000 and 120,000 hands with which 90 of 100 harmless bots pass him, and 120,000 if none does. Each 40,000 cost 31 core hours, about 35 minutes on 14 machines.

```text
cd ~/thinker-practice-D && export EXAM=D PRACTICE=1 SMALL=200 W=~/thinker-practice-rows-D-wide && mkdir -p $W && ln -sfn ~/thinker-exam/cards $W/cards
SHARE=1/2 PART=wide-t bash docs/research/runs/exam/thinker/kit/kit.sh         # the other machine: SHARE=2/2
```

### The hours

| Machines | Until all is there but our own two strangers' parts | Everything |
| --- | ---: | ---: |
| 13 | 5.4 h | 6.8 h |
| 14 | 5.0 h | 6.3 h |
| 15 | 4.7 h | 5.9 h |

325 core hours in all, 40,000 hands of wide-T in them. A machine may begin the moment it is free: which sessions it plays hangs on its number alone.

**What `D-open` beside it would have cost** (asked at 11:19 UTC, no longer needed, since `D` alone sits): probably about as much time as the gate, because both think with the same searcher. That wasn't measured. The dearer price is the rule's: two equal candidates are two chances, so the chance that a bot which is no better slips in would double.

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
| **The size** | Settled above, but for wide-T's hands and the lab stranger's noise |
| The faster search | **In the kit's engine** (`claude/weak-seats-1`, steps 1 to 3, e607d24be). Its answers are the same to the last digit: here at `formula` (11 sessions of 300 hands), `amateur` (4) and `learned` (4), at the manager's at `learned` under the council (4), and at the author's over 1,161 decisions. All 581 tests of the exam, the search and the council pass with it |
| Seeds | **Settled, 11:00 UTC.** Deals: 1,319,791 to 1,319,820. Weak players: 1,316,727 and 1,316,728, kept for this exam alone. The people of the row `tiny`: 1,317,857 again, the folk's open ones. They stand under `"lent"` in `settings-D.json` and move into `"judging"` when the kit is closed |
| `"against"` | After `C`'s page and the owner's word, before any row of `D` is opened |
