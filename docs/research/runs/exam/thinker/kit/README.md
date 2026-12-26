# The kit: the exam of a bot that thinks, on free machines

**Status, 26 December 2026, 06:00 UTC: ready to play but for the seeds, which wait for the owner's yes.** The rule is tested on made-up rows, whole dry runs on lab files went through to the page, and the practice on `big-tree` itself went through without an error (04:20 to 04:45 UTC, `claude/exam-four-1`, at commit adea43cc1). **No judging seed is registered or played.** What changed since that practice: 125,000 hands a table, `cut` at every table, two short parts played twice, fcpa6 against today's best at 5 with 100,000 hands, wide-T with 40,000, and at 06:00 UTC the row of people who bet the least and a candidate that may differ from today's best in more than search.

In plain words: this folder lets ten small free computers sit one exam together. Each takes a few parts, plays them, and sends back its rows without looking at them. When every part is there, one program reads them all and writes the page: passed or not, and why.

| File | What |
| --- | --- |
| `settings.json` | The bot, the tables, the sizes, the limits, every file's sha256. The seeds are empty until the owner's yes |
| `kit.sh` | One machine's work: `MACHINE=3/10 bash docs/research/runs/exam/thinker/kit/kit.sh` |
| `kit.py` | Plays, packs, tells the times, and reads. `python3 kit.py plan` names the parts |
| `attackers.py` | Once, beside the exam: whether the two attackers find the holes of `cut` (`../README.md`, rule 15) |
| `../../../../../../tools/exam/tests/test_thinker_kit.py` | The rule on made-up rows |

- **The bot:** `big-tree` with today's council and search under it, `"candidate"` in `settings.json`. **Against:** today's best, the same bot without search, on the same cards.
- **The parts:** each table twice (`-1` and `-2`, on cards of their own), each strong file alone among five of the bot (`alone-...`), the two attackers, and three checks of the exam itself.
- **A stop costs one piece,** about ten minutes. The same command goes on (tried on 26 December: a part was cut off in the middle, and only that piece was played again). `kit.py pack` packs what is there at any time, so that it can be committed.
- **Nobody reads early.** `kit.py times` shows hours and never a result. `kit.py read` gives no figure until every session of every part is there, made with the same settings and the same engine.
- **It says nothing if its own checks fail:** the file under a second name must read exactly 0, a bot asked about all its hands must say the same for its own, a bot that is bad for certain must be refused, a quick bot's changed moves must agree with its plain chips, and what is played twice (`again-...`, the first 16 sessions of two parts, on another machine) must come out the same to the last digit.
- **The first lines of the page are about hidden holes.** Beside the bot sits `cut` at every table: `big-tree` without its moves under 10%, called a thinker. If no table refuses it, the page begins with "Nobody has looked for hidden holes in this bot".
- **Under them, two things that decide nothing:** whether somebody who fools the council's notes has sat against this bot, and the part `tiny`: five ordinary people who bet one big blind after the flop instead of checking.
- **What may come in after the rows were played,** without mixing anything: `"cut and the attackers"`, `"hole finder"` and `"somebody who fools the notes"` in `settings.json`. They are sentences or figures for the page, and the verdict doesn't look at them. Everything else in the settings is fixed with the first hand.
- **Every try is named.** `"tries before"` in `settings.json` lists the earlier exams of the same bot, and the page prints them.

## What it waits for

| What | From whom | Without it |
| --- | --- | --- |
| The owner's yes to `../PLAN.md` | The owner | Nothing plays as judging. `kit.py` refuses while `"judging"` is empty |
| Whether the attackers find hidden holes (`attackers.py`, below) | A machine that has `big-tree`, for about an hour | The exam can play and judge without it. Its page then says that not both attackers have been asked |
| The practice once more, on two machines (below) | Two machines that have `big-tree`, about 25 and 15 minutes | The hours are those of an older commit, and that two machines come to the same figures is shown on one machine only. The exam checks it anyway, but only at its end |
| Our two strangers' files on the machines that play `small-...`, `second-...`, `alone-small-...`, `alone-second-...`: `ae30338d` (0.4 GB) and `d6ae6db9` (5.9 GB). As small forms they have other sha256s. Those go into `settings.json` as `"small forms": ["..."]` beside the old one, before the first hand, because the settings may not change after it | The manager: 26 December, 13:00 to 16:00 UTC at the earliest | All other parts can play first. If they never come, the names go out of `settings.json` before the first hand, and the best verdict is "ready to adopt, strangers missing" |
| Seeds: a block of 30 for the deals, one for each part (1,319,621 to 1,319,650), two seeds of weak players from the judging range, the next free ones (1,316,725 and 1,316,726), and for the row `tiny` the folk's open people of 1,317,857, the same who met the plain file in `runs/adapting`. In `settings.json`: `"judging": {"deals": 1319621, "players": [1316725, 1316726], "people": 1317857}` | The manager registers them on the owner's yes | Nothing plays as judging |

