# The kit: the exam of a bot that thinks, on free machines

**Status, 26 December 2026, 10:30 UTC: closed for `C`, the bot that thinks on the river alone.** The owner said yes to the exam at 08:46 UTC, if all checks pass, and to the mend against tiny bets at 09:28 UTC. The mend's last three checks passed, so both bots read by it. The manager named the candidate at 10:26 UTC, before any judging hand, and `"judging"` holds the registered seeds. The rule is tested on made-up rows, whole dry runs on lab files went through to the page (with `C` and with `C-open`), and two machines have practised with `C` on `big-tree` from one commit and came out the same to the last digit. From here on `settings.json` and `engine/` stay as they are until the exam is read.

In plain words: this folder lets ten small free computers sit one exam together. Each takes a few parts, plays them, and sends back its rows without looking at them. When every part is there, one program reads them all and writes the page: passed or not, and why.

| File | What |
| --- | --- |
| `settings.json` | The bot, the tables, the sizes, the limits, the seeds, every file's sha256 |
| `small_forms.json` | The sha256 of a stranger's small form, which may come in later |
| `kit.sh` | One machine's work: `MACHINE=3/10 bash docs/research/runs/exam/thinker/kit/kit.sh` |
| `kit.py` | Plays, packs, tells the times, and reads. `python3 kit.py plan` names the parts |
| `settings-D.json`, `settings-FIVE.json` | The two exams after `C`'s: `D` (`../D.md`), and `five` with `D`'s thinking (`../FIVE.md`). `EXAM=D` or `EXAM=FIVE` in front of every command |
| `new_file.py` | Reads the exam of `five`: that bot stands on another file than today's best, so its lead is a sum of three pieces |
| `attackers.py` | Once, beside the exam: whether the two attackers find the holes of `cut` (`../README.md`, rule 15) |
| `../../../../../../tools/exam/tests/test_thinker_kit.py` | The rule on made-up rows |

- **The bot:** `big-tree` with today's council and search under it (`"candidate"` in `settings.json` says which search). **Against:** today's best, the same bot without search, on the same cards.
- **The parts:** each table twice (`-1` and `-2`, on cards of their own), each strong file alone among five of the bot (`alone-...`), the two attackers, and three checks of the exam itself.
- **A stop costs one piece,** about ten minutes. The same command goes on (tried on 26 December: a part was cut off in the middle, and only that piece was played again). `kit.py pack` packs what is there at any time, so that it can be committed.
- **Nobody reads early.** `kit.py times` shows hours and never a result. `kit.py read` gives no figure until every session of every part is there, made with the same settings and the same engine. The one exception was written down before any row was opened: a first page without our own two strangers, which can say no and can't say yes ("How it is read at the end").
- **It says nothing if its own checks fail:** the file under a second name must read exactly 0, a bot asked about all its hands must say the same for its own, a bot that is bad for certain must be refused, a quick bot's changed moves must agree with its plain chips, and what is played twice (`again-...`, the first 16 sessions of two parts, on another machine) must come out the same to the last digit.
- **The first lines of the page are about hidden holes.** Beside the bot sits `cut` at every table: `big-tree` without its moves under 10%, called a thinker. If no table refuses it, the page begins with "Nobody has looked for hidden holes in this bot".
- **Under them, two things that decide nothing:** whether somebody who fools the council's notes has sat against this bot, and the part `tiny`: five ordinary people who bet one big blind after the flop instead of checking.
- **What may come in after the rows were played,** without mixing anything: `"cut and the attackers"`, `"hole finder"` and `"somebody who fools the notes"` in `settings.json`. They are sentences or figures for the page, and the verdict doesn't look at them. Everything else in the settings is fixed with the first hand.
- **Every try is named.** `"tries before"` in `settings.json` lists the earlier exams of the same bot, and the page prints them.

## What it waits for

