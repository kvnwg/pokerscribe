# An exam at 50 blinds: may the second book go on the shelf?

**Status: DRAFT, 30 December 2026, 15:55 UTC. The program is built and tried; how many hands are needed waits for the noise, which is being measured.** Nothing is played for this exam yet, nothing is adopted, and no rule of another exam changes. $0, on free machines.

**The warning first: at five `formula` the bot may be behind.** In the free check, with everybody at 50 blinds and the thinking on, the new book lost there what it won with the plain file: **-1.36 ± 1.10** (plain +2.28 ± 0.36). The other two weak kinds were clearly ahead. If that is true of the whole bot too, this exam refuses the book, whatever it wins elsewhere. So the first step is a free look at that one table ("Before 16 machines").

**Like you're five.** Our robot has one book, and it was written for a table where everybody has 100 chips. We wrote a second book, for tables where everybody has 50. Now the robot gets both and takes the one that fits the chips in front of it. Before that is allowed for real, the robot with two books and the robot with one sit down in the same chair with the same cards, many thousand times, and we count who has more. The one with two books must be clearly better somewhere and must not be worse anywhere, and where everybody has 100 chips it must play exactly as before, move for move.

## Who sits

| | Our best bot | The same with two books |
| --- | --- | --- |
| Files | `five` (100 blinds) with its mend for very big raises | the same, and `free50` (50 blinds, [`../training/free_check/README.md`](../training/free_check/README.md)) |
| Council, thinking | today's words | the same words, letter for letter |

- **Whoever is our best bot on the day sits in both chairs.** Today that is B of the braver exam ([`../../exam/braver/FROZEN_BRAVER.md`](../../exam/braver/FROZEN_BRAVER.md)). `exam50.py close` refuses to begin if `app/play/bots.py` plays another one than the settings name.
- The second name is made from the first by a program: the file and its mend are taken out, the list of books is put in, and nothing else is touched. `exam50.py names` prints both.
- **If the told exam's candidate becomes our best bot, one part of the engine is missing.** It has `hands=posterior@river` (the council tells the thinking what the others hold), and the engine refuses that word on a shelf, because the thinking has a searcher for each book there. The rest of its name plays on a shelf (tried, five practice hands). The exam's program says so by itself and stops. That part has to be built and tested before this exam can seat that bot.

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
**These figures stand on GUESSED noise and seconds. They will change once the practice is through.**

| | Hands a test | One hand is off by | Error in one test | Both tests |
| --- | ---: | ---: | ---: | ---: |
| strangers who practised with 50 blinds | 120,000 | 1.50 bb | 0.43 | 0.31 |
| strangers who practised with 100, everybody has 50 | 90,000 | 1.50 bb | 0.50 | 0.35 |
| strangers, everybody has 60 | 60,000 | 1.50 bb | 0.61 | 0.43 |
| strangers with a shelf of their own, every seat its own stack | 120,000 | 2.50 bb | 0.72 | 0.51 |
| two weak ones and three such strangers, every seat its own stack | 180,000 | 5.00 bb | 1.18 | 0.83 |
| five of `formula` | 100,200 | 4.00 bb | 1.26 | 0.89 |
| five of `amateur` | 100,200 | 4.00 bb | 1.26 | 0.89 |
| five of `learned` | 100,200 | 4.00 bb | 1.26 | 0.89 |
| all three weak kinds | 300,600 | | 0.73 | 0.52 |
| fcpa6 | 10,000 (once) | 2.4 bb | 2.40 | |
| wide-t | 2,000 (once) | 5.0 bb | 11.18 | |

| Part | Core hours |
| --- | ---: |
| strangers who practised with 50 blinds | 40.4 |
| strangers, everybody has 60 | 20.0 |
| strangers who practised with 100, everybody has 50 | 30.0 |
| five weak ones | 162.2 |
| strangers with a shelf of their own, every seat its own stack | 46.7 |
| two weak ones and three such strangers, every seat its own stack | 120.0 |
| the attackers | 13.9 |
| looks at itself, 100 and 75 blinds | 2.6 |
| **all** | **436** |

| Free machines | Hours from the start to the last row |
| ---: | ---: |
| 16 | 7.2 |
| 12 | 9.4 |
| 8 | 13.9 |
| 4 | 27.5 |

