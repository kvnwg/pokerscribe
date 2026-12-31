# The pieces' exam: our best bot with every piece that has passed

**Status, 31 December 2026, 12:27 UTC: ON HOLD.** The second file `four-flopturn` got a NO on its own test at 12:15 UTC (ahead over four tables, but clearly behind at `small`), so there is no piece to examine. The kit stays for the next form of the second file. No counted hand is played, nothing is adopted.

**What is left before it can start:** the words, `pieces.py measure`, `sizes` and the hands a part (the tables below are still those of the older, longer line of words and of the older rule), `try`, `close`. Measured with `adviser=near adviser-when=shut` on the joined engine, practice cards: a hand is off by 0.24 blinds at five `formula` (0.80 core seconds a hand), 0.32 at `learned` (0.70), and by 1.03 at `second` (0.99) and 0.66 at `small` (0.84), those two without `adviser-when=`. So all three weak kinds by themselves should be affordable.

**Like you're five.** Several of us each built a new part for our bot, and each part was tried by itself. The parts that won go onto one bot. Then the bot with the new parts and our best bot of today sit down in the same chair with the same cards, many thousand times, and we count who has more. The new one has to be clearly better among strong players and must not be worse anywhere else.

## The engine

It is in this very commit: claude/fresh-eyes-1's join, and on top of it commits of the ruler alone that change no bot: a river of two is played with 24 last cards (bc16532cb of claude/mixed-pots-1), the two bots share their solves (afde84937 of claude/search-road-1, rows the same to the byte), and a mend of `whole_clock`. **Since the join that program asked every move on one core instead of four: seconds that somebody read from it before the mend are far too long.**

## The one line that is still open

In [`settings.json`](settings.json), `"pieces"`: the words with a space between them, in any order. For example:

```
adviser=four-flopturn adviser-when=shut
```

`adviser-when=shut`: the second file is asked only while the council isn't open for this hand. Out since this morning, on their own tests: `gear=`, the new bet sizes, `many=`. The smooth D (`doubles=small`) stays out of this exam by the manager's word: with it the two bots keep different books, and each would have to play evenings of its own.

| Word | Where the program puts it |
| --- | --- |
| `adviser=NAME` and `adviser-plays=`, `-lead=`, `-least=`, `-streets=`, `-salt=`, `-when=` | into the thinking. NAME is a file of the settings; its path and card groups are filled in |
| `many=`, `more-turn=`, `more-river=` | into the thinking. (The new sizes got a NO at 09:47 UTC on 31 December, so the last two are most likely not needed) |
| `gear=` | in front |
| `doubles=` (the smooth D) | into the council |

`adviser-and=` and `adviser-form=` (several second files, claude/mixed-pots-1, not decided yet) aren't known here: this kit takes one second file. Any other word is refused, and so is a path, a word that stands twice, or a sign that would end the word in the bot's name. `pieces.py names` prints both bots.

**`pieces.py close` checks all the rest,** and refuses if one thing is wrong: both bots of today are, letter for letter, those of `app/play/bots.py` and of their frozen pages; without the pieces the new name is the old one again; the second file is neither our own nor the file of anybody at a counted table, in any form; the engine of the commit knows every word; the seeds, every sha256 and the seconds are there; and these very words have been **tried** on this very engine (`pieces.py try`: a few practice hands at every kind of table, all bots as the exam plays them).

## Who sits

| Table | In both chairs, once with the pieces and once without | Why |
| --- | --- | --- |
| Strong players, the attackers | `next`, today's best bot ([`FROZEN_NEXT.md`](../told/FROZEN_NEXT.md)), told that it sits alone | it is the one that would play |
| Five weak ones; two or three weak ones among strangers | the best bot of 30 December ([`FROZEN_BRAVER.md`](../braver/FROZEN_BRAVER.md)) | two bots that both plan ahead against the same weak people drift apart in big pots: 10 to 20 blinds of noise a hand, measured on claude/next-tree-1 and here (below). Nothing could be read |
| Five weak ones once more | `next` | **shown, and it decides nothing** |

**What that leaves open:** whether the pieces go as well with planning ahead as with the older council at weak tables. The shown figure sees only a big loss.

## The questions