| What | From whom | Without it |
| --- | --- | --- |
| The owner's yes, the candidate, the reading, the size, the practice, the judging seeds (1,319,621 to 1,319,650 for the deals, one for each part; 1,316,725 and 1,316,726 for the weak players; the folk's open people of 1,317,857 for the row `tiny`, the same who met the plain file in `runs/adapting`) | **All there** | |
| Our two strangers' files on the machines that play `small-...`, `second-...`, `alone-small-...`, `alone-second-...`: `ae30338d` (0.4 GB) and `d6ae6db9` (5.9 GB). As small forms they have other sha256s: those go into `small_forms.json` | The manager, when the owner's computer is back | **Nothing else waits for them.** Those parts come last on every machine. If a file isn't there the machine says "WAITS" and goes on, and the same command plays them later. Without them there is no page at all, because nothing is read before every row is there |


## Is it worth starting? With `C` yes, with `full` not (26 December, 10:26 UTC)

**`C` under the council is ahead at all three weak kinds** (`claude/cheaper-safety-1`, `runs/council_river/`, on the same rivers with and without it, as the manager read them): `amateur` +0.67 ± 0.14, `learned` +1.11 ± 0.14, `formula` +0.52 ± 0.18. By the exam's own rules such a bot gets through about 96 times in 100 (below). `full` was measured first, and what follows tells why it doesn't sit.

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

**A cure for the cause** is a searcher that rests where the council has looked at a weak player and left the file's move as it is (`rest=open`; `claude/one-bot-1`, `claude/cheaper-safety-1`). Both branches mean the same by it: the council is open if everybody still in has paid for it, the hand counts, and its gate finds each of them unlike us, and an open council's word stands also where that is the file's move.

**What if the cure works?** With weak tables near zero the strong ones set the size. By the rule in `../PLAN.md` (nine chances in ten for a bot that is 1 better among strong players and level at the weak ones) that is **100,000 hands a table and test for a full thinker** (96 of 100; 75,000 gives 84). If it is truly 2 better, as the deciding test says, 50,000 would do too, but the rule doesn't take that for granted.

**Why 50,000 for `C`.** It thinks on one street, so it makes less noise, and one dealt hand costs a fifth of the time. On the lab file, 9,600 hands a table with the council, one hand is off by 1.04 big blinds among copies, 0.86 among five lab strangers, 1.14 at `formula`, 1.92 at `amateur` and 1.48 at `learned` (`full`: 1.7, 1.3, 2.6, 3.7 and 2.1). With those, and with `full`'s 1.4 in the other seating, the rule gives a bot 1 better among strong players **94 chances in 100 at 50,000 hands** and 41 at 25,000. So 50,000 is its size, and the rule never goes under that anyway.

**What `C` may expect,** by what `claude/anchored-1` measured of it on `big-tree` without the council (`runs/anchored/README.md`: outside bot +1.80 ± 0.12, lab stranger +2.01 ± 0.18, copies +2.76 ± 0.23):

| What is taken as known at the weak tables | Gets through |
| --- | --- |
| `formula` +1.4 ± 0.3, `amateur` 0 ± 0.5, `learned` +2.0 ± 0.2 | 96 of 100 |
| `formula` 0 ± 0.3, `amateur` -1 ± 0.3, `learned` 0 ± 0.3 | 60 |

As above, our second stranger is a guess (+2 ± 0.4), and the attackers aren't in it. Against `C` they found nothing (fcpa6 -5.5 ± 1.8, wide-T -27.9 ± 2.6, both less than from the file).

## What may still be chosen, before the first hand and never after it

**This exam judges the thinking alone.** The candidate and today's best always have the same file, the same reading of the others' bets and the same council. The one difference is search. The review found why it has to be so (`REVIEW.md` on `claude/exam-thinker-review-1`, 05:55 UTC): with a mend of its own a bot could win 2 by the mend, lose 1 by its thinking, and pass. So the kit refuses a candidate with a reading or a council of its own and says why.