| It truly wins this much more, bb/100 | Chance of a pass | What refuses it most often |
| --- | ---: | --- |
| **as I guess it**: knows 50 +1.5, knows 100 +1, sixty +1, uneven strong +0.7, uneven mixed +0.4, formula +0, amateur +1.5, learned +2 | 26% | five of formula (40%) |
| the same, `formula` +0.5 | 35% | no clear win (28%) |
| the same, `formula` -0.5 | 18% | five of formula (61%) |
| the same, `formula` -1 | 9% | five of formula (79%) |
| the same, `formula` -1.5 | 4% | five of formula (91%) |
| the same, `formula` -2 | 1% | five of formula (97%) |
| the same, strangers who practised with 50 +1 | 9% | no clear win (78%) |
| the same, strangers who practised with 50 +0.75 | 5% | no clear win (91%) |
| the same, strangers who practised with 50 +0.5 | 3% | no clear win (95%) |
| the same, uneven stacks level | 9% | strangers with a shelf of their own, every seat its own stack (69%) |
| nothing anywhere | 0% | no clear win (100%) |
<!-- end of sizes -->

**Whose cards and people.** Still open, the manager gives them: 27 seeds for the deals in one row, and the next two weak people on whom no exam has judged (test 1, test 2). Practice plays cards 1,320,788 with the practice people 1,316,601 and 602.

## Before 16 machines: a free look at five `formula`

The exam costs no money, but a night of 16 machines. Whether the book falls at `formula` can be seen with one machine first: the two whole bots, council and thinking on, everybody with 50 blinds, on practice cards that the exam never uses (1,320,798). It adopts nothing and it counts for nothing in the exam.

How long it takes and what it can show is written here before it starts.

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
| [`settings.json`](settings.json), [`free.sh`](free.sh), [`START.md`](START.md) | **new, built** (`free.sh` is the told exam's with other names, and a test holds them together) |
| `tools/exam/tests/test_exam50.py`: a made-up win, a tie and every broken limit are read rightly; one changed move at 100 or 75 blinds refuses; no two parts have the same cards; the machines play everything once | **new, 37 tests pass** |
| Tried on the real files, 20 to 30 practice hands a table | done here on 30 December: every kind of table opens and plays, the file under a second name read exactly 0, and with 100 and with 75 blinds no move differed. Two strangers that this machine doesn't have (`small`, `second`) had stand-ins, and wide-T, which is slow, was only begun |
| The council's guess told to the thinking on a shelf (`hands=`) | **missing in the engine,** only needed if the told candidate becomes our best bot |
| Locked copies of `free50`, `mwi50`, `odd50` for the machines | **missing,** waits for the owner's own yes |
| Seeds and people for the counted hands | **missing,** from the manager |
| A tried start of `free.sh` on two machines | **missing:** it can only be done when the files can be fetched |

## What this exam doesn't see

- **No check for holes in the new book's tree.** BR6 was never played at 50 blinds. fcpa6 and wide-T are the only attackers.
- **`free50` has no mend for very big raises.** `five` needed one, which was worth 0.71 at the weak tables. Whether the 50-blind book has the same weakness isn't known. With half the chips such raises are all-in much sooner, so I'd expect less of it, and that is a guess.
- **Five of our own kind at one table** and somebody who fakes weakness: the council's rules are the same as at 100 blinds, and nobody has tried them at 50. `claude/stack-sizes-1` has the cheat's strike at 50 on its list, with the council of the lab.
- **25 blinds and less, fewer than six players, the house's cut, tournaments.**
- **The strangers aren't as strong as we'd like.** `mwi50` and `odd50` practised 30 million rounds each with 60 card groups, `free50` 161 million with 90. A better stranger at 50 blinds doesn't exist.
- **Trade-offs.** The new book is a small one: 90 card groups where `five` has 200, a fifth of the practice. A paid one may be better; that question is counted on the free check's page. Weak tables have 20 play-outs for a move that differs instead of 50, which costs noise and no truth.

## How to play it

1. The manager gives the seeds, the people and the files (locked, never in this repository), and the owner says yes.
2. `exam50.py measure` once on a free machine if the best bot changed since. Then `exam50.py close`, one commit, and nothing in this folder changes any more.
3. `exam50.py start COMMIT BRANCH BRANCH ..` prints the text for the machines ([`START.md`](START.md)).
4. Every machine pushes its rows unread. When all are there: `exam50.py collect BRANCH ..`, then `exam50.py read`, once.
