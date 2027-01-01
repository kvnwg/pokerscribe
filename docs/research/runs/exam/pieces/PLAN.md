# The pieces' exam: our best bot with every piece that has passed

**Status, 31 December 2026: CLOSED, line A, leaning on the four files on the turn and the river:** `deals=2 margin=0.7 lean=0.5 lean-on=near lean-on=elder lean-on=other lean-on=coarse lean-streets=turn+river lean-when=shut`. Tried word for word on this engine, every kind of table that `try` knows. It is played only if the manager names this commit. No counted hand is played.

**Like you're five.** Several of us each built a new part for our bot, and each part was tried by itself. The parts that won go onto one bot. Then the bot with the new parts and our best bot of today sit down in the same chair with the same cards, many thousand times, and we count who has more. The new one has to be clearly better among strong players and must not be worse anywhere else.

## Three cases

The council's piece is known: `deals=2 margin=0.7`, with today's door, `fits=10:0.2`, in both chairs. A tighter one costs more with the braver words than with `next` (10:0.15 0.94 ± 0.39 at the three weak kinds, 10:0.1 1.60 ± 0.84; claude/bold-safety-1, 21:12 UTC), so it isn't in this exam: it only shuts doors, and the owner may choose it afterwards. The thinking's piece is leaning (`lean=0.5`), on our four advisers or on our own file alone. The share is 0.5 and not 0.75, because at 0.75 somebody who knows everything wins 11.2 bb/100 more on the river, at 0.5 only 2.2 (claude/search-road-1, 18:57 UTC). The streets, `turn+river` or `river`, are said at the start. The manager names the line.

| Line | The words, as `pieces.py sizes` knows them | Weak tables | Strong tables | Files a machine needs beside the usual ones |
| --- | --- | --- | --- | --- |
| **A** | the council's words; `lean=0.5` with `lean-on=` once each for `near`, `elder`, `other`, `coarse`; `lean-streets=turn+river`; `lean-when=shut` | `next` in both chairs, **the ruler with new deals** | at full size | the four, in their small form |
| **B** | the same, leaning on our own file `five` alone: no `lean-on=` | as A | at full size | none |
| **C** | the council's words alone | as A | **asked only for "not behind"**: a small look, since among strong players the council is shut and the two bots are nearly always one | none |

The program sees from the words which case it has. It also still knows a line that changes the thinking alone (`pieces.py sizes b`): then the weak tables are played by the best bot of 30 December with the old ruler, as this plan had it before. The council's piece has passed, so that line isn't expected.

## The engine

It is in this very commit: main (dec71b75e), the panel's engine with leaning (fa935e3da on claude/fresh-eyes-1: `lean=`, `lean-on=`, `lean-streets=`, `lean-known=`, `lean-when=`, and `adviser-and=`, `adviser-form=mean|least`, `adviser-when=shut`), and what this exam adds:

- **The ruler with new deals** (`engine/crates/exam/src/seated_prices.rs`; `forks --price-on`). It changes no bot.
- **`deals=` and `margin=` may stand in the council's name.** Both are off unless named. Until today they were words of trials, and two tests held them out of every name. Those two tests now hold out the words that are still refused, and wrong values of these two. The older exams' own list still keeps both out.
- From before: a river of two is played with 24 last cards, the two bots share their solves, and a mend of `whole_clock`.

## The one line that is still open

In [`settings.json`](settings.json), `"pieces"`: the words with a space between them, in any order. For example:

```
deals=2 margin=0.7 lean=0.5 lean-on=near lean-on=elder lean-on=other lean-on=coarse lean-streets=turn+river lean-when=shut
```

| Word | Where the program puts it |
| --- | --- |
| `deals=`, `margin=` | into the council |
| `fits=` | into the council, in the place of its `fits=10:0.2` |
| `lean=`, `lean-on=NAME` (once for each file), `lean-streets=`, `lean-known=`, `lean-when=` | into the thinking. `lean=` without `lean-on=` leans on our own file |
| `adviser=NAME`, `adviser-and=NAME` (once for each further file), `adviser-form=`, `-plays=`, `-lead=`, `-least=`, `-streets=`, `-salt=`, `-when=` | into the thinking. NAME is a file of the settings: `near`, `elder`, `other`, `coarse`, `four-flopturn`. Its path and its card groups are filled in, and each machine builds the card groups itself |
| `many=`, `more-turn=`, `more-river=`, `gear=`, `doubles=` | as before. None of them has passed |