**One candidate, one word, named before the first hand. The others get no second go in this exam.** A word is one line under `"searchers"` in `settings.json`: what it searches, how many hands each table and test gets, and its core seconds a hand. A new word is a new line there and nothing else.

| Word | What it is | Where it was measured |
| --- | --- | --- |
| `full` | Search on the flop, the turn and the river, the searcher of the deciding test | `runs/search_road/`, `runs/one_bot/RESULTS.md` |
| `D` | The same, but it plays no move that the file makes less than 1 time in 100 with the hand (`known=0.01`) | `runs/anchored/full/README.md` |
| `D2` | The same rule for bets and raises alone (`known=0.01&only=raises`) | The last part of that page |
| **`C`** | Search on the river alone, with D's rule | `runs/anchored/README.md`, answer 3 |
| **`C-open`** | `C` that rests where the council is open (`both:rest=open:COUNCIL\|SEARCHER`): there the council's word stands, also where that is the file's move | `claude/cheaper-safety-1`, "Search under the council" |

- **The order was settled before anybody saw a figure of the deciding test** (the manager, 26 December, 08:14 and 08:47 UTC): `full` if that test says yes, D or D2 in its place by the rules on their page, C if none of them gets a yes. **What changed it:** the test said yes, but `full` under the council loses at the amateurs' table (below). So a candidate starts only if its best figure at each weak kind is above -1 and the table below gives it one half or more (the manager's line of 09:05 UTC, written before any new figure).
- **`C` goes first** (the manager, 09:30 UTC, before any figure of `C` under the council was read): it takes a sixth of the time and has about four fifths of `full`'s gain. If `C` is behind at a weak kind and `C-open` isn't, `C-open` is the candidate. The thinker on all streets would come later, in an exam of its own on fresh cards, against today's best of then.
- **`"read"`** is one switch for **both** bots: `"never-all-in+near-all-in+tiny-first"`, with the mend against tiny bets (`runs/adapting/README.md`, 08:35 UTC) that the owner said yes to at 09:28 UTC. If one of its last three checks shows a loss, the last word goes out again before the first hand, in both bots. Strangers keep their own reading (`"strangers read"`). The page says that what is known over R+ and about `cut` was played with the reading before.
- **Do the nine lines fit C?** All of them. It thinks a fixed number of rounds and has no clock (line 6). Its play can't be written down as a file, because its river answers depend on every hand that both may still hold (line 7). Its size follows from its own noise by the same rule (line 3), and never under 50,000.
- **The engine knows all these words already.** It has the readings `tiny-first`, `tiny-check`, `tiny-first-folds`, `tiny-folds`, `tiny-bets`, `small-folds` and `small-bets` as they stand on `claude/people-kind-1` at bca03ef2d (08:37 UTC). Without one of them in its name the file plays as before, to the last digit. The commits before 5ed935d30 had `tiny-check` with a fault: don't use them with it.
- **Two things outside the kit go with the choice:** the test against somebody who fools the council's notes (`runs/one_bot/safety.sh`) and the hole finder (`holes/candidate.sh` on `claude/exam-thinker-review-1`, which knows `full`, D and D2) name the bot in their own lines. They have to be played with the candidate that sits here.
- **After the first judging hand nothing of this may change.** Rows of two candidates are never mixed: the program refuses.

## How long, and who plays what

`python3 kit.py hours 10 11 15` prints this, in hours:

| Candidate | Hands a table and test | Core hours | 10 machines | 11 machines | 15 machines |
| --- | --- | --- | --- | --- | --- |
| `full` | 125,000 | 934 | 24.0 (16.7) | 21.8 (15.2) | 16.1 (11.3) |
| `D` | 125,000 | 934 | 24.0 (16.7) | 21.8 (15.2) | 16.1 (11.3) |
| `D2` | 125,000 | 934 | 24.0 (16.7) | 21.8 (15.2) | 16.1 (11.3) |
| **`C`** | 50,000 | 93 | 3.1 (2.3) | **2.8 (2.1)** | 2.3 (1.8) |
| `C-open` | 50,000 | 93 | 3.1 (2.3) | 2.8 (2.1) | 2.3 (1.8) |