1. **Strong players, four tables:** five `small`, five `second`, five of the outside bot, and five of ours that think (the file with its mend, solving on every street, their council shut, as it is among five of its kind). The four count alike. *A clear win here is what the pieces are for.*
2. **Weak players:** five `formula`, five `amateur`, five `learned`, new people every 300 hands; and two or three of each kind among three or two strangers (six kinds of table).
3. **Attackers:** fcpa6 and wide-T on the same deals. fcpa6 is held against today's best and against the bot without its thinking, wide-T against R+, by way of what is known from the exams before (as in the told exam).
4. **A clever enemy who holds both files,** one line on the page: LBR6 knows our play with every hand. What does he win more from the bot that asks the second file than from the same bot without that one word? It decides nothing.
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
4. **The exam looks at itself first:** a bot that is bad for certain must be refused; the ruler and the plain chips must agree within 3 errors at three check tables and over all strong, all mixed and all weak tables; the file under a second name must read exactly 0 (at the weak and mixed tables; among strong ones the engine takes no third bot beside the two in one chair); two parts are played on two machines and must be the same digit for digit. If one fails, the exam says nothing.
5. **A pass reads "may become our best bot, on the owner's word".** Only where no second one of ours sits at the table: it is told so.

## The ruler

As in the exams before, every move in which the two bots differ is priced by playing on. **`more:NEW than OLD` where the pieces leave the council alone:** both keep the same books, so both sit in one chair, judge the same hands and share each solve. **`apart:NEW than OLD` if the council changes** (`doubles=`): then the books differ, and each plays an evening of its own. The program chooses by the line.

Three things make a figure calmer without moving its mean:

- **24 last cards.** Among players who say their chances, a river of two is played with the dealt last card and 23 others, each counting a 24th (`--last-cards 24`, claude/mixed-pots-1, commit bc16532cb, with its test that the mean stays). On practice cards, five `second`, the same 1,200 hands: a hand was off by 4.98 blinds before and by 0.37 with it.
- **Whole rivers at weak and mixed tables** (`--rivers whole`): 3.49 blinds instead of 4.81 at five `formula`, and no slower.
- **A part of our hands is asked about:** a fortieth among strong players, a twentieth elsewhere.

**The joined engine needs `--last-cards`,** or `pieces.py try` stops at the first strong table.

## How many hands, how long, how likely

<!-- sizes: pieces.py sizes -->

| | Hands a test | One hand is off by | Error in one test | Both tests |
| --- | ---: | ---: | ---: | ---: |
| **strong players, four tables** | 207,000 |  | 0.48 | 0.34 |
| - `small` | 60,000 | 2.2 bb | 0.90 | 0.64 |
| - `second` | 51,000 | 2.0 bb | 0.89 | 0.63 |
| - the outside bot | 21,000 | 1.0 bb | 0.69 | 0.49 |
| - five of ours, thinking | 75,000 | 3.5 bb | 1.28 | 0.90 |
| **tables with weak players, four kinds** | 144,000 |  | 0.79 | 0.56 |
| - five of `formula` | 60,000 | 4.2 bb | 1.71 | 1.21 |
| - five of `amateur` | 21,000 | 2.2 bb | 1.52 | 1.07 |
| - five of `learned` | 27,000 | 2.2 bb | 1.34 | 0.95 |
| - two or three weak ones among strangers | 36,000 | 3.2 bb | 1.69 | 1.19 |
| shown: `next` at the three weak kinds | 9,000 (once) | 15.0 and 15.0 and 15.0 bb | 15.81 | |
| fcpa6 | 20,000 (once) | 1.5 bb | 1.06 | |
| wide-t | 1,200 (once) | 6.0 bb | 17.32 | |

| Table | Core hours | Hours of 17 machines |
| --- | ---: | ---: |
| strong: `small` | 46.7 | 0.69 |
| strong: `second` | 46.4 | 0.68 |
| strong: the outside bot | 18.1 | 0.27 |
| strong: five of ours, thinking | 129.2 | 1.90 |
| five weak ones | 167.9 | 2.47 |
| weak ones among strangers | 59.9 | 0.88 |
| fcpa6 | 6.1 | 0.09 |
| wide-t | 20.0 | 0.29 |
| looks at itself | 1.7 | 0.02 |
| shown: `next` at five weak ones | 10.8 | 0.16 |
| **all** | **507** | **7.5** |

| Free machines | Hours from the start to the last row |
| ---: | ---: |
| 17 | 8.0 |
| 16 | 8.4 |
| 12 | 11.0 |

