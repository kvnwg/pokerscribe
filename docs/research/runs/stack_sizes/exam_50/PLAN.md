# An exam at 50 blinds: may the second book go on the shelf?

*On this branch only this page is new. The programs that it speaks of (`look.sh`, `look.py`, `exam50.py`, the settings, the tests) are those of commit `8ceb28037f760e069d645474b102bcdea7a69a92`: another test plays on this machine and wants the older engine at the tip of its branch.*

**Status: THE FREE LOOK COMES FIRST, 31 December 2026, 06:20 UTC.** The look at five `formula` (below) is ready for the machines, in five shares of about an hour. The exam itself is being closed: its table of sizes and hours below is still the one of 30 December. Nothing is played for this exam yet, nothing is adopted, and no rule of another exam changes. $0, on free machines.

**The warning first: at five `formula` the bot may be behind.** In the free check, with everybody at 50 blinds and the thinking on, the new book lost there what it won with the plain file: **-1.36 ± 1.10** (plain +2.28 ± 0.36). The other two weak kinds were clearly ahead. If that is true of the whole bot too, this exam refuses the book, whatever it wins elsewhere. So the first step is a free look at that one table ("Before 16 machines").

**Like you're five.** Our robot has one book, and it was written for a table where everybody has 100 chips. We wrote a second book, for tables where everybody has 50. Now the robot gets both and takes the one that fits the chips in front of it. Before that is allowed for real, the robot with two books and the robot with one sit down in the same chair with the same cards, many thousand times, and we count who has more. The one with two books must be clearly better somewhere and must not be worse anywhere, and where everybody has 100 chips it must play exactly as before, move for move.

## Who sits

(Agreed with the manager on 31 December 2026, 06:18 UTC, before any hand.)

| | Our best bot | The same with two books |
| --- | --- | --- |
| Files | `five` (100 blinds) with its mend for very big raises | the same, and `free50` (50 blinds, [`../training/free_check/README.md`](../training/free_check/README.md)) |
| Council, thinking | today's words | the same words, letter for letter |

- **The two chairs always hold the same bot of ours, once with one book and once with two.** Which one hangs on the table:

| Table | In both chairs | Why |
| --- | --- | --- |
| Strong strangers (50, 60 and uneven stacks), the attackers, the check that nothing changes at 100 and 75 blinds | `next`, our best bot where no second one of ours sits, since 31 December 2026, 05:12 UTC ([`FROZEN_NEXT.md`](../../exam/told/FROZEN_NEXT.md)). It is told that nobody else at the table is one of ours, and it plans its later moves against weak players | it is the one that would play there |
| Five weak ones; two weak ones among three strangers | the best bot of 30 December ([`FROZEN_BRAVER.md`](../../exam/braver/FROZEN_BRAVER.md)), which still plays wherever a second one of ours sits | with `next` nothing can be read there, see below |
| Five weak ones once more, on the page | `next`, 60,000 hands of each kind | it decides only if it is two errors or more behind over all three kinds together |

- **Why not `next` at every table** (measured on 31 December, practice cards, spread and seconds only). With `next` in both chairs at five weak ones one hand is off by 10 to 20 blinds, against 2.4 with the bot of 30 December; the told exam's counted hands say the same (15.6, 13.7 and 10.2 blinds). Two bots that both plan against the very people soon play different hands, in big pots with many players. The look's 60,000 hands would have an error of 4 to 6 bb/100, and the limit of -2 for each weak kind would refuse a book that is truly level 99 times in 100. The plan's errors would take 17 machines about a week.
- **What that leaves open:** whether planning goes as well with the new book as with the old one at weak tables. I expect the book to matter less to `next` than to the bot before it, because it leaves the book sooner. That is a guess, and the 180,000 hands on the page see only a loss of 6 bb/100 or more.
- `exam50.py close` refuses to begin unless both names are, letter for letter, those of `app/play/bots.py` (`ALONE` and `COUNCIL`) and of their frozen pages.
- The second name is made from the first by a program: the file and its mend are taken out, the list of books is put in, and nothing else is touched. `exam50.py names` prints both.
- **On a shelf the council tells every book's thinking what the others hold on the river** (`hands=posterior@river`), and the shelf's rule says who answers. That is built since 30 December (commit `61d3af7b2`, in main).
- **What was checked of it.** With small test files, both bots of that exam whole, 24 to 40 hands each with 50, 100 and 200 blinds, and `next` also with `many=` and the reading words `small-folds-many` and `big-between`: not one move and not one note differs from the bot on the plain file. With the real files, in 40 practice hands at a `formula` table: `next`, `safe`, and `next` with `many=1000/2000` and the two reading words each move as with `five` alone in all 68 decisions at 100 blinds, and as with `free50` alone in all 59 at 50 (22:13 UTC). So few hands show that the right book answers, not how often the council's word matters; the quick test in the engine has hands in which it does.