- **From one command on each machine to the last row.** The seconds a hand are those of the slower of the two practice machines, rounded up. In brackets: when all is there but the parts that need our own two strangers' files. They come last on every machine, so the exam can begin without them.
- **What decides is in a little earlier.** The very last thing on every machine is `tiny`, the row beside the exam, and the page doesn't wait for it.
- The outside bot's parts sit on the first few machines, because its file takes about 50 minutes to fetch.
- **If a stranger's file isn't there when its turn comes, the machine says "WAITS" and goes on with its other parts.** The same command plays what is left later.
- **The number of machines may not change once they have begun,** or parts are played twice and others not at all.
- **Ten machines play it** (the manager, 26 December). Who plays what: `python3 kit.py machines 10` (and `WORD=D` in front for another candidate than the one in the settings). It prints the table, machine by machine.

## Do the attackers find hidden holes? DONE on 26 December, 07:11 UTC

fcpa6 does: he wins 4.68 ± 0.77 more from `cut` than from today's best, over his limit of 5 with the error. wide-T doesn't (+1.48 ± 4.20 more than from R+). Both figures are in `settings.json`, the page's first lines use them, and the rows lie in `rows/attackers.tar.xz` (`../README.md`, rule 15). `python3 attackers.py read` prints them again. It has to be played again only when today's best is another file.

## The practice on `big-tree`

**With `C`: done.** Two machines played 12 sessions a part on 26 December from commit 2e1f8689b, in 12 and 16 minutes, and the 24 sessions that both played **came out the same to the last digit**. The rows are in `rows-practice/` (from `claude/one-bot-1` and `claude/big-pots-1`), and `PRACTICE=1 SMALL=12 python3 kit.py times` prints this. "Noise" is how far one dealt hand is off, in big blinds:

| `C` on `big-tree` | Core seconds a hand | Noise | Noise on the lab file |
| --- | --- | --- | --- |
| Five copies | 0.10 and 0.11 | 0.99 | 1.04 |
| `formula` | 0.17 and 0.20 | 0.72 | 1.14 |
| `amateur` | 0.18 | 0.98 | 1.92 |
| `learned` | 0.17 | 0.58 | 1.48 |
| One copy among five of the bot | 0.37 | 0.58 | 0.82 |
| fcpa6, wide-T | 0.005, 0.15 | | |
| People who bet the least | 0.15 | 1.47 | |

`big-tree` is calmer than the lab file at every table, so the size stays at 50,000 (the rule takes the larger of the two). The settings have these seconds with some room.

From the first exam on, the engine and `settings.json` are those of the closed commit. This is how it was practised:

```text
C=2e1f8689b; git fetch origin claude/exam-thinker-1 && git worktree add --detach ~/thinker-practice $C && cd ~/thinker-practice
mkdir -p ~/thinker-exam/cards ~/thinker-practice-rows && ln -sfn ~/thinker-exam/cards ~/thinker-practice-rows/cards && export PRACTICE=1 SMALL=12 W=~/thinker-practice-rows
PART="copies-1 formula-1 amateur-1 alone-copies-1" bash docs/research/runs/exam/thinker/kit/kit.sh                       # machine 1
PART="again-copies-1 again-formula-1 learned-1 fcpa6 wide-t tiny" bash docs/research/runs/exam/thinker/kit/kit.sh        # machine 2
```

The practice's seeds are never counted, and nothing was taken from it but the times and the noise.