## If the candidate changes before it sits

| What | Where | Then |
| --- | --- | --- |
| Another search, for example with `&known=0.01` | `"candidate"`, `"searcher"` | One word in one line. Then the practice below, for its hours |
| A mend that today's best doesn't have, for example the reading `never-all-in+near-all-in+tiny-check`, or another council | `"candidate"`, `"read"` or `"council"` | One more bot sits at every table by itself: the candidate without search, called `mended`. The page gets a column that says what of the win is the mend's |
| The second mend against tiny bets, `small:` (06:26 UTC, `claude/people-kind-1`) | Nowhere yet | It exists only in the program that measured it (`engine/crates/abr6`), not as a reading of the file. To sit here it must first become one, like `tiny-check`, with its test. Then it is a word in `"read"`, as in the line above |
| A mend that both have | The same words in `"read"` or `"council"` at the top too | Then today's best is another bot than the one adopted on 25 December, and its known figures over R+ (`"known"`) aren't its own any more. Better not |

**What stays today's best, whatever the candidate has:** the plain file that plays on in every play-out, the attackers' other half and their play before the flop, `cut`, the quick bot of the three checks, and the known figures over R+. The counting doesn't mind if the candidate's file answers otherwise than the plain one: it looks at every decision where the bot's chances differ from the plain file's, whatever the reason. Tested in `test_thinker_kit.py`, and played through once on lab files with `known=0.01` and `tiny-check` together.

**One thing outside the kit changes with it:** the test against somebody who fools the council's notes (`runs/one_bot/safety.sh`) names the bot in its own lines. It has to be played with the candidate that sits here.

**After the first judging hand nothing of this may change.** Rows of two candidates are never mixed: the program refuses.

## How long, and who plays what

From one command on each machine to the last row, by `python3 kit.py machines N`. The seconds a hand come from the practice on `big-tree` itself (26 December, 04:20 to 04:45 UTC, four sessions a part, rounded up, `cut` added).

| Free machines | Everything | Without the two attackers | Without our two strangers' files, then their eight parts | Without both |
| --- | --- | --- | --- | --- |
| 10 | 18.1 hours | 15.8 | 13.2, then 4.9 | 10.9 |
| 15 | 12.2 hours | 10.7 | 8.9, then 3.3 | 7.4 |
| 20 | 9.4 hours | 8.2 | 6.9, then 2.5 | 5.8 |

**What decides is in earlier: after 16.5, 11.2 and 8.6 hours.** The last thing on every machine is `tiny`, the row beside the exam, and the page doesn't wait for it. Its 1.7 seconds a hand are a guess from the lab file. The next practice gives the real ones.

Each machine gets one command, `MACHINE=3/15 bash docs/research/runs/exam/thinker/kit/kit.sh` for the third of fifteen, and plays its row from left to right. All end together. The outside bot's parts sit on the first few, because its file takes about 50 minutes to fetch. What needs our own strangers comes last everywhere. If a file isn't there when its turn comes, the machine says so and stops, and the same command goes on later. **The number of machines may not change once they have begun,** or parts are played twice and others not at all.

Ten machines (`python3 kit.py machines 15` prints the table for fifteen):