## Which book a hand gets, and what happens in between

The shelf looks at the stacks at every decision and takes the book whose depth is nearest by ratio. Between 50 and 100 blinds the border is 71.

| Everybody has | Book | What is known |
| --- | --- | --- |
| 25 | 50 | Nobody has counted it for these files. The 50-blind book is nearer than the other one, and that is all |
| **50** | 50 | The free check, with the thinking: +1.53 ± 0.56 among strangers, +1.79 ± 0.68 at the weak tables |
| **60** | 50 | Not counted. **It is in the exam**, because here the new book is asked away from its own depth |
| 71 | the border | By a straight line between the lab's counts the two books cross at about 73 among strangers. So the border stands about right |
| **75** | 100 | **The same bot as today, move for move.** By the lab's plain files it gives away 0.7 ± 0.5 among strangers and 2.1 ± 0.5 at the weak tables against a book for 75, as today |
| 100 and more | 100 | The same bot as today, move for move |

**Every seat its own stack,** the usual thing at a real table: the depth is that of the player who has to move against the largest stack still in the hand, so one hand may begin with one book and end with the other. The thinking then reads our own earlier moves by the book that it asks now. That happened in 2 hands of 100. It is in the exam, with the lab's list of stacks (20 to 250 blinds, drawn anew for every seat and hand).

## The three questions

**Everybody has 50 blinds unless the line says something else.** The figure is always what the bot with two books wins more than the same bot with one, in the same chair with the same cards.

1. **Strong players.**
   - **Strangers who practised with 50:** `mwi50` and `odd50`. Each has card groups and an order of its own, and `odd50` has other bet sizes too. *This is where a clear win counts.*
   - **The three known strangers,** `small`, `second` and the outside bot. **They never practised at 50 blinds.** They play there as our own bot does today, as if everybody had 100. They only have a limit: beating somebody who is lost at this table is no proof of strength.
   - **Everybody has 60:** `mwi50` and `odd50` again.
   - **Every seat its own stack:** two strangers with a shelf of their own, `mwi50` with `second` and `odd50` with `small`.
2. **Weak players.** Five `formula`, five `amateur`, five `learned`, new people every 300 hands, the council on. *A clear win over all three kinds counts too.* And two weak ones among three of those strangers, every seat its own stack.
3. **Attackers.** fcpa6 and wide-T, both against today's best on the same deals with 50 blinds. R+, the fixed file, never practised at 50, so nobody is held against it here.

**With 100 blinds not one move may change.** That is a test and not a count:
- The engine's own test does it on small files every night (`engine/crates/search/tests/shelf.rs`, `a_shelf_by_its_name`): a shelf of two books is the plain bot, mend included.
- Here it is done once more with the real files, 1,200 hands each: among five `second` and five `learned` with 100 blinds, and five `formula` with 75. **One move that differs refuses the book,** and it is then a fault of the program.

## The rule, written before any hand

1. **A clear win:** 2.5 errors in test 1 and 2.5 again in test 2 on fresh cards and fresh people, *either* among the strangers who practised with 50 *or* over the three weak kinds together.
2. **No loss,** both tests together, error included (1.96 errors):

| Line | Not worse than |
| --- | ---: |
| Strangers who practised with 50; the three known ones; everybody has 60; strangers with every seat its own stack: each by itself | -0.75 |
| Each weak kind by itself | -2 |
| Two weak ones and three strangers, every seat its own stack | -2 |
| fcpa6 wins more from it than from today's best | at most +5 |
| wide-T wins more from it than from today's best | at most +20 |

3. **Nothing changes at 100 and at 75 blinds.**
4. **One look,** when every row is there. Before that the page names what is missing and shows no figure.
5. **The exam looks at itself first:** a bot that is bad for certain must be refused, the ruler must agree with the plain chips within 3 errors on every line, a file under a second name must read exactly 0, two parts are played on two machines and must be the same digit for digit. If one fails, the exam says nothing.
6. **A pass reads "may go on the shelf, on the owner's word".** Nobody else puts it there.

These are the limits of the exams before, moved to 50 blinds. **New are three, and the manager may want others:** the limit at 60 blinds, the two with every seat its own stack, and that the attackers are held against today's best and not against R+.

## How many hands, how long, how likely