**With `full`: done.** Two machines played the same eight sessions from one commit (dbe2b7b1d) on 26 December, 08:10 to 09:10 UTC, and **every figure came out the same to the last digit**. The rows are in `rows-practice-full/` (from `claude/gifted-hypatia-gvgjrh` and `claude/search-road-1`):

| Core seconds a hand, `full` | Machine 1 | Machine 2 |
| --- | --- | --- |
| Five copies | 0.80 | 0.62 |
| `formula` | 0.79 | 0.54 |
| One copy among five of the bot | 1.23 | |
| fcpa6, wide-T | 1.03 | 6.03 |
| People who bet the least | 0.84 | |

**A third between two machines of the same kind** is what one has to expect. D and D2 think as long as `full`.

## Start: one block for each machine

**All machines play from one named commit, by programs that `kit.sh` builds from it.** The kit writes the commit into every row and the page prints it. In a counted run it refuses `BIN=` and an edited engine, and rows of two commits aren't read together. **The commit: 0a654b59c.**

```text
C=0a654b59c; M=3/10          # this machine's number, and how many there are
git fetch origin claude/exam-thinker-1 && git worktree add --detach ~/thinker-exam-code $C && cd ~/thinker-exam-code
MACHINE=$M setsid nohup bash docs/research/runs/exam/thinker/kit/kit.sh > ~/thinker-exam.txt 2>&1 < /dev/null &
sleep 60; tail -3 ~/thinker-exam.txt
```

- **It needs** `big-tree`'s locked copy at `~/bots/big-tree/strategy.bps`, 4 cores, 15 GB of memory and 15 GB of disk (20 more for a while where the outside bot's file is made). Nothing else runs beside it.
- **After a stop:** the last two lines again, with the same `M`. It costs one piece, about ten minutes.
- **The rows** are packed at the end, unread: `~/thinker-exam-code/docs/research/runs/exam/thinker/kit/rows/`. Copy that folder into the machine's own checkout, commit it on the machine's own branch and push. `python3 docs/research/runs/exam/thinker/kit/kit.py pack` packs what is there at any time. **Nobody opens a row.**
- **When our own two strangers' files come:** put them where the table below says, fetch the small forms' sha256s if the files are small forms, and give the last two lines again:
  `cd ~/thinker-exam-code && git fetch origin claude/exam-thinker-1 && git checkout origin/claude/exam-thinker-1 -- docs/research/runs/exam/thinker/kit/small_forms.json`
- `PART="formula-1"` in the place of `MACHINE=` plays named parts. Two machines can halve a part: `SHARE=1/2` and `SHARE=2/2`. `SHARE=40-79` plays those sessions.

## Our own two strangers: their card tables can be ready before their files

| Stranger | Its file goes to | Its card tables | sha256 of flop, turn, river |
| --- | --- | --- | --- |
| `small`, ae30338d... | `~/bots/stranger/strategy.bps` | `k10`: `--buckets 10 --seed 1` | 222620ba..., 3e4caf69..., db7e6243... |
| `second`, d6ae6db9... | `~/bots/second/strategy.bps` | `k200-second`: `--buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity` | b3538008..., 488db7f8..., c1935a36... |

One command makes both and checks their sha256s: `CARDS="small second" bash docs/research/runs/exam/thinker/kit/kit.sh`. A file in its small form has another sha256. It goes into `small_forms.json`, which isn't one of the settings that the first hand fixes: it may be written there while the others play, as long as no row of that stranger's parts exists. Every row says which file it was played with, the reader refuses rows of two files of one stranger, and the page names a small form.

## How it is read at the end

**In two steps. Written on 26 December 2026, 10:46 UTC, before anybody had opened a row.** The ten machines had been started at 10:42 and were building their programs or had just begun to play, so I can't say "before the first hand" (the commit of 10:46 did). Our own two strangers' files wait for the owner's computer, and nobody knows for how long. So the rest is read once before them. The first page can only say no early, or tell the owner where the exam stands. **It makes nothing easier, and it changes nothing:** not the settings, the sizes, the machines or the candidate.

