# The next exam: `D`, the bot that thinks on every street but stays near its book

**Status, 26 December 2026, 12:40 UTC: being prepared, no counted hand is played.** The practice runs on two machines. `C`'s exam (the river alone) plays now. $0.

In plain words: `D` thinks on the flop, the turn and the river. But if its book almost never makes a move with a hand, `D` doesn't make it either. Among five of the outside bot it won 3.50 ± 0.37 more than the plain file, about twice what `C` wins there (`runs/anchored/full/README.md`). If it also holds at the weak tables with the council on top, it sits this exam.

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

## Two switches: the new gate sits from the first hand, the patch stays off

**The manager's word, 12:16 UTC:** the gate is on, if the clean clock says that it costs the whole exam at most about a tenth more and the reviewer finds nothing against it. The patch is off: its last question is read about 13:50 UTC, and the start doesn't wait. If its answer and the owner's word for the file are there before the first hand, the manager says which setting is right. After the first hand it stays off for this exam.

Two other pieces may be ready before `D` sits: the patch for big raises (`runs/preflop_search`, part 7) and the new gate for raises in the council (`runs/council/own_plan`, the council's word `raises=average`). Both can now be put in with one line in `kit/settings-D.json`. Every combination was played on the lab file at three tables: all run, and in none did a hand come out otherwise than its decisions say (`odd` is 0). **With both off, `C`'s page comes out the same as from its closed kit, 180 made-up pages, letter for letter.**

### The patch: clean, if `D` without its thinking sits beside it

If `D` has the patch and today's best hasn't, a win of the pair says nothing about the thinking: bad thinking could hide behind a good patch. So `"patch"` has two settings, and which one is right follows from a fact, not from a choice:

| Setting | When | What the exam then asks |
| --- | --- | --- |
| `"candidate"` | Today's best plays without the patch | `D` has it, in the council's file and in the file from which the search takes the others' hands. **One more bot sits beside it: `D` without its thinking, patch and all.** `D` has to win clearly over that one too, and every limit holds against it too |
| `"everybody"` | The owner has made the patch part of our best bot | `D`, `C` and the bot without search all have it. The exam judges the thinking alone, and no bot more is needed |

The plain file that all are measured with stays without the patch in both. The extra bot thinks about nothing, so it costs little.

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

- **The aim stays the one in `PLAN.md`:** a bot truly 1 better among strong players and level at the weak tables passes 90 times in 100. New is only that the strong tables, the weak ones and the seating with one strong file among five of ours may get different sizes, never under 50,000 each. The cheapest three that reach the aim are taken (`python3 sizes.py apart`).
- **It makes nothing easier.** Every win and every limit is counted in the errors of its own table. A bot that is no better, or bad at one weak kind, gets through no more often than before. Fewer hands only make it harder for a good bot.
- **The aim isn't loosened because `D` looks better than 1.** It won 1.9 more than `C` at one table, the outside bot's. Among the other three strong files nobody knows it yet.

With the noise of full search on the practice file, and today's speed (`D`'s own noise is being measured):

| Sizes (strong / weak / one among five) | Passes if 1 better, level at the weak tables | If 2 better, level | If 1.9 better, 0.5 worse | If 0.5 better at both | Core hours with the attackers and checks | 10 machines | 15 machines |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| One size for all, as for `C`: 125,000 | 93 of 100 | 94 | 63 | 26 | 934 | 24.0 h | 16.1 h |
| **Apart: 100,000 / 150,000 / 50,000** | **93** | **97** | **76** | **18** | **724** | **18.6 h** | **12.6 h** |
| 50,000 / 125,000 / 50,000, only if we trusted that `D` is 2 better | 53 | 94 | 63 | 4 | 584 | 15.1 h | 10.3 h |

A bot that is no better, or 3 better among strong players and 2 worse at every weak kind, passed 0 times in 20,000 made-up exams with each of the three.

**So yes: the strong tables need fewer hands than the weak ones, and they are three quarters of the cost.** At a weak table a level bot has to show that it isn't 2 worse, and that takes the hands. `amateur` gets twice the weak tables' number, as always.

The last line isn't proposed. The final three sizes come from `D`'s own noise against both bots beside it, the larger one, by the same two rules, before the first hand.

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
| Whether `D` sits at all | The manager: `formula` and `learned` under the council, about 12:30 UTC. Its best figure at each weak kind has to be above -1, and the table of chances has to give it one half or more |
| **The size** | By the rule above from `D`'s own noise. It is measured on the lab file now (spread and time alone, practice seeds), against the bot without search and against `C`. The larger of the two decides, because both may be asked |
| The hours | At today's speed as in the table above. **The faster search of `claude/weak-seats-1` (steps 1 to 3, e607d24be) is in the kit's engine now.** Its answers are the same to the last digit: here at `formula` (11 sessions of 300 hands), `amateur` (4) and `learned` (4), at the manager's at `learned` under the council (4), and over the author's own hands. What it saves with four sessions at once, the practice says |
| Seeds | **Settled, 11:00 UTC.** Deals: 1,319,791 to 1,319,820. Weak players: 1,316,727 and 1,316,728, kept for this exam alone. The people of the row `tiny`: 1,317,857 again, the folk's open ones. They stand under `"lent"` in `settings-D.json` and move into `"judging"` when the kit is closed |
| `"against"` | After `C`'s page and the owner's word, before any row of `D` is opened |