<!-- sizes: exam50.py sizes -->
| | Hands a test | One hand is off by | Error in one test | Both tests |
| --- | ---: | ---: | ---: | ---: |
| strangers who practised with 50 blinds | 120,000 | 0.95 bb | 0.27 | 0.19 |
| strangers who practised with 100, everybody has 50 | 102,000 | 1.30 and 3.21 bb | 0.61 | 0.43 |
| strangers, everybody has 60 | 60,000 | 0.95 bb | 0.39 | 0.27 |
| strangers with a shelf of their own, every seat its own stack | 60,000 | 0.60 bb | 0.24 | 0.17 |
| two weak ones and three such strangers, every seat its own stack | 90,000 | 2.48 bb | 0.83 | 0.58 |
| five of `formula` | 200,400 | 3.04 bb | 0.68 | 0.48 |
| five of `amateur` | 100,200 | 3.06 bb | 0.97 | 0.68 |
| five of `learned` | 60,000 | 2.11 bb | 0.86 | 0.61 |
| all three weak kinds | 360,600 | | 0.49 | 0.34 |
| fcpa6 | 10,000 (once) | 4.6 bb | 4.60 | |
| wide-t | 1,000 (once) | 5.0 bb | 15.81 | |

| Part | Core hours |
| --- | ---: |
| strangers who practised with 50 blinds | 50.5 |
| strangers, everybody has 60 | 25.0 |
| strangers who practised with 100, everybody has 50 | 37.5 |
| five weak ones | 263.7 |
| strangers with a shelf of their own, every seat its own stack | 20.7 |
| two weak ones and three such strangers, every seat its own stack | 80.5 |
| the attackers | 27.8 |
| looks at itself, 100 and 75 blinds | 3.7 |
| **all** | **509** |

| Free machines | Hours from the start to the last row |
| ---: | ---: |
| 16 | 8.3 |
| 12 | 11.0 |
| 8 | 16.3 |
| 4 | 32.2 |

| It truly wins this much more, bb/100 | Chance of a pass | What refuses it most often |
| --- | ---: | --- |
| **as I guess it**: knows 50 +1.5, knows 100 +1, sixty +1, uneven strong +0.7, uneven mixed +0.4, formula +0, amateur +1.5, learned +2 | 95% | five of formula (2%) |
| the same, `formula` +0.5 | 96% | strangers who practised with 100, everybody has 50 (1%) |
| the same, `formula` -0.5 | 84% | five of formula (12%) |
| the same, `formula` -1 | 53% | five of formula (46%) |
| the same, `formula` -1.5 | 18% | five of formula (81%) |
| the same, `formula` -2 | 3% | five of formula (97%) |
| the same, strangers who practised with 50 +1 | 78% | no clear win (18%) |
| the same, strangers who practised with 50 +0.75 | 48% | no clear win (49%) |
| the same, strangers who practised with 50 +0.5 | 26% | no clear win (73%) |
| the same, uneven stacks level | 87% | two weak ones and three such strangers, every seat its own stack (8%) |
| nothing anywhere | 0% | no clear win (100%) |
<!-- end of sizes -->

- **A pass hangs on two things: `formula`, and how far ahead the book really is among strangers who practised with 50.** If both are as I guess, it passes 95 times in 100. If `formula` is where the free check saw it (-1.4), about 1 time in 4. If nothing is won anywhere, never.
- **My guess of the truth** is the free check's figure where there is one (+1.5 among strangers, +1.5 to +2 at `amateur` and `learned`), and 0 at `formula`, because the council plays there once it knows a player, and it wasn't in the free check. The others are guesses and nothing more.
- **Where the hands go:** `formula` gets twice as many as `amateur` and three times as many as `learned`, because the verdict is likeliest to turn there. The outside bot's table is three times as loud as the other strangers' and gets three times their hands.
- **The hours** are from the start line to the last row, half an hour of building included.

**What was measured** (30 December, the real files, practice cards, eight sessions of 300 hands a table; no mean was printed). The plan reckons with a quarter more noise than this, because eight sessions know it no better, and a fifth more time for opening the files:

| Table | One hand is off by | Moves that differ in 100 hands | Core seconds a hand |
| --- | ---: | ---: | ---: |
| `mwi50` / `odd50` | 0.64 / 0.76 bb | 122 / 119 | 0.49 / 0.62 |
| the outside bot | 2.57 bb | 120 | 0.50 |
| `formula` / `amateur` / `learned` | 2.43 / 2.45 / 1.69 bb | 126 / 133 / 122 | 1.08 / 1.18 / 0.97 |
| every seat its own stack, five strangers | 0.31 bb | 37 | 0.51 |
| the same, two `formula` / two `amateur` | 1.98 / 0.47 bb | 43 / 55 | 1.01 / 1.34 |
| fcpa6 (240 hands) / wide-T (80 hands) | 3.7 / 3.7 bb | | 4.0 / 43 |

