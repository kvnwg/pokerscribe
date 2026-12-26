# The kit: the exam of a bot that thinks, on free machines

**Status, 26 December 2026: NOT READY.** The programs run, the rule is tested on made-up rows, and a whole dry run on lab files went through to the page. What is still missing is in "What it waits for" below. **No judging seed is registered or played.** Changed on 26 December, 04:40 UTC, after the review: 125,000 hands a table instead of 100,000, `cut` at every table, two short parts played twice, and fcpa6 plays the fixed file's first round.

In plain words: this folder lets ten small free computers sit one exam together. Each takes a few parts, plays them, and sends back its rows without looking at them. When every part is there, one program reads them all and writes the page: passed or not, and why.

| File | What |
| --- | --- |
| `settings.json` | The bot, the tables, the sizes, the limits, every file's sha256. The seeds are empty until the owner's yes |
| `kit.sh` | One machine's work: `MACHINE=3/10 bash docs/research/runs/exam/thinker/kit/kit.sh` |
| `kit.py` | Plays, packs, tells the times, and reads. `python3 kit.py plan` names the parts |
| `../../../../../../tools/exam/tests/test_thinker_kit.py` | The rule on made-up rows |

- **The bot:** `big-tree` with today's council and search under it. **Against:** the same bot without search, on the same cards.
- **The parts:** each table twice (`-1` and `-2`, on cards of their own), each strong file alone among five of the bot (`alone-...`), the two attackers, and three checks of the exam itself.
- **A stop costs one piece,** about ten minutes. The same command goes on (tried on 26 December: a part was cut off in the middle, and only that piece was played again). `kit.py pack` packs what is there at any time, so that it can be committed.
- **Nobody reads early.** `kit.py times` shows hours and never a result. `kit.py read` gives no figure until every session of every part is there, made with the same settings and the same engine.
- **It says nothing if its own checks fail:** the file under a second name must read exactly 0, a bot asked about all its hands must say the same for its own, a bot that is bad for certain must be refused, a quick bot's changed moves must agree with its plain chips, and what is played twice (`again-...`, the first 16 sessions of two parts, on another machine) must come out the same to the last digit.
- **The first lines of the page are about hidden holes.** Beside the bot sits `cut` at every table: `big-tree` without its moves under 10%, called a thinker. If no table refuses it, the page begins with "Nobody has looked for hidden holes in this bot".
- **Every try is named.** `"tries before"` in `settings.json` lists the earlier exams of the same bot, and the page prints them.

## What it waits for

| What | From whom | Without it |
| --- | --- | --- |
| The owner's yes to `../PLAN.md` | The owner | Nothing plays as judging. `kit.py` refuses while `"judging"` is empty |
| A practice of a few minutes on `big-tree` itself (`PRACTICE=1`) | A machine that has the file | The hours are guessed from lab files and from `../../../one_bot/` |
| Our two strangers' files on the machines that play `small-...`, `second-...`, `alone-small-...`, `alone-second-...`: `ae30338d` (0.4 GB) and `d6ae6db9` (5.9 GB). As small forms they have other sha256s. Those go into `settings.json` as `"small forms": ["..."]` beside the old one, before the first hand, because the settings may not change after it | The manager: 26 December, 13:00 to 16:00 UTC at the earliest | All other parts can play first. If they never come, the names go out of `settings.json` before the first hand, and the best verdict is "ready to adopt, strangers missing" |
| The fixed file's play before the flop, for fcpa6 (`"first-round"` in `settings.json`): R+ cut down to its first round, 28 MB, no card tables. `blueprint post-process --strategy R+ --out FILE --how before-the-flop` makes it in half a minute where R+ lies, or `blueprint unpack` of the exam's `exam-before-the-flop.pack`. Then its sha256 goes into `settings.json`, before the first hand | The manager | `fcpa6` can't be played as judging: the kit refuses. A practice goes on without it. If it never comes, he plays `big-tree`'s first round as before, and the page has to say that his two halves are two men |
| Seeds: a block of 30 for the deals, one for each part, and two seeds of weak players from the judging range, the next free ones (1,316,725 and 1,316,726) | The manager registers them on the owner's yes | Nothing plays as judging |

## How long, and who plays what

From one command on each machine to the last row, by `python3 kit.py machines N`. **Provisional: the practice below replaces the guessed seconds a hand, and the tables are made anew.**