Any other word is refused, and so is a path, a file that is asked twice, a word that stands twice, or a sign that would end the word in the bot's name. `pieces.py names` prints both bots.

**`pieces.py close` checks all the rest,** and refuses if one thing is wrong: both bots of today are, letter for letter, those of `app/play/bots.py` and of their frozen pages; without the pieces the new name is the old one again; no adviser is our own file or the file of anybody at a counted table, in any form; the engine of the commit knows every word; the seeds, every sha256 and the seconds are there; and these very words have been **tried** on this very engine (`pieces.py try`: a few practice hands at every kind of table, all bots as the exam plays them).

## Who sits

| Table | In both chairs, once with the pieces and once without | Why |
| --- | --- | --- |
| Strong players, the attackers | `next`, today's best bot ([`FROZEN_NEXT.md`](../told/FROZEN_NEXT.md)), told that it sits alone | it is the one that would play |
| Five weak ones; two or three weak ones among strangers, **if the council changes** (A, B, C) | `next` too | the piece is one of the council that plans ahead, and the old one has no plan. The old ruler can't see it: two such bots are 15 blinds a hand apart there. The new one can |
| The same tables, **if only the thinking changes** (not expected) | the best bot of 30 December ([`FROZEN_BRAVER.md`](../braver/FROZEN_BRAVER.md)), with the old ruler | as this plan had it |
| Five weak ones once more, in that last case | `next`, with the new ruler | **shown, and it decides nothing** |

## The questions

1. **Strong players, four tables:** five `small`, five `second`, five of the outside bot, and five of ours that think (the file with its mend, solving on every street, their council shut, as it is among five of its kind). The four count alike. *A clear win here is what the pieces are for.*
2. **Weak players:** *A clear win here is what the council's piece is for.* Five `formula`, five `amateur`, five `learned`, new people every 300 hands; and two or three of each kind among three or two strangers (six kinds of table).
3. **Attackers:** fcpa6 and wide-T on the same deals. fcpa6 is held against today's best and against the bot without its thinking, wide-T against R+, by way of what is known from the exams before (as in the told exam).
4. **A clever enemy who holds our file and the advisers,** one line on the page: LBR6 knows our play with every hand. What does he win more from the bot with the new thinking than from the same bot without it? It decides nothing.
5. **How long a move takes:** the first six machines ask both bots the same moves, one after the other with nothing beside them, before anything else.

## The rule, written before any hand

1. **A clear win:** *either* over the four strong tables together 2.5 errors in test 1 and 2.5 again in test 2 on fresh cards, and in each test at least 2 errors over the three strangers alone; *or* 2.5 and 2.5 over the three weak kinds together, on fresh cards and fresh people.
2. **No loss,** both tests together. These are the owner's lines ([`../thinker/PLAN.md`](../thinker/PLAN.md), "The rule"):

| Line | It refuses if |
| --- | --- |
| The four strong tables together; the three strangers alone | not better than -0.75, error included (1.96 errors) |
| Each weak kind by itself | not better than -2, error included |
| fcpa6 | he may win 5 more, error included |
| wide-T | he may win 20 more than from R+, error included |
| *Added here:* any one strong table | two errors or more behind |

   A loss of 2 errors or more at the mixed tables stands in the headline and refuses nothing, as in the told exam. Against R+ and against the bot without its thinking the first two lines aren't reckoned again: `next` is far ahead of both, so whoever holds the line against `next` holds it there.
   **A weak kind that refuses although its figure isn't under -2** (written before any row, because by an estimate the ruler is too strict with the new bot, at `amateur` by up to 3.8): then the exam says "not yet" and not "no". That kind alone is played again on fresh evenings by the exact way, each bot on its own way (`LEADS+DRAWS` in more_price.rs, claude/council-judge-1), as many as bring its error to 1.0, read once. If that reading isn't over 2 behind, error included, the owner's line holds; else it's a no. If two kinds refuse, or a figure is under -2, it's a no at once. The page says in its headline that a second measuring was needed, and the owner decides with that in front of them.

   *How that is done:* the program knows nothing of this paragraph and prints a refusal. Whoever reads puts the "not yet" on the page by hand, and only if exactly this case is there and nothing else refuses. It is a second chance that only a refused bot gets, so it makes a pass a little easier; that is why the headline has to say it.
