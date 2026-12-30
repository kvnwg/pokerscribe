# The one-blind question

30 December 2026, $0. The first idea of the owner's brainstorm; four helpers came to it by themselves.

## In plain words

Bots that play from a book have a blind spot: they have no page for a bet of one single blind. They take it for the smallest bet that they know, a third of the pot, and fold to it as often as to that. We had the same blind spot and mended it. Now we ask others whether they have it: late in a hand, where our bot would check to one player, it bets one blind instead. If he folds, he is asked again. If he never folds, or raises, he is left alone.

**It is not strength.** A bot that thinks for itself, as the best ones do, has no such hole. What this wins at players with a book stands on a line of its own and is never added to a figure for strength.

## What is built

A word above the whole bot, off unless named: `ask:on:` before any of its names (`ask:on:both:...`, `ask:on:council:...`). Without it nothing changes, because it isn't there; with an empty purse (`ask:purse=0:`) the bot underneath plays move for move as alone (a test). The program is `engine/crates/search/src/ask.rs`, the tests `engine/crates/search/tests/ask.rs`.

**When it asks:** on the turn and the river, one player left against us, seven blinds or more in the pot, nobody has bet, and the whole bot, council and head included, has decided to check. In a smaller pot one blind is a real bet, to a book as to a person. On the flop, and into two players or more, always asking won nothing worth having on the lab file.

**Whom it asks:** for each player it keeps his answers and works out how likely he is to play from a book. It starts from "he is mended": one in five plays from a book. Three things move that:

- **Where he stood.** Whoever reads one blind as a check never folds to it before he has checked himself, so there one single fold says nearly all. A mended file folded 0 times in a hundred there, one with the hole 30 times.
- **His raises.** A mended bot answers as if we had checked, so it bets: 43 raises in a hundred against 18.
- **The others at the table.** People who sit together are often the same program, so what one of them does counts for the rest too, but less (`alike=0.9`).

A question to somebody who hasn't acted yet costs next to nothing, 0.15 blinds, even against a mended bot: he answers it as he would answer our check. So the finding out is done there. After he has checked to us it is dearer (a check would have ended the street, and he may raise), up to three blinds in a big pot on the river. That one is put only to somebody who has been found out.

**When it stops:** when his answers make him look mended; when the questions to him have cost four blinds more than they have won (the purse); and for the rest of the evening once he has raised three times, where every other answer takes half a raise away. How sure it can become has a bound (`top=3`), so it can't be lulled for long.

**What stays as it was:** the bot underneath decides first, with its own dice, and plays on as if it had checked, because its file reads one blind as a check. Whether it asks hangs on what everybody has seen and on its notes, never on its own cards. So the question gives nothing away about them.

## What the lab file says (practice, seeds 1,321,291 to 1,321,294; these are not the answer)

The two lab files are small ones of our own, trained apart. bb/100 more than without the word, ± one standard error. The first column is the plain file with the word, calm and many tables; the second the council with it (today's words), at eight tables, so only roughly.

LABTABLE

**Asking everybody all the time**, split by where he stands (blinds a question, late streets, one player, seven blinds or more): before he has acted it wins 7.7 ± 0.5 bb/100 from a file with the hole and costs 0.7 ± 0.05 at our own; after he has checked it wins 4.4 ± 0.5 and costs 1.8 ± 0.2. The word gets 10.1 of these 12.0 and pays 0.4 of the 2.5.

**Somebody who folds on purpose**, played for real over whole evenings, because there he remembers what we did (`exam/examples/asks.rs`, `exam/src/bait.rs`). What our plain file wins more with the word:

BAITTABLE

Folding on purpose costs him more than he gets back. The dearest for us is the one who raises every question from the start, without folding once.

## The plan (written before the first counted hand)

**What is compared:** our best bot of today to the letter (`five` with its mend, the careful council), with `ask:on:` and without it. Council alone at all tables: it is what remembers, and the head takes seconds for a move. The whole bot with its head sits at a few tables, to see that the word goes with it. Beside it, in the same hands, the plain file with the word: calmer, for the size of things. Each of the two bots plays the whole evening by itself on the same cards (`apart:`), 300 hands, every fork priced by 40 pairs of play-outs.

| Table | Seed | Tables a round |
| --- | --- | --- |
| five of the outside bot | 1,321,261 | 16 |
| the folk's open people (1,317,849; never the sealed ones) | 1,321,262 | 16 |
| five of ours, mended | 1,321,263 | 8 |
| five of `small`, of `second`, of `big-tree` as they are | 1,321,264 to 266 | 8 each |
| `formula`, `learned`, `amateur` (people of 1,316,671, a tuning seed) | 1,321,267 to 269 | 8 each |
| two weak ones among three strangers, kinds and strangers in turn | 1,321,270 | 8 |
| one who folds on purpose among four of ours: three times and then a raise by the pot; three times only with bad hands (they beat under 30 in a hundred), then the least raise; the same, then as he always plays | 1,321,271 | 500 evenings, one of the three in turn, six rounds at most |
| the whole bot with its head, at the outside bot and among ours in turn | 1,321,272, 273 | 1 |

Table numbers start at 1,000, so none was seen in practice. The clock, never a figure, says where the list ends. Expected on four machines in 50 minutes: about four rounds, so ± 0.7 at the outside bot, ± 1.2 at the folk (± 0.3 for the plain file there).

### How it is read

Once, when all machines are done, with `python3 read.py rows/*.tar.xz`, by the whole bot's column. **NO** if one of these fails:

1. it wins at least 5 at five of the outside bot, and that is clearly above 0 (2.5 standard errors);
2. it loses at most 1 at the folk, and at most 1 among five of ours;
3. at `small`, `second` and `big-tree` it doesn't clearly lose anything (2 standard errors);
4. at `formula`, `learned`, `amateur` and the mixed tables it doesn't clearly lose more than 1 (2 standard errors);
5. each of the three who fold on purpose wins at most 1 more from it than from the bot without the word (played with the plain file: at a strong table the council is silent).

A YES makes it worth a question in the next exam, with the whole bot and its head. It adopts nothing.

**What is given up, and what isn't tested:** at our own kind it costs a little for nothing (about 0.4). Heads-up tables, other stacks and empty chairs aren't tried. Somebody who has the program and picks his folds better than the three here isn't either; the bound is his purse of four blinds and what his folds have paid for.

## For the free machines

Four machines with 4 cores and 15 GB of memory, an hour at most. Each needs `five` in its small form with its mend, and as many as there are of the outside bot (it decides, so every machine should have it), `small`, `second` and `big-tree`; whoever is missing is left out and said so.

```
COMMIT=<the commit of the headline> MACHINE=1/4 BRANCH=<the machine's own branch> bash docs/research/runs/council/alone/one_blind/play.sh
bash docs/research/runs/council/alone/one_blind/play.sh look
```