**Two holes in it:** `small` and `second` aren't on this machine. Where they sit beside `mwi50` and `odd50`, two lab files stood in for them, and their own tables weren't measured at all; the plan reckons with 1.3 there. `exam50.py measure` on the first machine that has them says it before the exam is closed.

**The ruler** is the one of the exams before (`apart:NEW than OLD`): each bot plays its own sessions on the same cards, and every move that differs from the plain file is priced by playing on. Here the new bot stands on another file, so nearly every move of its own is priced, more than one a hand. I tried a second way on the same practice hands at five `formula`: each bot over the file that it stands on. It is no better, and it would still need the two files' own difference on top:

| Five `formula`, 2,400 practice hands | One hand is off by | Core seconds a hand |
| --- | ---: | ---: |
| The exam's ruler | 2.43 bb | 1.08 |
| Each bot over its own file, the two together | 2.46 bb | 1.02 |
| Plain chips | 5.65 bb | |

**Fewer questions where a bot plans, as in the told exam** ([`its plan`](../../exam/told/PLAN.md), "The ruler"). At each decision the ruler asks both bots what they would do with every hand that they could hold, about a thousand, so that our own luck with the cards falls out. A bot that plans needs nearly all its time for these answers. So where `next` sits at five weak ones it is asked about the dealt hand alone (`--own-parts 1326`): the mean, every chip and every move stay what they are. I tried one part in 170, seven or eight hands, on the same cards: 1,414 seconds a session instead of 577, and just as loud (10.8 blinds a hand and 10.7). The noise there comes from big pots that the two bots play differently, and not from our own cards. The bot of 30 December is asked about every hand, as in its own exam.

**Whose cards and people** (given by the manager on 31 December 2026, 05:31 UTC, in the register as `exam-50`): the deals 1,322,021 to 1,322,050, one seed for each kind of table, 051 to 060 held; the weak people 1,316,742 (test 1) and 1,316,743 (test 2). Practice plays cards 1,320,788 with the practice people 1,316,601 and 602.

## Before 16 machines: a free look at five `formula`

The exam costs no money, but a day of 16 machines. Whether the book falls at `formula` can be seen with a small part of that first: the best bot of 30 December in both chairs, council and thinking on, everybody with 50 blinds, on practice cards that the exam never uses (1,320,798) with the practice people 1,316,605. It adopts nothing and it counts for nothing in the exam.

**Size, fixed before its first hand:** 200 sessions of 300 hands, 60,000 in all, in five shares of about 60 minutes on a free machine (five pieces of eight sessions each, 1.1 core seconds a hand), building not counted. A machine that is through may take another share. [`look.sh`](look.sh) plays a share, [`look.py`](look.py) reads all of them, once, and says nothing before every session is there. It is not made longer.

**The line,** from the repository's root, with the share's number and the machine's own branch. It needs `five` with its mend, as every exam before, and `free50`:

```
C=<the commit>; git fetch -q origin $C && git checkout -q --detach $C && COMMIT=$C MACHINE=3/5 BRANCH=claude/my-own bash docs/research/runs/stack_sizes/exam_50/look.sh
bash docs/research/runs/stack_sizes/exam_50/look.sh look        # what it is doing
bash docs/research/runs/stack_sizes/exam_50/look.sh stop        # ends it and pushes what is whole; the same line goes on where it was
```

**Two machines can measure meanwhile:** the same line with `MACHINE=measure-1/2` and `measure-2/2`. They play four practice sessions at each other kind of table and push `look-B-rows/measured-1-of-2.txt`: how far a hand is off and the seconds a hand, never a mean. With that the exam's sizes are set before it is closed. They need the exam's other files too (`mwi50`, `odd50`, `small`, `second`, the outside bot) and leave out what isn't there.

It comes back at once, builds the engine and the card tables, checks every file against its sha256, plays, and pushes its rows unread every 15 minutes. Its last headline is `50 BLINDS, THE LOOK, SHARE 3 OF 5: ALL ITS ROWS ARE THERE`. Nobody reads a row. I collect them and read once, when all 200 sessions are there.