3. **One look,** when every row is there. Before that the page names what is missing and shows no figure.
4. **The exam looks at itself first:** a bot that is bad for certain must be refused; the ruler and the plain chips must agree within 3 errors at three check tables and over all strong, all mixed and all weak tables; the file under a second name must read exactly 0 (where the old ruler prices weak and mixed tables; elsewhere there is no third bot beside the two in one chair); the new ruler has four checks of its own (below); two parts are played on two machines and must be the same digit for digit. If one fails, the exam says nothing.
5. **A pass reads "may become our best bot, on the owner's word".** Only where no second one of ours sits at the table: it is told so.

## The ruler for the weak tables, new here

**Like you're five.** Two robots would make different moves with the same cards. Who is right? Before, we looked only at the cards that were really dealt, and one unlucky card in a big pot drowned everything. Now we shuffle again a hundred times: everybody who still plays gets other cards that he would have played just the same way so far, and we play each robot's move on to the end on all hundred. Then luck has little to say.

It is the idea of `more_price` (claude/council-judge-1), with three differences:

- **Nobody's book is opened.** Which cards somebody may hold is found out by asking him: a hand stays if he would have done the same with it at each of his moves. So the exam's sealed people can sit there as before.
- **A coin says before each hand which of the two bots plays it.** Where today's bot always plays, what the new one gains by the spots it comes to later isn't seen; where the new one always plays, it is counted twice. Half and half, the two mistakes work against each other, but they don't cancel, because a third, weaker bot plays on (next point).
- **A third bot plays on for both** after the tried move: our council without its plan, because a plan inside a plan would take hours. So **the ruler is about 2 bb/100 too strict with the new bot** over the three weak kinds (an estimate: `formula` 1.3, `amateur` 3.8, `learned` 1.0; docs/research/runs/council/rest/THE_EXAMS_RULER.md on claude/council-judge-1): the new one stays in more hands, and what its own later moves would win there isn't counted. A pass stands; a bare no at the weak tables wouldn't be the last word. The page says so beside the figure, no figure is corrected, and the plain chips are expected to say about 2 more than the prices.

**How it is held against plain chips:**

| Check | Where | What it says |
| --- | --- | --- |
| Made-up bots, exact | `engine/crates/exam/tests/seated_prices.rs`, 60,000 hands at each of four tables (five of each kind; two weak ones among three strong) | prices and chips 0.0, 0.8, 0.0 and 0.6 errors apart, on a figure of 40 to 100 errors |
| The same by the coin, with a third bot playing on | same place, 80,000 hands | 0.5 errors apart |
| Two bots that are one | same place | exactly 0 |
| **In the exam:** both real bots, each by itself, whole evenings of test 1 in plain chips | `chips-formula`, `chips-amateur`, `chips-learned` | if they are 3 errors from the prices **of the same evenings**, for one kind or for all three together, the exam says nothing |
| **In the exam:** a bot that is bad for certain, the plain file in the council's place | `check-ruler`, and the same evenings in chips | the prices must refuse it, and agree with the chips |
| **In the exam:** today's bot with other dice (`salt=2`) against itself | `check-dice-` and each kind | must be level within 3 errors: a ruler that pays for being different would show here |

**The plain chips stand on the page beside the verdict,** with their error. They are much coarser than the prices, so the prices decide; but a win that the chips deny isn't believed.

## The ruler everywhere else

As in the exams before, every move in which the two bots differ is priced by playing on. **`more:NEW than OLD`:** both keep the same books, so both sit in one chair, judge the same hands and share each solve. **`apart:NEW than OLD`** with `doubles=` alone: then the books differ, and each plays an evening of its own. The program chooses by the line.

Three things make a figure calmer without moving its mean:

- **24 last cards.** Among players who say their chances, a river of two is played with the dealt last card and 23 others, each counting a 24th (`--last-cards 24`, claude/mixed-pots-1, commit bc16532cb, with its test that the mean stays). On practice cards, five `second`, the same 1,200 hands: a hand was off by 4.98 blinds before and by 0.37 with it.
- **Whole rivers at weak and mixed tables** (`--rivers whole`): 3.49 blinds instead of 4.81 at five `formula`, and no slower.
- **A part of our hands is asked about:** a fortieth among strong players, a twentieth elsewhere.

## How many hands, how long, how likely