| Machine | Hours | Parts, and which of their sessions |
| --- | --- | --- |
| 1 | 17.9 | `bot-1`, `alone-bot-1` 0 to 311, `second-1` 0 to 391, `tiny` 0 to 39 |
| 2 | 18.0 | `alone-bot-1` 312 to 416, `bot-2`, `alone-bot-2` 0 to 207, `second-1` 392 to 416, `alone-second-1` 0 to 271, `tiny` 40 to 83 |
| 3 | 17.9 | `alone-bot-2` 208 to 416, `check-strong`, `copies-1`, `formula-1` 0 to 123, `alone-second-1` 272 to 416, `second-2` 0 to 195, `tiny` 84 to 123 |
| 4 | 18.0 | `formula-1` 124 to 416, `amateur-1` 0 to 819, `second-2` 196 to 416, `alone-second-2` 0 to 123, `tiny` 124 to 167 |
| 5 | 18.0 | `amateur-1` 820 to 833, `learned-1`, `alone-copies-1` 0 to 331, `alone-second-2` 124 to 415, `tiny` 168 to 211 |
| 6 | 17.9 | `alone-copies-1` 332 to 416, `copies-2`, `formula-2` 0 to 375, `alone-second-2` 416 to 416, `small-1` 0 to 387, `tiny` 212 to 251 |
| 7 | 17.9 | `formula-2` 376 to 416, `amateur-2`, `learned-2` 0 to 223, `small-1` 388 to 416, `alone-small-1` 0 to 267, `tiny` 252 to 291 |
| 8 | 17.9 | `learned-2` 224 to 416, `alone-copies-2`, `fcpa6` 0 to 2119, `alone-small-1` 268 to 416, `small-2` 0 to 191, `tiny` 292 to 331 |
| 9 | 18.1 | `fcpa6` 2120 to 4999, `wide-t` 0 to 919, `small-2` 192 to 416, `alone-small-2` 0 to 123, `tiny` 332 to 375 |
| 10 | 18.0 | `wide-t` 920 to 1999, `check-bad`, `check-weak`, `again-copies-1`, `again-formula-1`, `alone-small-2` 124 to 416, `tiny` 376 to 416 |

## Do the attackers find hidden holes? About an hour on one machine

**Only from commit a22b549a5 of `claude/exam-thinker-1` or later.** The one before it (466fbf127) leaves fcpa6 out without the fixed file R+. It needs `big-tree` at `~/bots/big-tree/strategy.bps` and nothing else. From the repository's root:

```text
(cd engine && cargo build --release -p abstraction -p search)
python3 docs/research/runs/exam/thinker/kit/attackers.py play
```

It repeats 80 of the exam's own deals first and stops if one differs in a digit. Then commit `kit/rows/attackers.tar.xz`, unread, on any branch. A stop costs one piece, a few minutes.

## The practice on `big-tree`, about 25 minutes on one machine: DONE on 26 December, 04:45 UTC

It needs `big-tree`'s file and nothing else. Practice seeds, never counted. From the repository's root:

```text
PRACTICE=1 SMALL=4 PART="copies-1 formula-1 amateur-1 learned-1 alone-copies-1 fcpa6 wide-t check-bad check-weak" bash docs/research/runs/exam/thinker/kit/kit.sh
python3 docs/research/runs/exam/thinker/kit/kit.py times
```

**What I want back:** the folder `kit/rows-practice/`, committed on any branch. Its times set the hours of each part, and nothing else is taken from it. The first one's rows lie on `claude/exam-four-1` (d0a55a41f).

## Wanted: the same once more, on two machines from one commit, about 25 and 15 minutes

Since that practice the engine has changed: one copy of the file in memory for everybody (on the lab files 2.4 GB instead of 5.2, the same figures to the last digit), search's new switch, the new reading, and the row `tiny`. So before the exam, and again if the candidate changes, both of these from the commit that will play:

```text
PRACTICE=1 SMALL=4 PART="copies-1 formula-1 alone-copies-1 fcpa6 tiny" bash docs/research/runs/exam/thinker/kit/kit.sh          # machine 1
PRACTICE=1 SMALL=4 PART="again-copies-1 again-formula-1 wide-t" bash docs/research/runs/exam/thinker/kit/kit.sh                  # machine 2
```

With both folders in place `kit.py times` says whether the two machines came out the same. What I want back is again `kit/rows-practice/`.

## One machine, step by step

1. `big-tree`'s locked copy at `~/bots/big-tree/strategy.bps`, and what else `kit.py plan` names for the part.
2. `MACHINE=3/10 bash docs/research/runs/exam/thinker/kit/kit.sh`, or `PART="formula-1"` in front for named parts. It builds the engine and the card tables, checks every sha256, and plays.
3. After a stop: the same command.
4. Commit `kit/rows/` and nothing else. Nobody opens it before all parts are there.

Two machines can halve a part: `SHARE=1/2` on one and `SHARE=2/2` on the other. `SHARE=40-79` plays those sessions.
