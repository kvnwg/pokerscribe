# The kit: the exam of a bot that thinks, on free machines

**Status, 26 December 2026, 09:05 UTC: closed for the third time. The owner said yes at 08:46 UTC, if all checks pass, and the judging seeds are registered (`../../../../seeds.json`, "exam-thinker-judging"). `"judging"` stays empty on purpose until the last three things are settled: which searcher, which reading, how many hands. So nobody can start too early with the wrong bot, and no judging hand is played.** The rule is tested on made-up rows, whole dry runs on lab files went through to the page, and the practice on `big-tree` itself went through without an error (04:20 to 04:45 UTC, `claude/exam-four-1`, at commit adea43cc1). What changed since that practice: 125,000 hands a table, `cut` at every table, two short parts played twice, fcpa6 against today's best at 5 with 100,000 hands, wide-T with 40,000, the row of people who bet the least, half the memory, and the candidate is one word. The second closing (598cfae05) took in the engine's mend of the odd ones. The third takes in two words that were not there before, the candidate `D2` and the reading `tiny-first`; whoever names neither plays as before, to the last digit. `kit.py` hasn't changed since dbe2b7b1d. Nothing more changes here without the reviewer's look.

In plain words: this folder lets ten small free computers sit one exam together. Each takes a few parts, plays them, and sends back its rows without looking at them. When every part is there, one program reads them all and writes the page: passed or not, and why.

| File | What |
| --- | --- |
| `settings.json` | The bot, the tables, the sizes, the limits, every file's sha256. The seeds are empty until the owner's yes |
| `kit.sh` | One machine's work: `MACHINE=3/10 bash docs/research/runs/exam/thinker/kit/kit.sh` |
| `kit.py` | Plays, packs, tells the times, and reads. `python3 kit.py plan` names the parts |
| `attackers.py` | Once, beside the exam: whether the two attackers find the holes of `cut` (`../README.md`, rule 15) |
| `../../../../../../tools/exam/tests/test_thinker_kit.py` | The rule on made-up rows |

- **The bot:** `big-tree` with today's council and search under it (`"candidate"` in `settings.json` says which search). **Against:** today's best, the same bot without search, on the same cards.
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
| The owner's yes to `../PLAN.md` | **There: 26 December, 08:46 UTC, if all checks pass** | |
| The searcher (`"candidate"`), the reading (`"read"`) and the size, each fixed once | The deciding test; the owner for the reading; the noise on `big-tree` for the size (`python3 ../sizes.py smallest ...`) | `"judging"` stays empty, and `kit.py` refuses |
| The practice once more, on two machines (below) | Two machines that have `big-tree`, about 25 and 15 minutes | The hours are those of an older commit, and that two machines come to the same figures is shown on one machine only. The exam checks it anyway, but only at its end |
| Our two strangers' files on the machines that play `small-...`, `second-...`, `alone-small-...`, `alone-second-...`: `ae30338d` (0.4 GB) and `d6ae6db9` (5.9 GB). As small forms they have other sha256s. Those go into `settings.json` as `"small forms": ["..."]` beside the old one, before the first hand, because the settings may not change after it | The manager: 26 December, 13:00 to 16:00 UTC at the earliest | All other parts can play first. If they never come, the names go out of `settings.json` before the first hand, and the best verdict is "ready to adopt, strangers missing" |
| Seeds: a block of 30 for the deals, one for each part (1,319,621 to 1,319,650), two seeds of weak players from the judging range, the next free ones (1,316,725 and 1,316,726), and for the row `tiny` the folk's open people of 1,317,857, the same who met the plain file in `runs/adapting`. In `settings.json`: `"judging": {"deals": 1319621, "players": [1316725, 1316726], "people": 1317857}` | **Registered at 08:48 UTC.** They are filled in last, with the three choices above | Nothing plays as judging |

## Is it worth starting? Not with `full` as it is (26 December, 09:05 UTC)

**A bot sits once. With what was read at 09:00 UTC, `full` would get through about 2 times in 100, because of one table: the amateurs.** `claude/one-bot-1` found that full thinking under the council loses 3.47 ± 1.03 there (`runs/one_bot/RESULTS.md`), and the exam allows 2, error included.

The exam's own rules on the measured figures, 125,000 hands a table (`python3 ../sizes.py known 125000 TABLE=FIGURE:ERROR ...`). The attackers aren't in it, so each figure is an upper bound:

| What is taken as known at `amateur` | Gets through |
| --- | --- |
| -3.47 ± 1.03, council with `full` minus council | 1.5 of 100 (with 200,000 hands 2.1) |
| -2.50 ± 0.85, that one and search alone in the deciding test (-0.45 ± 1.50) weighed together, though they are not quite the same question | 5.9 |
| A mended bot at -1.5 ± 0.3 | 19 |
| At -1 ± 0.3 | 48 |
| At 0 ± 0.3 | 94 |

The other tables in every row: copies 0 ± 0.5 (a guess, nothing is measured), our two strangers +1.70 ± 0.60 each, the outside bot +2.25 ± 0.47, `formula` +1.23 ± 0.68, `learned` +3.76 ± 0.70. So everything else is good enough, and **more hands don't help: the bot has to stop losing at that table.** The project asks for a chance of one half before the next exam starts (`docs/research/MANAGER.md`); that means about -1 or better at the amateurs, known to 0.3.

**`D` and `D2` have not been measured there with the council yet.** That row should come before the exam: each of them with the council at `amateur`, by the forks, as `claude/one-bot-1` played `full`.

## What may still be chosen, before the first hand and never after it

**This exam judges the thinking alone.** The candidate and today's best always have the same file, the same reading of the others' bets and the same council. The one difference is search. The review found why it has to be so (`REVIEW.md` on `claude/exam-thinker-review-1`, 05:55 UTC): with a mend of its own a bot could win 2 by the mend, lose 1 by its thinking, and pass. So the kit refuses a candidate with a reading or a council of its own and says why.

| In `settings.json` | Today | What it does |
| --- | --- | --- |
| `"candidate"` | `"full"` | One word. `"full"` is the searcher of the deciding test. `"D"` is the same held to the moves that the file knows (`known=0.01`, `runs/anchored/full/README.md`). `"D2"` holds back only the bets and raises that the file hardly ever makes (`known=0.01&only=raises`, the same page, last part). All three are written out under `"searchers"`. **Which one sits here follows from the deciding test by the rules on that page, not from anything in this folder** |
| `"read"` | `"never-all-in+near-all-in"` | One switch for **both** bots. If the owner says yes to a mend against tiny bets, its word is added here, and both bots sit mended. The proposal is `tiny-first` (`runs/adapting/README.md`, 08:35 UTC): `"never-all-in+near-all-in+tiny-first"`. Strangers keep their own reading (`"strangers read"`). The page then says that what is known over R+ and about `cut` was played with the reading before |

- **The engine knows all these words already.** It has the readings `tiny-first`, `tiny-check`, `tiny-first-folds`, `tiny-folds`, `tiny-bets`, `small-folds` and `small-bets` as they stand on `claude/people-kind-1` at bca03ef2d (08:37 UTC). Without one of them in its name the file plays as before, to the last digit. The commits before 5ed935d30 had `tiny-check` with a fault: don't use them with it.
- **One thing outside the kit goes with the choice:** the test against somebody who fools the council's notes (`runs/one_bot/safety.sh`) names the bot in its own lines. It has to be played with the candidate that sits here.
- **After the first judging hand nothing of this may change.** Rows of two candidates are never mixed: the program refuses.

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

## Do the attackers find hidden holes? DONE on 26 December, 07:11 UTC

fcpa6 does: he wins 4.68 ± 0.77 more from `cut` than from today's best, over his limit of 5 with the error. wide-T doesn't (+1.48 ± 4.20 more than from R+). Both figures are in `settings.json`, the page's first lines use them, and the rows lie in `rows/attackers.tar.xz` (`../README.md`, rule 15). `python3 attackers.py read` prints them again. It has to be played again only when today's best is another file.

## The practice on `big-tree`, about 25 minutes on one machine: DONE on 26 December, 04:45 UTC

It needs `big-tree`'s file and nothing else. Practice seeds, never counted. From the repository's root:

```text
PRACTICE=1 SMALL=4 PART="copies-1 formula-1 amateur-1 learned-1 alone-copies-1 fcpa6 wide-t check-bad check-weak" bash docs/research/runs/exam/thinker/kit/kit.sh
python3 docs/research/runs/exam/thinker/kit/kit.py times
```

**What I want back:** the folder `kit/rows-practice/`, committed on any branch. Its times set the hours of each part, and nothing else is taken from it. The first one's rows lie on `claude/exam-four-1` (d0a55a41f).

## Wanted: the same once more, on two machines from one commit, about 25 and 15 minutes (planned for 09:00 UTC)

Since that practice the engine has changed: one copy of the file in memory for everybody (on the lab files 2.4 GB instead of 5.2, the same figures to the last digit), search's new switch, the new readings, and the row `tiny`. So before the exam, and again if `"candidate"` or `"read"` changes, both of these from the commit that will play:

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