`amateur` plays 39,000 hands a test and the other two kinds 16,200 each, at the same cost as equal shares: the ruler is strictest there, and what the piece won there was smallest. The three kinds count alike all the same, and their common error is 1.06 instead of 0.99. The plain chips play the first 54 evenings of each kind, since `formula` and `learned` have no more.

Made for 17 machines and at most 8 hours, from the start line to the last row:

| Free machines | Lines A and B | Line C |
| ---: | ---: | ---: |
| 17 | 6.2 | 5.5 |
| 16 | 6.6 | 5.9 |
| 12 | 8.7 | 7.6 |

`pieces.py sizes A` (or `B`, `C`) prints all of the below again, from the settings.

**Lines A and B.** What was measured on practice cards: the weak tables with `deals=2 margin=0.7`, 1,200 hands a kind; the strong tables with line B, still with the share 0.75, which is the less calm one. 2,400 hands say 0.70 blinds a hand at `small` and 1.03 at `second`, 1.3 and 1.4 core seconds, with other work on the machine; 600 hands say 0.48 and 0.27 at the outside bot and at the thinkers, 0.5 and 1.2 seconds. **A little more than that stands in the tables**, since rare big pots hide from a few hundred hands. For line A, which leans on four more files, the panel reckons about a tenth more time for a line; its noise isn't measured. A program that opens the four files needs about two and a half minutes before its first hand (one core, it builds each file's tree), so line A is cut into pieces of about 25 minutes and not 7. With that and the building of four more card tables line A takes about 7 hours on 17 machines, three quarters of an hour more than the table says. Plain chips, mixed tables and the attackers are estimates.

| | Hands a test | One hand is off by | Error in one test | Both tests |
| --- | ---: | ---: | ---: | ---: |
| **strong players, four tables** | 103,200 |  | 0.29 | 0.20 |
| - `small` | 25,800 | 0.9 bb | 0.56 | 0.40 |
| - `second` | 25,800 | 1.2 bb | 0.75 | 0.53 |
| - the outside bot | 25,800 | 0.9 bb | 0.56 | 0.40 |
| - five of ours, thinking | 25,800 | 0.6 bb | 0.37 | 0.26 |
| the three strangers alone | 77,400 |  | 0.36 | 0.26 |
| **five weak ones, all three kinds** | 71,400 |  | 1.06 | 0.75 |
| - five of `formula` | 16,200 | 3.2 bb | 2.51 | 1.78 |
| - five of `amateur` | 39,000 | 2.8 bb | 1.42 | 1.00 |
| - five of `learned` | 16,200 | 1.7 bb | 1.34 | 0.94 |
| - two or three weak ones among strangers | 10,800 | 3.0 bb | 2.89 | 2.04 |
| the same evenings in plain chips | 48,600 (once) | 7.0 and 7.0 and 7.0 bb | 3.18 | |
| the same bot with other dice | 10,800 (once) | 3.0 and 2.6 and 1.6 bb | 2.38 | |
| the plain file in the council's place, by the prices and in chips | 6,000 and 600,000 | 2.0 and 10.0 bb | 2.58 and 1.29 | |
| fcpa6 | 20,000 (once) | 1.5 bb | 1.06 | |
| wide-t | 1,200 (once) | 6.0 bb | 17.32 | |

| Table | Core hours | Hours of 17 machines |
| --- | ---: | ---: |
| strong: `small` | 20.1 | 0.30 |
| strong: `second` | 21.0 | 0.31 |
| strong: the outside bot | 20.1 | 0.30 |
| strong: five of ours, thinking | 34.4 | 0.51 |
| five weak ones | 173.8 | 2.56 |
| weak ones among strangers | 30.0 | 0.44 |
| fcpa6 | 6.1 | 0.09 |
| wide-t | 20.0 | 0.29 |
| looks at itself | 11.5 | 0.17 |
| the same evenings in plain chips | 44.5 | 0.66 |
| the same bot with other dice | 12.0 | 0.18 |
| **all** | **393** | **5.8** |

