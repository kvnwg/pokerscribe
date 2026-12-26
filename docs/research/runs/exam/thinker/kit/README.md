# The kit: the exam of a bot that thinks, on free machines

**Status, 26 December 2026: NOT READY.** The programs run, the rule is tested on made-up rows, a whole dry run on lab files went through to the page, and the practice on `big-tree` itself went through without an error (04:20 to 04:45 UTC, `claude/exam-four-1`, at commit adea43cc1). What is still missing is in "What it waits for" below. **No judging seed is registered or played.** Changed on 26 December, 04:40 UTC, after the review: 125,000 hands a table instead of 100,000, `cut` at every table, two short parts played twice, and fcpa6 plays the fixed file's first round.

In plain words: this folder lets ten small free computers sit one exam together. Each takes a few parts, plays them, and sends back its rows without looking at them. When every part is there, one program reads them all and writes the page: passed or not, and why.

| File | What |
| --- | --- |
| `settings.json` | The bot, the tables, the sizes, the limits, every file's sha256. The seeds are empty until the owner's yes |
| `kit.sh` | One machine's work: `MACHINE=3/10 bash docs/research/runs/exam/thinker/kit/kit.sh` |
| `kit.py` | Plays, packs, tells the times, and reads. `python3 kit.py plan` names the parts |
| `attackers.py` | Once, before the exam: what both attackers win from today's best and from `cut`, at full length (`../README.md`, rule 15) |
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
| The attackers' other halves (`attackers.py`, below) | A machine that has `big-tree` and R+'s first round, for about an hour | fcpa6's known figure is one that was read early, and the page can't say whether an attacker finds hidden holes |
| Two short parts again on a second machine (below) | A machine that has `big-tree`, about 20 minutes | That two machines come to the same figures is shown on one machine only. The exam checks it anyway, but only at its end |
| Our two strangers' files on the machines that play `small-...`, `second-...`, `alone-small-...`, `alone-second-...`: `ae30338d` (0.4 GB) and `d6ae6db9` (5.9 GB). As small forms they have other sha256s. Those go into `settings.json` as `"small forms": ["..."]` beside the old one, before the first hand, because the settings may not change after it | The manager: 26 December, 13:00 to 16:00 UTC at the earliest | All other parts can play first. If they never come, the names go out of `settings.json` before the first hand, and the best verdict is "ready to adopt, strangers missing" |
| The fixed file's play before the flop, for fcpa6 (`"first-round"` in `settings.json`): R+ cut down to its first round, 28 MB, no card tables. `blueprint post-process --strategy R+ --out FILE --how before-the-flop` makes it in half a minute where R+ lies, or `blueprint unpack` of the exam's `exam-before-the-flop.pack`. Then its sha256 goes into `settings.json`, before the first hand | The manager | `fcpa6` can't be played as judging: the kit refuses. A practice goes on without it. If it never comes, he plays `big-tree`'s first round as before, and the page has to say that his two halves are two men |
| Seeds: a block of 30 for the deals, one for each part, and two seeds of weak players from the judging range, the next free ones (1,316,725 and 1,316,726) | The manager registers them on the owner's yes | Nothing plays as judging |

## How long, and who plays what

From one command on each machine to the last row, by `python3 kit.py machines N`. The seconds a hand come from the practice on `big-tree` itself (26 December, 04:20 to 04:45 UTC, four sessions a part, rounded up, `cut` added).

| Free machines | Everything | Without the two attackers | Without our two strangers' files, then their eight parts | Without both |
| --- | --- | --- | --- | --- |
| 10 | 15.3 hours | 14.3 | 10.4, then 4.9 | 9.4 |
| 15 | 10.4 hours | 9.8 | 7.2, then 3.2 | 6.4 |
| 20 | 8.0 hours | 7.4 | 5.5, then 2.5 | 5.0 |

Each machine gets one command, `MACHINE=3/15 bash docs/research/runs/exam/thinker/kit/kit.sh` for the third of fifteen, and plays its row from left to right. All end together. The outside bot's parts sit on the first few, because its file takes about 50 minutes to fetch. What needs our own strangers comes last everywhere. If a file isn't there when its turn comes, the machine says so and stops, and the same command goes on later. **The number of machines may not change once they have begun,** or parts are played twice and others not at all.

