# The pieces' exam: our best bot with every piece that has passed

**Status, 31 December 2026: STATUSLINE** No counted hand is played, nothing is adopted. $0: 17 free machines.

**Like you're five.** Several of us each built a new part for our bot, and each part was tried by itself. The parts that won go onto one bot. Then the bot with the new parts and our best bot of today sit down in the same chair with the same cards, many thousand times, and we count who has more. The new one has to be clearly better among strong players and must not be worse anywhere else.

## Questions to the manager

1. **Seeds, please:** a block of 40 for the deals (30 are used, 10 held), and two seeds of weak people, one a test.
2. **A fault for the join on claude/fresh-eyes-1:** the engine refuses `adviser=` beside `gear=` ("adviser= isn't for another searcher on the same strategy"). Tried on f99ab5fcf merged with claude/mixed-pots-1 at e1ce9efb2. `Over::in_another_gear` (`engine/crates/search/src/over.rs`) hands the high gear's name with `adviser=` in it to `other()`, and that says no. In my practice engine the high gear keeps the usual one's adviser, as it keeps `crowd`; then the whole bot opens and plays. That is also what claude/mixed-pots-1 has measured to be better (2d3bf0407, 09:24 UTC: on the river the agreed moves stay, also over `step=4`).

## The one line that is still open

In [`settings.json`](settings.json), `"pieces"`: the words with a space between them, in any order. For example:

```
adviser=four-flopturn many=1000/2000 gear=unsure/3/50/blind-river=0.05&step=4 doubles=small
```

| Word | Where the program puts it |
| --- | --- |
| `adviser=NAME` and `adviser-plays=`, `-lead=`, `-least=`, `-streets=`, `-salt=` | into the thinking. NAME is a file of the settings; its path and card groups are filled in |
| `many=`, `more-turn=`, `more-river=` | into the thinking. (The new sizes got a NO at 09:47 UTC on 31 December, so the last two are most likely not needed) |
| `gear=` | in front |
| `doubles=` (the smooth D) | into the council |

Any other word is refused, and so is a path, a word that stands twice, or a sign that would end the word in the bot's name. `pieces.py names` prints both bots.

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

1. **A clear win:** 2.5 errors in test 1 and 2.5 again in test 2 on fresh cards and fresh people, *either* over the four strong tables together *or* over the three weak kinds together.
2. **No loss,** both tests together:

| Line | It refuses if |
| --- | --- |
| The four strong tables together | not better than -0.75, error included (1.96 errors) |
| Any one strong table | two errors or more behind |
| The four kinds of table with weak players (five `formula`, five `amateur`, five `learned`, the mixed tables), each counting alike | not better than -2, error included |
| Any one of those four | 2.5 errors or more behind |
| fcpa6 | he may win 5 more, error included |
| wide-T | he may win 20 more than from R+, error included |

3. **One look,** when every row is there. Before that the page names what is missing and shows no figure.
4. **The exam looks at itself first:** a bot that is bad for certain must be refused; the ruler and the plain chips must agree within 3 errors at three check tables and over all strong, all mixed and all weak tables; the file under a second name must read exactly 0 (at the weak and mixed tables; among strong ones the engine takes no third bot beside the two in one chair); two parts are played on two machines and must be the same digit for digit. If one fails, the exam says nothing.
5. **A pass reads "may become our best bot, on the owner's word".** Only where no second one of ours sits at the table: it is told so.

**What is mine here and new,** if the manager wants it otherwise:

- **Weak players: -2 for the four kinds of table together, not for each.** The told exam asked it of each weak kind. Here a hand costs two to five times as much thinking, and one kind by itself is known to about 1.2 only: an equal bot would fail such a limit by bad luck more often than it passes. So each kind alone is only refused when it is clearly behind.
- **No single strong table two errors behind** (told's exam had no limit for a single stranger; the pieces' own tests have this one).
- **A clear win at the weak tables would do too** (the rule of 23 December has both ways, and the smooth D aims there).

## The ruler

As in the exams before, every move in which the two bots differ is priced by playing on. **`more:NEW than OLD` where the pieces leave the council alone:** both keep the same books, so both sit in one chair, judge the same hands and share each solve. **`apart:NEW than OLD` if the council changes** (`doubles=`): then the books differ, and each plays an evening of its own. The program chooses by the line.

Three things make a figure calmer without moving its mean:

- **24 last cards.** Among players who say their chances, a river of two is played with the dealt last card and 23 others, each counting a 24th (`--last-cards 24`, claude/mixed-pots-1, commit bc16532cb, with its test that the mean stays). On practice cards, five `second`, the same 1,200 hands: a hand was off by 4.98 blinds before and by 0.37 with it.
- **Whole rivers at weak and mixed tables** (`--rivers whole`): 3.49 blinds instead of 4.81 at five `formula`, and no slower.
- **A part of our hands is asked about:** a fortieth among strong players, a twentieth elsewhere.

**The joined engine needs `--last-cards`,** or `pieces.py try` stops at the first strong table.

## How many hands, how long, how likely

<!-- sizes: pieces.py sizes -->
<!-- end of sizes -->

SIZETEXT

## Trade-offs

- **B and not `next` decides at weak tables** (above). Cost: a loss that only planning bots have would be seen in the shown figure alone, and only if it is big.
- **Mixed tables: six kinds of table instead of the told exam's 24.** They are a limit here and not the question.
- **A fortieth or a twentieth of our possible hands is asked about** instead of all. The mean stays, the noise grows; checked in [`../told/fewer_questions`](../told/fewer_questions/README.md).
- **wide-T plays 2,000 hands** instead of 8,000, because he is asked about three bots and costs about a minute a hand. His limit is far off (R+ loses 150 more to him), and the known part of that sum is wider than his own error.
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