| The pieces truly win this much more, bb/100 | Chance of a pass | What refuses them most often |
| --- | ---: | --- |
| as the council's piece did: `formula` +21, `learned` +11, `amateur` +4, mixed +5; +1 at each strong table | 99% | fcpa6 (0%) |
| as the council's piece did: `formula` +21, `learned` +11, `amateur` +4, mixed +5; +0.5 at each strong table | 99% | fcpa6 (0%) |
| as the council's piece did: `formula` +21, `learned` +11, `amateur` +4, mixed +5; level among strong players | 78% | the three strangers alone (17%) |
| half of that; +1 at each strong table | 97% | five of amateur (2%) |
| half of that; +0.5 at each strong table | 97% | five of amateur (2%) |
| half of that; level among strong players | 76% | the three strangers alone (17%) |
| +4 at every weak and mixed table, +1 at each strong table | 85% | five of formula (8%) |
| +3 at every weak and mixed table, +1 at each strong table | 61% | no clear win (27%) |
| +2 at every weak and mixed table, +1 at each strong table | 35% | no clear win (41%) |
| +1 at every weak and mixed table, +1 at each strong table | 17% | five of formula (61%) |
| +4 at every weak one, -1 at each strong table | 0% | the four strong tables (100%) |
| nothing anywhere | 0% | no clear win (100%) |

The last table is reckoned by the program that reads the real exam, 2,000 made-up exams a line.

**Line C:** the weak tables are as above. The strong ones play 24,000 hands a test, and their error is an estimate (one hand 0.3 blinds off, from a council that was shut at all of 1,226 decisions):

| The pieces truly win this much more, bb/100 | Chance of a pass | What refuses them most often |
| --- | ---: | --- |
| as the council's piece did: `formula` +21, `learned` +11, `amateur` +4, mixed +5; level among strong players | 91% | `second` (3%) |
| half of that; level among strong players | 88% | `second` (3%) |
| +4 at every weak and mixed table, level among strong players | 71% | no clear win (19%) |
| +3 at every weak and mixed table, level among strong players | 35% | no clear win (60%) |
| +2 at every weak and mixed table, level among strong players | 6% | no clear win (93%) |
| +1 at every weak and mixed table, level among strong players | 0% | no clear win (100%) |
| +4 at every weak one, -1 at each strong table | 0% | the three strangers alone (100%) |
| nothing anywhere | 0% | no clear win (100%) |

## Mended while the exam was played

**31 December 2026, 23:24 UTC.** The closed kit (5f581d948) couldn't play two of the exam's looks at itself, `check-bad` and `check-mixed`: it asked them by the strong tables' way, which opens the players' books, and nobody may open the books of counted weak players, so the engine refused before their first hand (found by claude/big-pots-1, f45f3d15f, 23:19 UTC). They are now asked by the mixed tables' way, `own`, as in the told exam. The refusal in `open_book.rs` stays as it is. No row of any part had been read when this was written. Both checks are played after this commit, with it, by machine 16, on the very seeds, evenings and sizes that the plan gave them. Every other part goes on with the closed kit: held against each other part by part, the command lines of the two kits differ in these two parts alone, in this one word. The reader takes rows of this commit for these two parts, by name, and for no other.

## Trade-offs