| The pieces truly win this much more, bb/100 | Chance of a pass | What refuses them most often |
| --- | ---: | --- |
| +3 at each strong table, level elsewhere | 93% | the four kinds of table with weak players (6%) |
| +2 at each strong table, level elsewhere | 83% | no clear win (10%) |
| +1.5 at each strong table, level elsewhere | 49% | no clear win (47%) |
| +1 at each strong table, level elsewhere | 10% | no clear win (89%) |
| +0.5 at each strong table, level elsewhere | 1% | no clear win (99%) |
| the same +2 in the mean, all of it at two tables: `small` and `second` +4 | 81% | no clear win (10%) |
| +2 at each strong table, -0.5 at every weak and mixed one | 67% | the four kinds of table with weak players (23%) |
| +2 at each strong table, -1 at every weak and mixed one | 38% | the four kinds of table with weak players (55%) |
| +2 at each strong table, -2 at every weak and mixed one | 2% | the four kinds of table with weak players (98%) |
| nothing anywhere | 0% | no clear win (100%) |

<!-- end of sizes -->

**Read it so:** a true +2 bb/100 at the strong tables passes both of their tests about nine times in ten. The whole exam is passed a little less often, because an equal bot is refused at the weak tables now and then by bad luck. A loss of 1 there is refused more often than not, a loss of 2 nearly always.

- **The noise is guessed with room above it.** Measured on 1,200 practice hands a table, with `near` as the second file: `small` 1.7, `second` 0.4, the outside bot 0.3, five who think 2.9, `formula` 3.5, `amateur` 1.3, `learned` 1.7, a mixed table 2.3. The noise is a few huge pots, and 1,200 hands may have met none. The errors on the page come from the exam's own rows.
- **On the day:** `pieces.py measure` on a machine with all files writes the true words' noise and seconds into the settings, before the close. Then `pieces.py sizes`, and if the hours don't fit, fewer hands before the first row, never after.

## Trade-offs

- **B and not `next` decides at weak tables** (above). Cost: a loss that only planning bots have would be seen in the shown figure alone, and only if it is big.
- **Mixed tables: six kinds of table instead of the told exam's 24.** They are only named in the headline here and not the question.
- **A fortieth or a twentieth of our possible hands is asked about** instead of all. The mean stays, the noise grows; checked in [`../told/fewer_questions`](../told/fewer_questions/README.md).
- **wide-T plays 1,200 hands** instead of 8,000, because he is asked about three bots and costs about a minute a hand. His limit is far off (R+ loses 150 more to him), and the known part of that sum is wider than his own error.
- **Not in it:** BR6 (it can't run on a bot that thinks), somebody who fakes weakness (the council's doors are the old ones; with `doubles=` they aren't, and the cheat of claude/search-road-1 is the only word on it), 50 blinds and uneven stacks, the hole finder.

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

4. One commit (settings, `free.sh`). Then `pieces.py start COMMIT BRANCH BRANCH ..` prints the one text for all machines ([`START.md`](START.md)). Files: `five` with its mend, `small`, `second`, the outside bot, and `four-flopturn` (1.3 GB) on **every** machine if `adviser=` is in it.
5. When all rows are there: `pieces.py collect BRANCH ..`, then `pieces.py read`, once.

## The practice evening (31 December, 10:13 to 11:27 UTC)

One machine as 1/1, through `free.sh`, on the joined engine with the 24 last cards, with `near` in the place of `four-flopturn` (which isn't on this machine), practice seeds, sessions of 20 hands, two a part, pushing to a copy of the repository.

- **All 36 parts were played, packed, pushed, collected and read;** nothing crashed, nothing was missing, and the two parts that are played twice came out the same.
- **The page says "the exam says nothing", as it must on 40 hands a part:** the bot that is bad for certain can't be refused yet.
- **It found three faults, all mended:** `whole_clock` had moved to another crate, so the start would have stopped at the build; it wanted its table named in another way; and it thought on one core. After the mend the clock was run by itself. On 136 moves `next` takes 1.8 seconds on the flop in the middle and 3.8 at most, and the bot with the pieces the same with two in. With three and more in (`many=`) it takes 11.6 seconds on the flop in the middle and 13.6 at most, from seven moves.
- **Not tried:** more than one machine; `four-flopturn` itself; `doubles=`; the exam's words, which are only tried on the day (`pieces.py try`).
