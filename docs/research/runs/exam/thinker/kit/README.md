# The kit: the exam of a bot that thinks, on free machines

**Status, 26 December 2026: NOT READY.** The programs run, the rule is tested on made-up rows, and a whole dry run on lab files went through to the page. What is still missing is in "What it waits for" below. **No judging seed is registered or played.**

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
- **It says nothing if its own checks fail:** the file under a second name must read exactly 0, a bot asked about all its hands must say the same for its own, a bot that is bad for certain must be refused, and a quick bot's changed moves must agree with its plain chips.

## What it waits for

| What | From whom | Without it |
| --- | --- | --- |
| The owner's yes to `../PLAN.md` | The owner | Nothing plays as judging. `kit.py` refuses while `"judging"` is empty |
| A practice of a few minutes on `big-tree` itself (`PRACTICE=1`) | A machine that has the file | The hours are guessed from lab files and from `../../../one_bot/` |
| Our two strangers' files on the machines that play `small-...`, `second-...`, `alone-small-...`, `alone-second-...`: `ae30338d` (0.4 GB) and `d6ae6db9` (5.9 GB). As small forms they have other sha256s. Those go into `settings.json` as `"small forms": ["..."]` beside the old one, before the first hand, because the settings may not change after it | The manager: 26 December, 13:00 to 16:00 UTC at the earliest | All other parts can play first. If they never come, the names go out of `settings.json` before the first hand, and the best verdict is "ready to adopt, strangers missing" |
| Seeds: a block of 30 for the deals, one for each part, and two seeds of weak players from the judging range, the next free ones (1,316,725 and 1,316,726) | The manager registers them on the owner's yes | Nothing plays as judging |

## How long on ten free machines, and who plays what

From the start to the last row, by `python3 kit.py machines 10`. **Provisional: the practice below replaces the guessed seconds a hand, and the table is made anew.**

| What plays | Hours |
| --- | --- |
| **Everything** | **13.3** |
| Without the two attackers | 11.2 |
| Without our two strangers' files, if they come later | 9.9, and then 3.4 for their eight parts |
| Without both | 7.9 |

Each machine gets one command, `MACHINE=3/10 bash docs/research/runs/exam/thinker/kit/kit.sh`, and plays its row from left to right. All ten end together. The outside bot's parts sit on the first two, because its file takes about 50 minutes to fetch. What needs our own strangers comes last everywhere: `second` on machines 1 to 6, `small` on 6 to 10. If a file isn't there when its turn comes, the machine says so and stops, and the same command goes on later.

| Machine | Hours | Parts, and which of their sessions |
| --- | --- | --- |
| 1 | 13.2 | `bot-1`, `alone-bot-1`, `bot-2` 0 to 23, `second-1` 0 to 267 |
| 2 | 13.2 | `bot-2` 24 to 333, `alone-bot-2`, `check-strong`, `copies-1` 0 to 31, `second-1` 268 to 333, `alone-second-1` 0 to 199 |
| 3 | 13.2 | `copies-1` 32 to 333, `formula-1`, `amateur-1` 0 to 63, `alone-second-1` 200 to 333, `second-2` 0 to 131 |
| 4 | 13.2 | `amateur-1` 64 to 667, `learned-1` 0 to 51, `second-2` 132 to 333, `alone-second-2` 0 to 63 |
| 5 | 13.2 | `learned-1` 52 to 333, `alone-copies-1`, `copies-2` 0 to 103, `alone-second-2` 64 to 327 |
| 6 | 13.2 | `copies-2` 104 to 333, `formula-2`, `amateur-2` 0 to 123, `alone-second-2` 328 to 333, `small-1` 0 to 259 |
| 7 | 13.2 | `amateur-2` 124 to 667, `learned-2` 0 to 111, `small-1` 260 to 333, `alone-small-1` 0 to 191 |
| 8 | 13.2 | `learned-2` 112 to 333, `alone-copies-2`, `fcpa6` 0 to 1031, `alone-small-1` 192 to 333, `small-2` 0 to 123 |
| 9 | 13.2 | `fcpa6` 1032 to 1999, `wide-t` 0 to 451, `small-2` 124 to 333, `alone-small-2` 0 to 59 |
| 10 | 13.3 | `wide-t` 452 to 999, `check-bad`, `check-weak`, `alone-small-2` 60 to 333 |

## The practice on `big-tree`, about 40 minutes on one machine

It needs `big-tree`'s file and nothing else. Practice seeds, never counted. From the repository's root:

```text
PRACTICE=1 SMALL=4 PART="copies-1 formula-1 amateur-1 learned-1 alone-copies-1 fcpa6 wide-t check-bad check-weak" bash docs/research/runs/exam/thinker/kit/kit.sh
python3 docs/research/runs/exam/thinker/kit/kit.py times
```

**What I want back:** the folder `kit/rows-practice/`, committed on any branch. Its times set the hours of each part, and nothing else is taken from it.

## One machine, step by step

1. `big-tree`'s locked copy at `~/bots/big-tree/strategy.bps`, and what else `kit.py plan` names for the part.
2. `MACHINE=3/10 bash docs/research/runs/exam/thinker/kit/kit.sh`, or `PART="formula-1"` in front for named parts. It builds the engine and the card tables, checks every sha256, and plays.
3. After a stop: the same command.
4. Commit `kit/rows/` and nothing else. Nobody opens it before all parts are there.

Two machines can halve a part: `SHARE=1/2` on one and `SHARE=2/2` on the other. `SHARE=40-79` plays those sessions.