- **If only the thinking changes, the bot of 30 December and not `next` decides at weak tables** (above). A loss that only planning bots have would be seen in the shown figure alone.
- **A third bot plays on after a tried move,** and both bots keep their notes from the same hands. Neither the prices nor their error know what that costs. The plain chips are there to find it; they can see a mistake of about 6 bb/100, not one of 2.
- **Prices from 100 deals and not 200.** The mean stays. Measured on practice cards: 25 deals 3.7 blinds a hand off, 100 deals 1.2 (the council without its plan against the file, `formula`).
- **Line C: the strong tables are a small look.** The council was open at 0 of 1,226 decisions among strangers (claude/fresh-eyes-1), so nearly everything there is exactly 0. If it isn't, the error on the page shows it, and the limits count the error.
- **A council that dares more may pay a cheat who plays the fool,** and nobody in this exam does that. The attackers here know our play but don't pretend. `next` sits only where it is told that it is alone, and there a cheat had already been counted ([`../told/RESULTS.md`](../told/RESULTS.md)); with `margin=` or `deals=` he hasn't been. **That needs its own run before a pass is taken, and it isn't in this kit.**
- **Mixed tables: six kinds of table instead of the told exam's 24.** They are only named in the headline here and not the question.
- **A fortieth or a twentieth of our possible hands is asked about** instead of all. The mean stays, the noise grows; checked in [`../told/fewer_questions`](../told/fewer_questions/README.md).
- **wide-T plays 1,200 hands** instead of 8,000, because he is asked about three bots and costs about a minute a hand. His limit is far off (R+ loses 150 more to him), and the known part of that sum is wider than his own error.
- **Not in it:** BR6 (it can't run on a bot that thinks), somebody who fakes weakness (above), 50 blinds and uneven stacks, the hole finder.

## How to play it

1. The joined engine and this folder in one commit.
2. The words into `"pieces"`, the seeds into `"judging"` (`{"deals": .., "players": [.., ..]}`).
3. On a free machine that has all files, from the repository's root:

```
(cd engine && cargo build --release -p abstraction -p outside && cargo build --release -p exam --example forks && cargo build --release -p exam --example whole_clock)
python3 docs/research/runs/exam/pieces/pieces.py names
python3 docs/research/runs/exam/pieces/pieces.py try
python3 docs/research/runs/exam/pieces/pieces.py close
```

4. One commit (settings, `free.sh`). Then `pieces.py start COMMIT BRANCH BRANCH ..` prints the one text for all machines ([`START.md`](START.md)). Files: `five` with its mend, `small`, `second`, the outside bot, and every adviser of the line on **every** machine (`near`, `elder`, `other`, `coarse` in their small form; `four-flopturn` 1.3 GB).
5. When all rows are there: `pieces.py collect BRANCH ..`, then `pieces.py read`, once.

## What was tried, 31 December, 17:00 to 19:45 UTC

All on one machine, on practice seeds, with the engine of this kit.

- **Line B** (`lean=0.75` on `five` alone, on the turn and the river) and **line A** (on four files, first with `four-flopturn` and `big-tree` standing in, later with the four themselves): a few hands at every kind of table that `pieces.py try` knows, the strong four, the weak three, two mixed ones, the plain chips, the ruler's checks and fcpa6. Everything ran. Both had the share 0.75, as the order then was. Line B was tried again with 0.5 and without `fits=`, word for word as it may be played (the closed commits). Line B also ran with leaning on the river alone, and so did a line that asks two advisers. A try with stand-ins says that the program runs, nothing about the files.
- **Line C** wasn't tried by itself: its words are in both.
- **The ruler's tests** (`engine/crates/exam/tests/seated_prices.rs`, 7) and the kit's (`tools/exam/tests/test_pieces.py`, 61) pass; so does the whole council suite. The seven and the ruler's own tests (`tests/forks.rs`) passed again on the engine with leaning. So did the search suite, and the test that opens our whole bot with every new word (`tests/whole.rs`).
- **Not tried:** wide-T with these words; more than one machine with this form of the kit.

## Who needs which file, for 17 machines or 16

Only the first four numbers need more than `five` and its mend: **1 the outside bot, 2 the outside bot and `second`, 3 `second` and `small`, 4 `small`.** So whoever holds the outside bot but not `small` goes on number 1, and nothing has to be sent. In line A every machine needs the four advisers too (0.6 GB together, at `~/bots/NAME/strategy.bps`); without them only the exam's looks at itself can be played, less than two hours of one machine. A helper takes only pieces whose files it has; the other holders of the outside bot are the reserve for 1 and 2. A machine needs about 4 GB of free disk beside its files: the engine, half a GB of card tables, the rows.

## The first practice evening (31 December, 10:13 to 11:27 UTC, the older form of this kit)

One machine as 1/1, through `free.sh`, on the joined engine with the 24 last cards, with `near` in the place of `four-flopturn` (which isn't on this machine), practice seeds, sessions of 20 hands, two a part, pushing to a copy of the repository.

- **All 36 parts were played, packed, pushed, collected and read;** nothing crashed, nothing was missing, and the two parts that are played twice came out the same.
- **The page says "the exam says nothing", as it must on 40 hands a part:** the bot that is bad for certain can't be refused yet.
- **It found three faults, all mended:** `whole_clock` had moved to another crate, so the start would have stopped at the build; it wanted its table named in another way; and it thought on one core. After the mend the clock was run by itself. On 136 moves `next` takes 1.8 seconds on the flop in the middle and 3.8 at most, and the bot with the pieces the same with two in. With three and more in (`many=`) it takes 11.6 seconds on the flop in the middle and 13.6 at most, from seven moves.
- **Not tried:** more than one machine; `four-flopturn` itself; `doubles=`; the exam's words, which are only tried on the day (`pieces.py try`).