**How it is read** (the manager's rule of 31 December 2026, 05:31 UTC, written here before the first hand; it takes the place of a table of mine with -0.5 and -1.5):

| The shelf at five `formula` | What follows |
| --- | --- |
| two errors or more behind | The exam isn't played, and the page says so |
| anything else | The exam starts at once |

**What the look can't see:** its error is about 1 bb/100, so a book that is truly 1.4 behind there, as the free check saw it with the thinking alone, is stopped only about 1 time in 4. The exam itself would then refuse it. A stop is a clear sign, a start is no promise.

**Nobody has looked at any of these hands before.** The look was begun on 30 December at 21:02 UTC with the best bot of that day and stopped a few minutes later, before its first sessions were whole.

## If a book has to learn the house's cut

`claude/shared-tree-lines-4` counts today what it costs never to have practised the cut that the house takes from every pot. **If its answer is yes, this exam should wait.** Then:

- **`free50` is practised again with the cut:** the same recipe with one word more, about 4 hours on a free machine. The two strangers `mwi50` and `odd50` too (an hour together), or everybody at the table would play a game without it. Then the free check again (half a day). All of it $0.
- **`five` has to learn it as well,** or the shelf would hold two books for two different games. That is a paid full-size training. **So it is a question about all books at once, not about this one.**
- **The engine isn't ready for it.** The council and the thinking refuse a file that was trained with a cut, because their own play-outs don't take one; only the plain file can play there. And the exam's ruler can't play a table with a cut. Both have to be built and tested first, by whoever is asked to.
- This plan then stays as it is, with other files and one word more for every table.

If the answer is no, nothing here changes.

## What plays it: what was there and what is new

| Part | State |
| --- | --- |
| The shelf for the whole bot (`shelf:LIST`), tables with other stacks (`--stacks`), strangers with a shelf, weak ones beside them | was there (main) |
| Dealing the parts to the machines, pushing, helping, checking the files, the reader's look at itself | was there: `../../exam/told/told.py`, used as it is |
| [`exam50.py`](exam50.py): the tables, the two names, the lists of books on every machine, this rule, the page, the sizes | **new, built** |
| [`look.py`](look.py): the free look at five `formula`. [`settings.json`](settings.json), [`free.sh`](free.sh), [`START.md`](START.md) | **new, built** (`free.sh` is the told exam's with other names; `exam50.py close` makes it anew, so what is mended there is mended here) |
| `tools/exam/tests/test_exam50.py`: a made-up win, a tie and every broken limit are read rightly; one changed move at 100 or 75 blinds refuses; no two parts have the same cards; the machines play everything once | **new, 47 tests pass,** on main and on the state that the told exam plays with |
| Tried on the real files | done on 30 December: every kind of table opens and plays, 80 to 2,400 practice hands each; the file under a second name read exactly 0; with 100 and with 75 blinds no move differed in 93 decisions |
| The council's guess told to the thinking on a shelf (`hands=`), needed if `next` or `safe` of the told exam becomes our best bot | **new, built:** commit `61d3af7b2`, waits to be taken into main |
| Locked copies of `free50`, `mwi50`, `odd50` for the machines | **done,** 31 December, 05:13 UTC: stored, fetched again, unlocked and compared, all three right |
| Seeds and people for the counted hands | given and registered, 31 December |
| A tried start of `free.sh` on two machines | **missing.** The files can be fetched now, so it can be done when two machines are free |

## What this exam doesn't see

- **No check for holes in the new book's tree.** BR6 was never played at 50 blinds. fcpa6 and wide-T are the only attackers.
- **`free50` has no mend for very big raises.** `five` needed one, which was worth 0.71 at the weak tables. Whether the 50-blind book has the same weakness isn't known. With half the chips such raises are all-in much sooner, so I'd expect less of it, and that is a guess.
- **Five of our own kind at one table** and somebody who fakes weakness: the council's rules are the same as at 100 blinds, and nobody has tried them at 50. `claude/stack-sizes-1` has the cheat's strike at 50 on its list, with the council of the lab.
- **25 blinds and less, fewer than six players, the house's cut, tournaments.**
- **The strangers aren't as strong as we'd like.** `mwi50` and `odd50` practised 30 million rounds each with 60 card groups, `free50` 161 million with 90. A better stranger at 50 blinds doesn't exist.
- **Trade-offs.** The new book is a small one: 90 card groups where `five` has 200, a fifth of the practice. A paid one may be better; that question is counted on the free check's page. Weak tables have 20 play-outs for a move that differs instead of 50, which costs noise and no truth.

## How to play it

1. The manager gives the seeds, the people and the passes of the locked files (never in this repository), and the owner says yes to the exam.
2. `exam50.py measure` once on a free machine if the best bot changed since. Then `exam50.py close`, one commit, and nothing in this folder changes any more.
3. `exam50.py start COMMIT BRANCH BRANCH ..` prints the text for the machines ([`START.md`](START.md)).
4. Every machine pushes its rows unread. When all are there: `exam50.py collect BRANCH ..`, then `exam50.py read`, once.