Ten machines (`python3 kit.py machines 15` prints the table for fifteen):

| Machine | Hours | Parts, and which of their sessions |
| --- | --- | --- |
| 1 | 15.3 | `bot-1`, `alone-bot-1` 0 to 239, `second-1` 0 to 387 |
| 2 | 15.3 | `alone-bot-1` 240 to 416, `bot-2`, `alone-bot-2` 0 to 63, `second-1` 388 to 416, `alone-second-1` 0 to 267 |
| 3 | 15.3 | `alone-bot-2` 64 to 416, `check-strong`, `copies-1` 0 to 247, `alone-second-1` 268 to 416, `second-2` 0 to 191 |
| 4 | 15.3 | `copies-1` 248 to 416, `formula-1`, `amateur-1` 0 to 295, `second-2` 192 to 416, `alone-second-2` 0 to 123 |
| 5 | 15.3 | `amateur-1` 296 to 833, `learned-1` 0 to 375, `alone-second-2` 124 to 415 |
| 6 | 15.3 | `learned-1` 376 to 416, `alone-copies-1`, `copies-2` 0 to 207, `alone-second-2` 416 to 416, `small-1` 0 to 387 |
| 7 | 15.3 | `copies-2` 208 to 416, `formula-2`, `amateur-2` 0 to 243, `small-1` 388 to 416, `alone-small-1` 0 to 271 |
| 8 | 15.3 | `amateur-2` 244 to 833, `learned-2` 0 to 339, `alone-small-1` 272 to 416, `small-2` 0 to 191 |
| 9 | 15.3 | `learned-2` 340 to 416, `alone-copies-2`, `fcpa6`, `wide-t` 0 to 47, `small-2` 192 to 416, `alone-small-2` 0 to 123 |
| 10 | 15.3 | `wide-t` 48 to 999, `check-bad`, `check-weak`, `again-copies-1`, `again-formula-1`, `alone-small-2` 124 to 416 |

## The attackers' other halves, about an hour on one machine

It needs `big-tree` at `~/bots/big-tree/strategy.bps`, and for fcpa6 R+'s play before the flop with its sha256 in `settings.json`. Without the latter it plays wide-T alone (about 40 minutes) and says so; the same command plays the rest later. From the repository's root:

```text
(cd engine && cargo build --release -p abstraction -p search)
python3 docs/research/runs/exam/thinker/kit/attackers.py play
```

It repeats some of the exam's own deals first and stops if one differs in a digit. Then commit `kit/rows/attackers.tar.xz`, unread, on any branch. A stop costs one piece, a few minutes.

## The practice on `big-tree`, about 25 minutes on one machine: DONE on 26 December, 04:45 UTC

It needs `big-tree`'s file and nothing else. Practice seeds, never counted. From the repository's root:

```text
PRACTICE=1 SMALL=4 PART="copies-1 formula-1 amateur-1 learned-1 alone-copies-1 fcpa6 wide-t check-bad check-weak" bash docs/research/runs/exam/thinker/kit/kit.sh
python3 docs/research/runs/exam/thinker/kit/kit.py times
```

**On a second machine, about 20 minutes with the building, two of those parts again** (both machines from the same commit: with both folders in place, `kit.py times` says whether they came out the same. The rows of 04:45 UTC are of an older commit, without `cut`; I hold the other three bots against them by hand):

```text
PRACTICE=1 SMALL=4 PART="again-copies-1 again-formula-1" bash docs/research/runs/exam/thinker/kit/kit.sh
```

**What I want back:** the folder `kit/rows-practice/`, committed on any branch. Its times set the hours of each part, and nothing else is taken from it. The first one's rows lie on `claude/exam-four-1` (d0a55a41f).

## One machine, step by step

1. `big-tree`'s locked copy at `~/bots/big-tree/strategy.bps`, and what else `kit.py plan` names for the part.
2. `MACHINE=3/10 bash docs/research/runs/exam/thinker/kit/kit.sh`, or `PART="formula-1"` in front for named parts. It builds the engine and the card tables, checks every sha256, and plays.
3. After a stop: the same command.
4. Commit `kit/rows/` and nothing else. Nobody opens it before all parts are there.

Two machines can halve a part: `SHARE=1/2` on one and `SHARE=2/2` on the other. `SHARE=40-79` plays those sessions.