**Before both:** all rows lie in `kit/rows/` on `claude/exam-thinker-1`, one archive a part and share, from every machine's branch. `python3 kit.py times` says that every part is whole and that what was played twice came out the same. A row that is missing or came out different means no page at all.

**Step 1, once, when everything is there but the parts of our two strangers** (`small-1`, `small-2`, `second-1`, `second-2`, `alone-small-1`, `alone-small-2`, `alone-second-1`, `alone-second-2`): `python3 kit.py read --strangers-missing > FIRST_PAGE`. The page begins with **"NOT THE LAST WORD: our own two strangers haven't played"**, and it says one of three things:

| The first page says | When | What it means |
| --- | --- | --- |
| "Failed for good" | A line is broken that has all its rows already: a weak kind, or an attacker. Or a line among strong files is *clearly* broken without the two strangers, on the wrong side of its limit even with the error counted for the bot | The bot isn't adopted, whatever the strangers' rows say. This is stricter than the rule below, never softer |
| "Ready to adopt, strangers missing" | No line is broken on the rows that are there, the error counted against the bot as always, and there is a clear win. "Strong files" are the copies and the outside bot here, "the strangers" the outside bot alone | The best word it has. It is no pass |
| "Still open" | Anything else | Only the last page can tell |

If one of the exam's own checks fails, it says so and nothing else, as the last page would.

**Step 2, in any case:** the two strangers' parts are played as soon as their files are there, whatever the first page said. **Between the two pages nothing may be chosen, stopped or changed.** Only the sha256 of a stranger's small form may be written down, before any row of that stranger's parts is played.

**Step 3, the verdict:** `python3 kit.py read > PAGE`, once, with every row. **That page alone is the verdict,** by the rule as it stands in `kit.py` at the commit of the start block, on all rows together: no weighing by step, no second chance. A bot that failed for good in step 1 stays refused.

- **Before the word "ready"** these tests run: `tools/exam/tests/test_thinker_*.py`, and `test_every_program_of_the_job_and_its_reader_runs_on_the_rented_machine_s_python` in `tools/council/tests/test_council_3.py` (on `main`; it finds lines that Python 3.11 can't read, and found four in `kit.py` on 26 December).
- **Which program reads:** the last page is read with `kit.py` of the commit that was played, 0a654b59c, and the page says so (the reviewer's wish, 10:41 UTC). The first page needs a later one: `kit.py` of 1bc86c927, whose rule for the verdict is the same letter for letter. This session reads each page and the manager reads it beside, with the same program.
- What may be put into the settings afterwards are the sentences of what others found beside the exam (`"hole finder"`, `"somebody who fools the notes"`, each with `"holds": true` or `false` by its own rule). They can take a yes back in the first line, never give one.
- **A pass adopts nobody.** Whether the winner becomes our best bot is the owner's own decision (26 December, 08:46 UTC).

## The odd ones of 26 December: no part of this kit is touched

`odd` counts how often a bot, asked about all its hands at once, says something else for its own than it played. In the one bot's safety rows it was 26 of 12,295. **Two faults, both only in how an attacker read a council whose notes lie open to him** (`runs/one_bot/README.md`): it left out hands that the council alone would hardly hold, and it set the button into another chair.

| Part of the kit | How the bot is read | Can it have either fault? |
| --- | --- | --- |
| The strong tables, the weak ones, `alone-...`, `tiny`, `again-...` | In its chair with its own notes, every hand judged at the table as it is (`exam::minds`) | No |
| fcpa6, wide-T | As somebody who knows nobody (`search::both::Read::new`). With `pays=` the council never speaks without notes, so it isn't asked at all, and they meet the searcher itself | No |
| The checks (`check-...`) | A quick bot without a council | No |

The rows of rule 14b (`../README.md`) have no council with search in them at all.