| Free machines | Everything | Without the two attackers | Without our two strangers' files, then their eight parts | Without both |
| --- | --- | --- | --- | --- |
| 10 | 16.0 hours | 13.9 | 11.9, then 4.1 | 9.7 |
| 15 | 10.8 hours | 9.4 | 8.2, then 2.6 | 6.7 |
| 20 | 8.3 hours | 7.2 | 6.2, then 2.1 | 5.2 |

Each machine gets one command, `MACHINE=3/15 bash docs/research/runs/exam/thinker/kit/kit.sh` for the third of fifteen, and plays its row from left to right. All end together. The outside bot's parts sit on the first few, because its file takes about 50 minutes to fetch. What needs our own strangers comes last everywhere. If a file isn't there when its turn comes, the machine says so and stops, and the same command goes on later. **The number of machines may not change once they have begun,** or parts are played twice and others not at all.

Ten machines (`python3 kit.py machines 15` prints the table for fifteen):

| Machine | Hours | Parts, and which of their sessions |
| --- | --- | --- |
| 1 | 16.0 | `bot-1`, `alone-bot-1`, `bot-2` 0 to 11, `second-1` 0 to 335 |
| 2 | 15.9 | `bot-2` 12 to 416, `alone-bot-2`, `check-strong`, `copies-1` 0 to 7, `second-1` 336 to 416, `alone-second-1` 0 to 251 |
| 3 | 16.0 | `copies-1` 8 to 416, `formula-1` 0 to 375, `alone-second-1` 252 to 416, `second-2` 0 to 167 |
| 4 | 16.0 | `formula-1` 376 to 416, `amateur-1` 0 to 747, `second-2` 168 to 416, `alone-second-2` 0 to 83 |
| 5 | 15.9 | `amateur-1` 748 to 833, `learned-1`, `alone-copies-1` 0 to 331, `alone-second-2` 84 to 416 |
| 6 | 16.0 | `alone-copies-1` 332 to 416, `copies-2`, `formula-2` 0 to 355, `small-1` 0 to 335 |
| 7 | 16.0 | `formula-2` 356 to 416, `amateur-2` 0 to 727, `small-1` 336 to 416, `alone-small-1` 0 to 251 |
| 8 | 15.9 | `amateur-2` 728 to 833, `learned-2`, `alone-copies-2` 0 to 307, `alone-small-1` 252 to 416, `small-2` 0 to 167 |
| 9 | 16.0 | `alone-copies-2` 308 to 416, `fcpa6`, `wide-t` 0 to 355, `small-2` 168 to 416, `alone-small-2` 0 to 87 |
| 10 | 16.0 | `wide-t` 356 to 999, `check-bad`, `check-weak`, `again-copies-1`, `again-formula-1`, `alone-small-2` 88 to 416 |

## The practice on `big-tree`, about 40 minutes on one machine

It needs `big-tree`'s file and nothing else. Practice seeds, never counted. From the repository's root:

```text
PRACTICE=1 SMALL=4 PART="copies-1 formula-1 amateur-1 learned-1 alone-copies-1 fcpa6 wide-t check-bad check-weak" bash docs/research/runs/exam/thinker/kit/kit.sh
python3 docs/research/runs/exam/thinker/kit/kit.py times
```

**On a second machine, about 20 minutes with the building, two of those parts again** (with both machines' folders in place, `kit.py times` says whether they came out the same):

```text
PRACTICE=1 SMALL=4 PART="again-copies-1 again-formula-1" bash docs/research/runs/exam/thinker/kit/kit.sh
```

**What I want back:** the folder `kit/rows-practice/`, committed on any branch. Its times set the hours of each part, and nothing else is taken from it.

## One machine, step by step

1. `big-tree`'s locked copy at `~/bots/big-tree/strategy.bps`, and what else `kit.py plan` names for the part.
2. `MACHINE=3/10 bash docs/research/runs/exam/thinker/kit/kit.sh`, or `PART="formula-1"` in front for named parts. It builds the engine and the card tables, checks every sha256, and plays.
3. After a stop: the same command.
4. Commit `kit/rows/` and nothing else. Nobody opens it before all parts are there.

Two machines can halve a part: `SHARE=1/2` on one and `SHARE=2/2` on the other. `SHARE=40-79` plays those sessions.
