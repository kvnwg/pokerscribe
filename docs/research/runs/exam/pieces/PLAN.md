# The pieces' exam: our best bot with every piece that has passed

@STATUS@

**Like you're five.** Several of us each built a new part for our bot, and each part was tried by itself. The parts that won go onto one bot. Then the bot with the new parts and our best bot of today sit down in the same chair with the same cards, many thousand times, and we count who has more. The new one has to be clearly better among strong players and must not be worse anywhere else.

## Three cases

The council's piece is known: `deals=2 margin=0.7`, and beside it probably a tighter door, `fits=10:0.15` or `10:0.1`. The thinking's piece is leaning (`lean=0.75`), on our four advisers or on our own file alone. The manager names the line.

| Line | The words, as `pieces.py sizes` knows them | Weak tables | Strong tables | Files a machine needs beside the usual ones |
| --- | --- | --- | --- | --- |
| **A** | the council's words; `lean=0.75` with `lean-on=` once each for `near`, `elder`, `other`, `coarse`; `lean-streets=turn+river`; `lean-when=shut` | `next` in both chairs, **the ruler with new deals** | at full size | the four, in their small form |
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
deals=2 margin=0.7 fits=10:0.15 lean=0.75 lean-on=near lean-on=elder lean-on=other lean-on=coarse lean-streets=turn+river lean-when=shut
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
3. **One look,** when every row is there. Before that the page names what is missing and shows no figure.
4. **The exam looks at itself first:** a bot that is bad for certain must be refused; the ruler and the plain chips must agree within 3 errors at three check tables and over all strong, all mixed and all weak tables; the file under a second name must read exactly 0 (where the old ruler prices weak and mixed tables; elsewhere there is no third bot beside the two in one chair); the new ruler has four checks of its own (below); two parts are played on two machines and must be the same digit for digit. If one fails, the exam says nothing.
5. **A pass reads "may become our best bot, on the owner's word".** Only where no second one of ours sits at the table: it is told so.

## The ruler for the weak tables, new here

**Like you're five.** Two robots would make different moves with the same cards. Who is right? Before, we looked only at the cards that were really dealt, and one unlucky card in a big pot drowned everything. Now we shuffle again a hundred times: everybody who still plays gets other cards that he would have played just the same way so far, and we play each robot's move on to the end on all hundred. Then luck has little to say.

It is the idea of `more_price` (claude/council-judge-1), with three differences:

- **Nobody's book is opened.** Which cards somebody may hold is found out by asking him: a hand stays if he would have done the same with it at each of his moves. So the exam's sealed people can sit there as before.
- **A coin says before each hand which of the two bots plays it.** Where today's bot always plays, what the new one gains by the spots it comes to later isn't seen; where the new one always plays, it is counted twice. Half and half, it nearly cancels.
- **A third bot plays on for both** after the tried move: our council without its plan, because a plan inside a plan would take hours. What that leaves out is the reason for the plain chips below.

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

*Being measured.*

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



## The first practice evening (31 December, 10:13 to 11:27 UTC, the older form of this kit)

One machine as 1/1, through `free.sh`, on the joined engine with the 24 last cards, with `near` in the place of `four-flopturn` (which isn't on this machine), practice seeds, sessions of 20 hands, two a part, pushing to a copy of the repository.

- **All 36 parts were played, packed, pushed, collected and read;** nothing crashed, nothing was missing, and the two parts that are played twice came out the same.
- **The page says "the exam says nothing", as it must on 40 hands a part:** the bot that is bad for certain can't be refused yet.
- **It found three faults, all mended:** `whole_clock` had moved to another crate, so the start would have stopped at the build; it wanted its table named in another way; and it thought on one core. After the mend the clock was run by itself. On 136 moves `next` takes 1.8 seconds on the flop in the middle and 3.8 at most, and the bot with the pieces the same with two in. With three and more in (`many=`) it takes 11.6 seconds on the flop in the middle and 13.6 at most, from seven moves.
- **Not tried:** more than one machine; `four-flopturn` itself; `doubles=`; the exam's words, which are only tried on the day (`pieces.py try`).
