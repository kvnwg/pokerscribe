# A map of strong tables: where does our bot still leave money among strong players?

**Status, 01:10 UTC, 1 January 2027: the map is whole: both strangers' tables, the outside bot's, and five of our own as the ruler. Since 01:05 UTC the third guess has its answer too: before the flop the files' mean wins +2.0 ± 0.2 in the lab (at the end of this page). Open are the tests on the real files ([`big_pots/`](big_pots/README.md), and [`BEFORE.md`](BEFORE.md) for the third guess). (1) The moves that two files agree on carry over, by the rule written beforehand: on fresh hands +5.5 ± 1.1 bb/100 over the thinking bot at both strangers' tables, +4.3 ± 1.3 at the outside bot's. On the real files `four-flopturn` as the second one wins in all but loses at a coarse stranger's table, so it stays off. (2) Several files are better than two: the move with the largest mean lead over four files is +6.8 ± 1.3 at the outside bot's table on 36,000 fresh hands, 4.1 ± 1.1 more than two files that agree, again by a rule written beforehand. It is built, off unless named. (3) One of the files should be a coarse one: at a coarse stranger's table it adds 5.6 ± 0.7 and nowhere does it cost anything; fine files alone lose 5 to 9 there.** Somebody who knows the strangers would win 9.0 ± 0.4 bb/100 more before the flop, **68.5 ± 2.3 in pots of two after it (33 of it on the river)** and 6.6 ± 0.5 with three or more in. **Hardly anything of that can be found without knowing them:** the other stranger's idea loses everywhere (-6.2, -13.5, -2.0), our own file's idea is worth -0.1 ± 0.3, -7.2 ± 2.1 and 0.0 ± 0.6. It loses by its all-ins: without them it is +3.1 ± 1.5 in pots of two and +1.3 ± 0.3 with three or more in. **On the river the form to build first, for a gear that is shut at weak tables, is `blind=0.05&step=4`: +2.35 ± 0.38 over today's river moves, confirmed on fresh hands with +2.09 ± 0.39 (all of it at A's table, nothing lost at B's), where `blind=0.05` alone catches 0.1, `leaning=river` 0.3, both 0.5, and `known=0` loses 1.7. Level with it, and winning at both tables: the moves that two files agree on, all-ins left out, +2.34 ± 0.20.** $0, one container, lab files. No gate, a map: nothing is adopted or dropped by it.

## The three best guesses: what would win most for the least work

**Like you're five.** Somebody who knew the others by heart would win a lot more from them. We can't know them. But we can ask a few files of ours that learned the game in different ways: "what would *you* do here?" Where most of them see the same better move, it is usually really better. That is the only new thing on this whole map that wins at every kind of table. So all three guesses are the same idea in three places, with the same files in memory.

bb/100 over today's bot, lab files, one move at a time, on fresh hands and by rules written beforehand where it doesn't say otherwise:

| | Where | What it won | What a knower would win there | Work that is left |
| --- | --- | ---: | ---: | --- |
| **1** | **Pots of two after the flop: several files, one of them a coarse one** | **+8.9 ± 1.0** at the three tables, +13.8 ± 1.6 at the coarse stranger's | 65 to 83 | The files are made and three sessions are on it. The coarse one has to be in, and the safe form has to reach the flop and the turn |
| **2** | **Three or more in: the same files** | **+1.3 ± 0.2** at the three tables, +1.5 ± 0.1 at the coarse stranger's | 6 to 7 | Built since (`adviser-many=`), off unless named; its test on the real files stands in [`big_pots/`](big_pots/README.md) |
| **3** | **Before the flop: the same files** | **+2.0 ± 0.2** at the three tables, +3.9 ± 0.3 at the coarse stranger's | 9 to 10 | Counted on 8,000,000 fresh hands, one form picked by the rule (at the end of this page). The engine can't ask there yet |

**What to know about the first one.**

- **More than half of it lies before the river:** +2.5 ± 0.3 on the flop, +2.4 ± 0.4 on the turn, +4.0 ± 0.9 on the river. The flop's part is the surest of all (9 errors), and it is the street where nobody has a figure on the real files yet.
- **Without a coarse file it is dangerous.** Fine files alone lose 5 to 9 at the coarse stranger's, whatever card groups they have. On the real files it was the same: the step by the files' mean loses 4.8 ± 0.3 on the river at `small`, and wins 3.0 ± 0.3 and 2.1 ± 0.3 at the other two (`../lean_on_several/`; at `small`'s own table nobody coarse was asked). `coarse` is in the panel and in the manager's test of our own four on the river (`OWN_LEAN.md`), which also plays once without it. **My forecast for both: at `small` the coarse file makes the difference, elsewhere it costs nothing.**
- **The form to take on is probably the leaning, not the step.** An enemy who knows our whole way of playing wins 2.2 ± 0.1 more on the river from lean 0.5 than from today's thinking, 11.2 ± 0.2 more from lean 0.75, and 12.4 from the plain file (claude/search-road-1, 18:57 UTC). Nobody has asked what he wins from the step. I'd expect it to be near the plain file's, since it is one move for sure where the thinking mixes. So the step wins more from players who don't study us, the leaning is safer, and lean 0.5 with the coarse file in it, on all three streets, is my first pick.
- **How much of it is left in a whole evening?** One figure says that the lab's aren't air: at the outside bot's table two files that agree won +2.65 ± 0.91 here, one move at a time, and +2.24 ± 0.41 on the real files in whole evenings.

**What I'd leave alone, though it looked good on this map:**

- **The river form `blind=0.05&step=4`,** my first pick of last night. One move at a time it wins (+1.9 ± 0.5 at the outside bot's), but as the high gear of a whole bot it won only at a table of our own tree and lost 0.8 ± 0.2 at another's (`../two_gears/`, 12:38 UTC). That is the warning for everything in the table above: only whole evenings count in the end.
- **Playing like somebody who knows *another* stranger** (-13.5 ± 2.2), **our own file's idea alone** (-7.2 ± 2.1), **more all-ins:** all three lose.
- **More of the same:** a near relative as the only second voice wins nothing (`near` alone by the mean is no better than the pair, and at the coarse stranger's it loses 8.8 ± 1.9). Four times the practice and more bet sizes were tried by others and won nothing in the whole bot.

## The rulers: how much is left among five of our own file? (21:18 UTC)

A table of five copies of our own lab file is the ruler: nobody there is strange. bb/100 that somebody wins more who knows the chances of the others at the table:

| | Five of our own file | Both strangers' tables | So the strangers' own habits are |
| --- | ---: | ---: | --- |
| Before the flop (1,000,000 hands) | +0.8 ± 0.3 | +9.0 ± 0.4 | nearly all of it |
| After the flop, pots of two, our bot thinks (12,000 hands) | +58.2 ± 2.9 | +68.5 ± 2.3 | a small part of it |
| After the flop, three or more in, the file alone (20,000 hands) | +7.5 ± 0.7 | +6.6 ± 0.5 | none of it that shows |

- **What is left before the flop is about the others, what is left after it is about our own coarse eyes.** The lab file sorts its cards into 60 groups and plays all hands of a group alike; the knower looks at each hand by itself. That wins him 58 even from our own kind.
- **That is why asking files with card groups of their own helps after the flop at every table,** and why nobody should read the 68.5 as "money that strangers give away". The real files have 200 groups, so there is less of it on the real tables.
- It also makes the third guess (before the flop) the least sure one: what a knower wins there, he wins by knowing.

## The question

At a table with five strong strangers our bot makes its moves. Somebody who knows the strangers' files by heart (their chances, not their cards) looks at each of our decisions: which move would have been best, and by how much, if our bot plays on as before? Summed over 100 hands and split by where it is, that is the map.

**It isn't a sum that anybody could win.** Nobody knows a stranger's file, and the best answer to one stranger may lose to the next. The split is what we want.

## Who plays

- **Ours:** the lab file with the tree of our best bot's file (`ours.bps`, 60 card groups, one hour of practice), with its mend for very big raises. After the flop in pots of two, also with our best bot's thinking.
- **Stranger A:** `stranger.bps`, 60 other card groups, the tree before ours, 35 minutes. **Stranger B:** `stranger4.bps`, 40 groups of another kind, again other bet sizes, far less practice. (Made in [`../council/mixed/`](../council/mixed/README.md).)
- No council: among strong players it is shut in nearly every hand.
- Our lab file is much coarser than the real one. So the *size* of each figure is too large for our real bot; which places are large is what carries over, and even that only as a guess.

## How it is counted

The method and most of the program are the other session's (`claude/yardstick-2`, `../three_in/`), so the parts can be added. [`strong_map.rs`](../../../../engine/crates/exam/examples/strong_map.rs):

- Our bot in one seat, five copies of the stranger in the others, 100 big blinds. At a decision of ours the others' hands are drawn as they can be by everything they did (their own strategy's chances), and the rest of the board. Every move of our file's menu is played out on the same draws, our file playing on.
- **The best of several noisy figures looks better than it is.** So the move is picked on one set of draws and paid by another. And it only counts as another move if it is ahead of the bot's own mix of moves by more than one error on the draws that pick it; else the bot's move stands and the gain is nothing.
- **Who picks** (all of them are paid by the strangers who really sit there):
  - `own`: the draws of the very strangers at the table. That is the most somebody could win who knows them. It has their holes in it.
  - `adviser 1`: the other stranger, as if he sat there. What holds here too is no hole of one of them.
  - `adviser 2`: **our own file, as if five of us sat there.** That is what our bot could work out by itself without knowing anybody, if it had the time. (Not in the order; added because it is the nearest to what can really be won.)
- `at most`: the best move paid by the draws that picked it, a little too much, as `own` is a little too little.
- **The ruler:** the same at five copies of our own file, picked and paid by them. What is there isn't a gain: it is how rough the file is.

**Before the flop** the same spots come up again and again. So 1,000,000 hands are played before the flop and every spot is counted (all moves so far, and our two cards but for their suits). Each spot is then judged once, with up to 16,000 play-outs a move, up to 16 times as many for the frequent ones, fewer where the answer is plain. A spot that came up fewer than 200 times is taken by chance, with a chance as large as its share of 200, and then counts for 200.
**After the flop** every decision is judged where it comes up, 4,000 play-outs a move. In pots of two our bot thinks, and beside it stands what the file alone would do; the play-outs go on with the file, because thinking inside of them would take years. So "with thinking" says what is left at this one move, not in the moves after it.

| Row | Table | Seed | Size |
| --- | --- | --- | --- |
| `before-a`, `before-b`, `before-ours` | Stranger A, stranger B, five of ours | 1,321,861 to 863 | 1,000,000 hands |
| `two-a`, `two-b`, `two-ours` | the same: after the flop, pots of two | 1,321,864 to 866 | 12,000 hands, more if there is time |
| `many-a`, `many-b`, `many-ours` | the same: after the flop, three or more in | 1,321,867 to 869 | 20,000 hands |
| `many-a2`, `many-b2` | A, B: three or more in, added at 23:07 | 1,321,867, 868, from hand 20,000 on | 100,000 hands |
| `two-a2`, `two-b2` | A, B: pots of two, added at 23:35 | 1,321,864, 865, from hand 12,000 on | 12,000 hands |
| `two-o`, `river-o`, `many-o` | the outside bot, added at 23:35 | 1,321,872 to 874 | 12,000, 120,000 and 20,000 hands |
| (cards and practice of `near`) | at no table | 1,321,880 and 881 | |
| `river-a`, `river-b` | A, B: only the river in pots of two, the file plays up to it (see "The river") | 1,321,870, 871 | 120,000 hands each, and 120,000 more (`-a2`, `-b2`) if there is time |

Practice that never counts: 1,321,900. Run by [`play.sh`](play.sh), read by [`read.py`](read.py); A and B count the same each. Errors: after the flop by hand; before it from the play-outs and from the chance of the rare spots.

**The splits:** by street, by seat, by what stands before us, by how large it is, by the pot, by how many are still in, and by what the better move is.

**The other session's figure for three or more in** (at most +7.0 ± 0.5 bb/100 on the flop and the turn) is on another lab file, so that part is counted again here with these files; it has the river too.

**A check of the program:** what our file wins at each table by the first decisions' figures has to be what it wins when the hands are simply played. Read so far with [check.py](check.py) (big blinds a hand of the kind counted, what the played hands won less the figure; this line had it the wrong way round until 20:03 UTC on 31 December):

| Row | Difference |
| --- | ---: |
| `before-a`, `before-b` | +0.015 ± 0.017, +0.028 ± 0.017 |
| `river-a`, `river-b` | +0.03 ± 0.22, -0.02 ± 0.24 |
| `many-a`, `many-b` | +0.77 ± 0.45, **-2.25 ± 1.06** |
| `many-a2`, `many-b2` (fresh, 5,572 and 2,449 hands) | +0.40 ± 0.23, +0.31 ± 0.49 |

Five of the six are within two errors. `many-b` is 2.1 errors off on only 514 hands; it was asked again with the fresh rows `many-a2` and `many-b2` (19:47 UTC, 31 December): both within two errors, so that was luck and the figures for three or more in stand.

**At the end:** three guesses at what would win most for the least work, each with the figure behind it, after a look at what was tried before (`waiting.json`, `KNOWLEDGE.md`).

## Before the flop, first figures (20:02 UTC, 1,000,000 hands counted a table)

bb/100 more than our file's own moves, strangers A and B the same weight.

| | Decisions in 100 hands | `own`: knows the strangers at the table | `adviser 1`: the other stranger's idea | `adviser 2`: our own file's idea |
| --- | ---: | ---: | ---: | ---: |
| **All** | 104 | **+9.0 ± 0.4** | **-6.2 ± 0.7** | **-0.1 ± 0.3** |
| at A's table, at B's | 105, 103 | +7.5 ± 0.7, +10.5 ± 0.5 | -8.9 ± 1.2, -3.5 ± 0.9 | +0.9 ± 0.3, -1.0 ± 0.6 |
| Nobody has raised yet | 60 | +2.6 ± 0.1 | -2.7 ± 0.1 | -0.1 ± 0.0 |
| Facing a raise | 37 | +4.7 ± 0.3 | -1.9 ± 0.4 | -0.5 ± 0.1 |
| Facing a second raise | 5.4 | +1.0 ± 0.2 | -1.2 ± 0.3 | +0.1 ± 0.1 |
| Facing a third or later | 0.6 | +0.8 ± 0.3 | -0.4 ± 0.6 | +0.5 ± 0.3 |

By seat the knower finds 1.1 to 1.8 everywhere, most in the big blind; there is no single leaking seat.

| The move that the adviser picks | `own` | `adviser 1` | `adviser 2` |
| --- | ---: | ---: | ---: |
| A re-raise (the second raise) | +4.2 ± 0.3 | -1.3 ± 0.3 | -0.5 ± 0.1 |
| A limp or a call | +2.8 ± 0.1 | -1.7 ± 0.1 | +0.4 ± 0.1 |
| A fold or a check | +0.8 ± 0.2 | -0.3 ± 0.5 | +0.4 ± 0.2 |
| A third raise or later | +0.6 ± 0.1 | -0.9 ± 0.2 | 0.0 ± 0.1 |
| Another first raise | +0.4 ± 0.0 | -1.0 ± 0.1 | 0.0 ± 0.0 |
| All in | +0.3 ± 0.2 | -1.1 ± 0.3 | -0.3 ± 0.1 |

- **The ruler (20:13 UTC): five of ours leave our file +0.8 ± 0.3 before the flop** (at most +2.8): +0.0 where nobody has raised, +0.1 ± 0.1 facing a raise, +0.4 ± 0.2 and +0.3 ± 0.2 facing a second and a third. So against itself the lab file is nearly smooth there, and the +9.0 at the strangers' tables is what is special about them.
- **The one thing that both strangers' ideas share is a bigger re-raise** (instead of a smaller one: `own` +2.4, `adviser 1` +1.9; at A's table alone 3.6 and 3.0), and that is a hole in how they read sizes. At A's table 4.7 of the knower's gain come from re-raises of 5.5 to 8 times the raise, and A's tree only has 3 times and all in; at B's it is mostly plain re-raises of 3 times (+2.4), and there nobody else agrees (+0.1 and -0.3). Our own file's idea has only +0.2 of the bigger re-raise.
- So far: before the flop our file has no plain mistake that shows without knowing the strangers.

## After the flop, pots of two (23:07 UTC, 12,000 hands at each stranger's table, the thinking on)

bb/100 more than our bot's own moves, one decision at a time. A and B the same weight.

| With the thinking on | Decisions in 100 hands | `own`: knows the strangers | `adviser 1`: the other stranger's idea | `adviser 2`: our own file's idea | `adviser 2` at A's, at B's |
| --- | ---: | ---: | ---: | ---: | ---: |
| **All** | 45 | **+68.5 ± 2.3** | **-13.5 ± 2.2** | **-7.2 ± 2.1** | +5.1 ± 2.4, **-19.4 ± 3.5** |
| Flop | 21 | +13.7 ± 0.6 | -2.2 ± 0.7 | -3.7 ± 0.7 | -0.9 ± 0.9, -6.5 ± 1.0 |
| Turn | 14 | +21.7 ± 1.0 | -6.2 ± 1.1 | -4.5 ± 1.1 | -0.7 ± 1.2, -8.3 ± 1.9 |
| River | 10 | +33.0 ± 1.6 | -5.2 ± 1.6 | +1.0 ± 1.6 | +6.7 ± 1.8, -4.6 ± 2.5 |
| Nothing before us | 31 | +38.3 ± 1.3 | -9.0 ± 1.4 | -6.4 ± 1.3 | +0.1 ± 1.5, -12.8 ± 2.1 |
| Facing a bet | 13 | +26.5 ± 1.5 | -4.6 ± 1.5 | -1.4 ± 1.5 | +4.1 ± 1.6, -6.9 ± 2.5 |
| Facing a raise | 1.4 | +3.5 ± 0.5 | -0.1 ± 0.5 | +0.4 ± 0.5 | +1.0 ± 0.7, -0.2 ± 0.6 |

| Where the adviser picks | `own` | `adviser 1` | `adviser 2` | `adviser 2` at A's, at B's |
| --- | ---: | ---: | ---: | ---: |
| all in | +24.7 ± 1.3 | -12.7 ± 1.5 | -10.3 ± 1.5 | -1.0 ± 1.6, **-19.6 ± 2.4** |
| any other move | +43.7 ± 1.7 | -0.8 ± 1.6 | +3.1 ± 1.5 | +6.1 ± 1.7, +0.2 ± 2.5 |

- **A correction of 21:12.** With A's table alone our own file's idea looked worth +5 (+6.7 on the river). At B's table it loses 19. So "something is left that our bot could work out without knowing anybody" was a hint from one table, and it doesn't hold in this plain form.
- **What loses is the all-in.** Our file folds to an all-in more often than stranger B does, so an adviser that believes everybody plays like us goes all in too often: all of the loss at B's table is that one move. The other moves are +3.1 ± 1.5, and most of it is A's table.
- **The knower's 68 is a figure of lab files.** He has the stranger's whole file and sees at every board which hands it plays wrongly. Neither idea of him carries over to the next stranger.
- **The thinking is worth +5.3 ± 1.0 at A's table and +6.0 ± 1.3 at B's** (the same draws, its moves against the file's: flop +0.8 ± 0.2, turn +2.9 ± 0.5, river +2.0 ± 0.6; [`think.py`](think.py)). At both tables, on every street: this carries over, the advisers don't.
- By seat the knower finds most in the blinds (big blind +19.6, small blind +13.6, the others 7 to 10), by the pot most in the big ones (40 big blinds and more: +24.0 from 4 decisions in 100 hands). Neither adviser finds anything in any seat or pot size: all their figures lie between -5.0 and +1.8.

## After the flop with three or more in (23:07 UTC, 20,000 hands at each table, the file alone)

| | Decisions in 100 hands | `own` | `adviser 1` | `adviser 2` | `at most` |
| --- | ---: | ---: | ---: | ---: | ---: |
| **All** | 8.0 | **+6.6 ± 0.5** | -2.0 ± 0.7 | **0.0 ± 0.6** | +6.8 |
| at A's table, at B's | 10.9, 5.1 | +7.7 ± 0.8, +5.5 ± 0.7 | -0.5 ± 0.8, -3.6 ± 1.1 | +2.0 ± 0.7, -2.0 ± 0.9 | +8.0, +5.6 |
| Flop | 5.4 | +2.7 ± 0.2 | -0.8 ± 0.3 | -0.6 ± 0.3 | +2.8 |
| Turn | 1.9 | +2.1 ± 0.3 | -0.6 ± 0.3 | +0.6 ± 0.3 | +2.1 |
| River | 0.7 | +1.9 ± 0.4 | -0.7 ± 0.5 | 0.0 ± 0.4 | +1.9 |
| *`adviser 2`, all in; any other move* | | | | -1.2 ± 0.5; +1.3 ± 0.3 | |

- **The knower's +6.6 is a tenth of what he finds in pots of two (68.5),** because these pots are rare among strong players. The other session's figure on another lab file, at most +7.0 ± 0.5 on the flop and the turn, stands beside +4.9 here.
- One decision here is worth 0.8 big blinds to the knower, one in a pot of two 1.5. So three-handed pots aren't played worse either.
- The same picture: our own file's idea wins with its other moves (+1.3 ± 0.3) and gives it back with its all-ins.

## The river: which other way of thinking catches what is left? (written 21:29 UTC, before any of it was counted)

The manager's question. At the same river decisions in pots of two, on the same draws, paid by the strangers who sit there: what are the moves of other thinkers worth against today's?

**The unit, here and everywhere on this page: bb/100 over all hands, one decision at a time.** It isn't added up over a hand, and it isn't what a match would show.

| Form | On the river | Known so far |
| --- | --- | --- |
| today | `blind=0.2&known=0.01`, thinking on the river only | |
| a | `blind=0.05&known=0.01` | +0.20 ± 0.09 and +0.26 ± 0.06 at the outside bot, loses at one weak kind |
| b | `leaning=river`, that is `blind=0.2&anchor=4&floor=0.0001` | +0.31 ± 0.09 at the outside bot, loses at weak tables |
| c | both: `blind=0.05&anchor=4&floor=0.0001` | |
| d | `known=0` in the place of 0.01, that is `blind=0.2` without the rule against rare moves | |
| e1 | our own file's idea of his hands and nothing else: `blind=0`, no rule against rare moves | |
| e2 | no thinking at all: the best move if five of ours sat there (`adviser 2`, 4,000 play-outs), today's move where it isn't ahead by one error | +6.7 ± 1.8 at A's table |
| the file | no thinking, the file's own move | |
| *added at 21:40, after the first set at A's table, before the fresh hands:* | | |
| e3 | fold or call by our file's idea of who bets like that; raises stay as today's | |
| s4, s16 | the soft form of e2, "A. Step" of `../anchored/`: `blind=0.2&step=4`, `&step=16` | at the outside bot +2.39 ± 0.35 and +1.29 ± 0.19 over the file, where the search of that day won +0.83 and `leaning=river` +1.94; **loses 4.94 and 0.99 at amateurs** |
| s4a | `blind=0.05&step=4` | |
| *added at 23:05, after the map of B's table, before any fresh river hand of B's table was read:* | | |
| e4 | e2, but all in only where today's thinker goes all in as well | at B's table our file's idea loses, and by its all-ins |
| e5 | the move that two files' ideas (ours and the other stranger's) both put ahead of today's, by the smaller of the two leads | |

- **Two sets of hands.** First the river decisions of `two-a` and `two-b` once more (the hands where e2's +6.7 was found, so that figure is flattered). Then fresh hands, `river-a` and `river-b`, where the file plays up to the river: no thinking there, so many more hands. **What counts is the fresh set**, A and B the same; the first set stands beside it.
- **How it is read:** each form's moves against today's, split into facing a bet and nothing to call. Errors by hand. Thirteen forms are compared, so the best of them looks a little better than it is; "ahead" is 2.5 errors at the two tables together, and no loss of more than one error at either.
- All forms think on the river only (`streets=river`), so that they differ in one word. The whole bot, which has also thought on the flop and the turn, answers a little differently on the river; on the first set it stands beside them.
- **What it can't say:** nothing about weak tables, where a, b lost before; nothing about somebody who answers us (e2 would be easy to read: it never mixes); and it is a coarse lab file.

### The first set, A's table only (21:39 UTC; the same hands as before, so e2 is flattered)

| Against today's river moves | All | Facing a bet | Nothing to call |
| --- | ---: | ---: | ---: |
| a: `blind=0.05` | +0.13 ± 0.23 | +0.14 ± 0.18 | 0.00 ± 0.14 |
| b: `leaning=river` | +0.26 ± 0.77 | +0.08 ± 0.65 | +0.18 ± 0.43 |
| c: both | +0.42 ± 0.78 | +0.13 ± 0.66 | +0.29 ± 0.44 |
| d: `known=0` | +0.05 ± 0.66 | +0.59 ± 0.58 | -0.54 ± 0.31 |
| e1: `blind=0`, `known=0` | +0.23 ± 0.76 | +0.81 ± 0.65 | -0.58 ± 0.41 |
| **e2: our file's idea, no thinking** | **+6.27 ± 1.77** | +3.39 ± 1.39 | +2.89 ± 1.09 |
| the file | -2.21 ± 0.89 | -1.95 ± 0.72 | -0.27 ± 0.53 |
| the whole bot of today | -0.43 ± 0.60 | -0.51 ± 0.43 | +0.08 ± 0.41 |

- **None of the four forms catches the 6 there: together at most about 0.4 of it.** Nor does e1, which believes our file about his hands completely. So what is left isn't about his cards.
- **What e2 has and the thinkers don't: it believes that he bets and answers as our file does.** The thinkers work out how somebody would bet who makes no mistakes. The strangers are files like ours, made by the same program and rough in the same way, so our file foretells their mistakes. How much of that holds among strangers of another make, only the outside bot can say: there the soft form won 2.39, against 1.94 for `leaning=river`.

### The fresh hands, both tables (23:27 UTC, 120,000 hands each; this is what counts)

10.1 river decisions in 100 hands, 3.1 of them facing a bet. bb/100 more than today's river moves:

| Form | Both tables | Facing a bet | Nothing to call | At A's table | At B's table | By the rule |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| a: `blind=0.05` | +0.12 ± 0.07 | +0.14 ± 0.06 | -0.02 ± 0.04 | +0.22 ± 0.11 | +0.01 ± 0.09 | not ahead |
| b: `leaning=river` | +0.24 ± 0.20 | +0.31 ± 0.17 | -0.07 ± 0.10 | +0.65 ± 0.26 | -0.17 ± 0.30 | not ahead |
| c: both | +0.45 ± 0.21 | +0.48 ± 0.18 | -0.03 ± 0.10 | +0.99 ± 0.28 | -0.09 ± 0.31 | not ahead (2.1 errors) |
| d: `known=0` | **-1.70 ± 0.21** | -1.08 ± 0.19 | -0.62 ± 0.10 | -0.91 ± 0.29 | -2.49 ± 0.31 | loses at both |
| e1: `blind=0`, `known=0` | -1.56 ± 0.24 | -0.94 ± 0.21 | -0.62 ± 0.11 | -0.54 ± 0.34 | -2.58 ± 0.34 | loses |
| e2: the best move against our own file | -0.75 ± 0.59 | -0.29 ± 0.48 | -0.46 ± 0.31 | +6.09 ± 0.78 | **-7.58 ± 0.88** | loses at B's |
| e3: fold or call by our file's idea | +1.06 ± 0.38 | +1.06 ± 0.38 | 0 | +2.70 ± 0.53 | -0.58 ± 0.56 | loses at B's by just over one error |
| e4: e2 without its all-ins | +1.17 ± 0.50 | +0.24 ± 0.43 | +0.92 ± 0.23 | +5.08 ± 0.69 | -2.74 ± 0.72 | loses at B's |
| **e5: both files' ideas** | **+2.87 ± 0.43** | +1.29 ± 0.35 | +1.58 ± 0.23 | +6.38 ± 0.53 | -0.64 ± 0.68 | **ahead**, just |
| **s4: `step=4`** | **+1.98 ± 0.39** | +1.16 ± 0.35 | +0.81 ± 0.17 | +4.15 ± 0.53 | -0.19 ± 0.58 | **ahead** |
| **s4a: `step=4` with `blind=0.05`** | **+2.35 ± 0.38** | +1.50 ± 0.34 | +0.85 ± 0.17 | +4.67 ± 0.53 | +0.03 ± 0.56 | **ahead** |
| s16: `step=16` | -0.35 ± 0.26 | +0.04 ± 0.22 | -0.38 ± 0.14 | +0.23 ± 0.36 | -0.92 ± 0.38 | not ahead |
| the file | -2.55 ± 0.24 | -1.80 ± 0.20 | -0.75 ± 0.14 | -2.83 ± 0.34 | -2.27 ± 0.35 | |

- **Which one to build first: s4a, `blind=0.05&step=4` on the river, for the high gear.** It is the only form that wins clearly at one table and loses nothing at the other. On the same hands it wins 1.90 ± 0.33 more than c and 2.11 ± 0.33 more than b, and 0.37 ± 0.15 more than `step=4` with today's doubt.
- **All of its gain comes from A's table**, the stranger that is most like our file (60 card groups too, more practice). At B's it is worth nothing (0.03 ± 0.56). So the honest hope among strangers of another make is between 0 and 4.7, not 2.35 for sure; and one decision at a time, on a coarse lab file.
- `blind=0.05` and `leaning=river` alone, the two old finds, catch 0.1 and 0.2 here: small and not ahead, also not in the wrong direction.
- **Don't take `known=0`:** the rule against moves that the file hardly ever makes is worth 1.70 ± 0.21 on the river, at both tables. That is news in the other direction: it is one of the best small parts of today's bot.
- e2's +6 at A's table held up on fresh hands (+6.09 ± 0.78), and at B's it loses as much. Believing blindly that everybody plays like us is no good; a small step, or a second file that has to agree, is.
- `step=` can't stand beside `known=0.01`, so s4 and s4a play without that rule. Their own guard is the floor (1%: a rare move counts as played that often). A lower floor may add some of the 1.70 back: that is tried next.
- **Weak tables aren't measured here.** `step=4` alone lost 4.94 at amateurs. It is only for a gear that is shut there.

### A second fresh set, to confirm (rule written at 23:30 UTC, before any of it was played)

The best of thirteen forms looks better than it is, so 120,000 more hands at each table (`river-a2`, `river-b2`): b, c, s4, s4a, e5 once more, e6 of the next section, and one new form, **s4f: `blind=0.05&step=4&floor=0.0001`** (a move that the file never makes is as dear as in `leaning=river`). The bar is the same: 2.5 errors over today's at both tables together and no loss of more than one error at either. s4f takes s4a's place as the one to build first only if it is also ahead of s4a by 2.5 errors on the same hands; else s4a stays.

**READ, 00:16 UTC, 31 December: s4a is confirmed, and it stays the one to build first.** bb/100 more than today's river moves:

| Form | The second set, both tables | At A's | At B's | Both sets, 480,000 hands |
| --- | ---: | ---: | ---: | ---: |
| b: `leaning=river` | +0.34 ± 0.21 | +0.60 ± 0.29 | +0.07 ± 0.30 | +0.29 ± 0.14 |
| c: with `blind=0.05` too | +0.58 ± 0.21 | +0.77 ± 0.30 | +0.40 ± 0.31 | +0.52 ± 0.15 |
| s4: `step=4` | +1.72 ± 0.40 | +3.05 ± 0.54 | +0.40 ± 0.59 | +1.85 ± 0.28 |
| **s4a: `blind=0.05&step=4`** | **+2.09 ± 0.39** | +3.43 ± 0.53 | +0.76 ± 0.58 | **+2.22 ± 0.28** |
| s4f: s4a with `floor=0.0001` | +2.32 ± 0.36 | +3.19 ± 0.48 | +1.45 ± 0.54 | (this set only) |
| e2: the best move against our own file | -0.29 ± 0.58 | +4.93 ± 0.75 | -5.50 ± 0.90 | -0.52 ± 0.41 |
| e5: both files' ideas | +3.08 ± 0.43 | +6.21 ± 0.49 | -0.05 ± 0.70 | +2.98 ± 0.30 |
| **e6: two files agree, no all-in** (next section) | **+2.27 ± 0.28** | +2.93 ± 0.35 | +1.61 ± 0.43 | **+2.34 ± 0.20** |

- s4a is ahead by 5 errors again and loses at neither table. s4f is ahead of it by 0.23 ± 0.12 on the same hands, 1.9 errors where 2.5 were asked, so by the rule it doesn't take its place. It is the only soft form that wins at B's table (2.7 errors), so it is worth a second look if somebody has hands to spare.
- c passes the bar in this set (2.8 errors) and over both sets (3.5), but it is a quarter of s4a.
- **e6 wins at both tables in both sets** (B's: 1.28 ± 0.42 and 1.61 ± 0.43). s4a and e6 are level (e6 +0.18 ± 0.35).


## Where two files agree (23:35 UTC; found after the fact, so it needs fresh hands)

At each table of the map two files advise that don't sit there: the other stranger's and our own. Each alone loses at B's table. **What do the moves win that both pick, each ahead of our bot's own by more than one error, all-ins left out?** An all-in is what both advisers get wrong at B's. bb/100 over all hands, one decision at a time:

| Over | Both tables | At A's table | At B's table |
| --- | ---: | ---: | ---: |
| **The thinking bot, pots of two after the flop** | **+5.0 ± 0.9** | +5.8 ± 1.0 | +4.2 ± 1.5 |
| flop | +1.4 ± 0.3 | +1.7 ± 0.5 | +1.1 ± 0.4 |
| turn | +1.9 ± 0.5 | +1.6 ± 0.4 | +2.3 ± 0.9 |
| river | +1.7 ± 0.6 | +2.5 ± 0.7 | +0.9 ± 1.0 |
| *the same with the all-ins* | *+3.2 ± 1.2* | *+8.2 ± 1.3* | *-1.7 ± 2.1* |
| **The file alone, three or more in** | **+1.1 ± 0.2** | +1.5 ± 0.4 | +0.7 ± 0.3 |
| The file alone, before the flop | +0.8 ± 0.3 | +0.8 ± 0.2 | +0.7 ± 0.5 |
| **Fresh for this form: `river-a`, `river-b`** (its name there is e6) | **+2.40 ± 0.29** | +3.52 ± 0.39 | +1.28 ± 0.42 |

- **This is the first thing on the map that wins at both strangers' tables, on every street, and that our bot could do without knowing anybody:** it needs a second file of ours with other card groups, and we have some lying idle.
- The form was made up at 23:32 after a look at the first three blocks of rows. The river's 240,000 hands weren't looked at for it before it was fixed, and there it holds (8 errors at both together, 3 at B's alone).
- **What it isn't yet:** the files are rough lab files, trained alike, and B and A are relatives of ours. It plays one move where the file mixes, so somebody who holds both files could read it. Nothing about weak tables.

**The rule for fresh hands, written before any of them is played.** Rows `two-a2`, `two-b2`: 12,000 more hands each, with the thinking on. And a stranger who is no relative: **the outside bot's smallest file** (`../outside_bot/`, its own trainer, 200 card groups, 28 GB, read by our reader) in five seats, rows `two-o`, `river-o`, `many-o`, seeds 1,321,872 to 874, the same sizes as at A's and B's. Its two advisers are ours and stranger A's file; stranger B's is asked beside them.

- *It carries over* if it is ahead of the thinking bot by 2.5 errors at `two-a2` and `two-b2` together, **and** by 2.5 errors at the outside bot's table.
- *A finding of lab files only* if the first holds and the second doesn't. *Luck* if the first doesn't.
- **The form that our real bot could have, added at 23:51, before any fresh hand was read (asked for by the manager).** Its second adviser may be no file that sits in the exam, for that would be knowing the opponent. What is left are `four-flopturn` (the tree of `five`, finer card groups, more practice) and `big-tree` (an older tree, the same groups): both nearer to `five` than A and B are to our lab file. So **`near`**: a third lab file, with our lab file's own tree, 60 other card groups (seed 1,321,880), an hour of practice (seed 1,321,881), at no table. The form: `near` and ours pick the same move, each ahead by more than one error, no all-in. It is judged at the same decisions and on the same draws. **It is worth building only if** it is ahead of the thinking bot by 2.5 errors at `two-a2` and `two-b2` together **and** not behind at the outside bot's table (no loss of more than one error). A near relative makes the same mistakes as we do, so I expect less of it than of the +5.0.
- **What it costs in play** is measured too: the seconds of one core that two advisers need for a decision, by street, on a quiet machine, with 4,000 play-outs a move and with 1,000.
- At `river-o` the forms of the second set are read by the same bar as before, and that table alone says which one a gear should have among strangers of another make.

### The outside bot's table (READ, 03:27 UTC, 31 December: 12,000 hands with the thinking on, and 120,000 for the river)

Five copies of the outside bot's smallest file, no relative of ours. bb/100 over our bot's own moves, all-ins left out, one decision at a time:

| Two files that agree | All | Flop | Turn | River | With the all-ins | Decisions in 100 hands |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Stranger A's and ours** (the rule's pair) | **+4.33 ± 1.27** | +1.10 ± 0.30 | +1.37 ± 0.56 | +1.86 ± 1.07 | +4.35 ± 1.69 | 9.2 |
| Stranger B's and ours (asked beside) | +3.03 ± 1.43 | +1.00 ± 0.28 | +0.89 ± 0.54 | +1.13 ± 1.28 | +3.40 ± 1.55 | 8.5 |
| **`near` and ours** (what our real bot could have) | **+3.96 ± 1.24** | +0.64 ± 0.32 | +0.72 ± 0.51 | +2.60 ± 1.09 | +3.20 ± 1.69 | 10.3 |

- **The rule's second half holds** for the first pair (3.4 errors, 2.5 asked), and `near`, which only had to be not behind, is ahead by 3.2 errors. I had expected less of a near relative; here it is as good as the stranger's file.
- **The first half is half read:** `two-a2` alone gives +7.46 ± 1.39 for B's file and ours. It counts together with `two-b2`, which is being played.
- One adviser alone loses here as well: A's idea -4.8 ± 2.9, B's -6.8 ± 2.7, ours -7.1 ± 3.0. The agreement is what wins, not the second file. Somebody who knows the outside bot by heart would win 79.0 ± 3.6 more.
- Thinking is worth +3.6 ± 1.2 over the file here (+5.3 and +6.0 at the strangers').

**The river's forms at the same table** (120,000 other hands; over today's river moves, which are themselves 1.70 ± 0.35 better than the file):

| Form | All | Facing a bet | Nothing to call |
| --- | ---: | ---: | ---: |
| **s4a: `blind=0.05&step=4`** | **+1.92 ± 0.51** | +1.69 ± 0.45 | +0.24 ± 0.22 |
| s4f: the same with `floor=0.0001` | +1.84 ± 0.47 | +1.53 ± 0.43 | +0.32 ± 0.20 |
| s4: `step=4` | +1.63 ± 0.50 | +1.44 ± 0.45 | +0.19 ± 0.22 |
| c: `leaning=river` with `blind=0.05` | +0.57 ± 0.29 | +0.50 ± 0.26 | +0.07 ± 0.14 |
| b: `leaning=river` | +0.24 ± 0.29 | +0.23 ± 0.25 | +0.01 ± 0.14 |
| **e6: two files agree (A's and ours), no all-in** | **+2.65 ± 0.42** | +1.93 ± 0.39 | +0.72 ± 0.16 |
| e5: the best by the smaller of both files' leads | +4.22 ± 0.60 | +3.12 ± 0.49 | +1.10 ± 0.32 |

- **`blind=0.05&step=4` holds at a third table, of another make** (3.8 errors). The lower floor adds nothing here (-0.08), so the question of the floor is closed: leave it as it is.

### The fresh hands at both strangers' tables, and the verdict (READ, 04:32 UTC: 12,000 new hands at each, the thinking on)

The other stranger's file and ours agree, no all-ins, bb/100 over the thinking bot:

| | Both tables | At A's table (`two-a2`) | At B's table (`two-b2`) |
| --- | ---: | ---: | ---: |
| **All** | **+5.54 ± 1.12** | +7.46 ± 1.39 | +3.62 ± 1.76 |
| flop | +0.98 ± 0.21 | +1.08 ± 0.27 | +0.88 ± 0.32 |
| turn | +2.17 ± 0.41 | +2.39 ± 0.50 | +1.94 ± 0.65 |
| river | +2.39 ± 0.98 | +3.98 ± 1.16 | +0.79 ± 1.58 |

- **By the rule written before any of them was played: it carries over.** 4.9 errors at both strangers' together, 3.4 at the outside bot's (2.5 asked of each). The first hands, on which the form was found, gave +5.0 ± 0.9: nothing was lost on new ones.
- At B's table alone it is 2.1 errors, as before the thinner of the two.
- One adviser alone loses on these hands too: the other stranger's -9.8 ± 2.3, ours -6.1 ± 2.2.

**`near` and ours, the form that our real bot could have (READ, 04:47 UTC, the same decisions):**

| | Both tables | At A's table | At B's table | *The outside bot's, read before* |
| --- | ---: | ---: | ---: | ---: |
| **All** | **+6.24 ± 1.22** | +10.90 ± 1.55 | +1.58 ± 1.89 | *+3.96 ± 1.24* |
| flop | +1.43 ± 0.24 | +1.73 ± 0.29 | +1.13 ± 0.38 | *+0.64 ± 0.32* |
| turn | +1.99 ± 0.44 | +3.25 ± 0.62 | +0.72 ± 0.61 | *+0.72 ± 0.51* |
| river | +2.82 ± 1.08 | +5.92 ± 1.35 | -0.27 ± 1.70 | *+2.60 ± 1.09* |

- **By the rule it is worth building:** 5.1 errors ahead at both strangers' together, and not behind at the outside bot's (ahead by 3.2 errors).
- **It is uneven:** most of it comes from A's table, and at B's alone nothing is shown (+1.6 ± 1.9). Nowhere is it behind. All three tables alike: +5.48 ± 0.91.

### Three things to settle before it is built (written 03:43 UTC, before any of it was looked at)

The manager wants the engine's word built while `two-b2` plays; the verdict still waits for those hands, and if they say "luck" the code goes. Read on `near` and ours, the form that our real bot could have, at the outside bot's table and at both strangers' second sets, the three tables the same weight, on the same decisions and draws. "Behind" is paired, form less form.

1. **The brake.** Our best bot never makes a move that its file makes less than once in 100 with that hand (`known=0.01`). The same for the agreed move: if the file's chance of it is under 0.01, today's move stands. **The word gets the brake unless the form without it is ahead of the form with it by 2.5 errors:** such a move is what a watcher would notice first, and after it the thinker no longer knows its own hand.
2. **1,000 play-outs a move instead of 4,000.** The first 1,000 of the same draws pick, the same draws as before pay. **1,000 only if it is behind by less than one error;** else 4,000. Speed alone decides nothing.
3. **On the river, over `blind=0.05&step=4` instead of today's.** The agreed move has to be ahead of that form's own mix by more than one error. Both strangers' `river-*2` and `river-o`, 120,000 hands each. **The agreement stays on the river of a gear with that form if it is ahead of the form alone by 2.5 errors;** else it rests there.

**What came out.**

**1. The brake goes (READ, 04:47 UTC).** Three tables alike, `near` and ours, bb/100 over today's moves:

| | All three | The outside bot's | A's | B's |
| --- | ---: | ---: | ---: | ---: |
| without the brake | +5.48 ± 0.91 | +3.96 ± 1.24 | +10.90 ± 1.55 | +1.58 ± 1.89 |
| with it (never what our file makes less than once in 100) | +3.56 ± 0.66 | +3.43 ± 0.98 | +6.26 ± 1.13 | +0.99 ± 1.32 |
| **without less with** | **+1.92 ± 0.61** | +0.53 ± 0.76 | +4.64 ± 1.00 | +0.58 ± 1.34 |

3.1 errors, 2.5 asked: the word goes without it (`adviser-least=0`; `0.01` brings it back). Nearly all of the difference is at A's table. So a third of the gain comes from moves that our file as good as never makes, and those are the ones a watcher would notice first. The clever enemy's measurement below should therefore ask both forms.

**2. 1,000 play-outs a move are enough (READ, 05:07 UTC).** The same decisions, the first 1,000 of the same draws:

| | All three | The outside bot's | A's | B's |
| --- | ---: | ---: | ---: | ---: |
| 4,000 | +5.48 ± 0.91 | +3.96 ± 1.24 | +10.90 ± 1.55 | +1.58 ± 1.89 |
| 1,000 | +5.57 ± 0.86 | +4.24 ± 1.21 | +10.59 ± 1.52 | +1.87 ± 1.71 |
| **4,000 less 1,000** | **-0.09 ± 0.32** | -0.28 ± 0.45 | +0.31 ± 0.30 | -0.29 ± 0.78 |

They aren't behind at all, so by the rule the word takes 1,000.

**3. On the river the agreement stays, also over the better river form (READ, 09:24 UTC).** 120,000 hands at each table, `near` and ours, no brake, the river alone, bb/100 over today's moves:

| | All three | The outside bot's | A's | B's |
| --- | ---: | ---: | ---: | ---: |
| `blind=0.05&step=4` alone | +2.04 ± 0.31 | +1.92 ± 0.51 | +3.43 ± 0.53 | +0.76 ± 0.58 |
| agreed moves over today's river | +2.84 ± 0.25 | +2.36 ± 0.43 | +4.09 ± 0.43 | +2.06 ± 0.45 |
| **agreed moves over that form** | **+3.34 ± 0.34** | +3.04 ± 0.57 | +5.28 ± 0.58 | +1.68 ± 0.62 |
| **the last less the first** | **+1.30 ± 0.13** | +1.12 ± 0.24 | +1.86 ± 0.21 | +0.92 ± 0.23 |

10 errors where 2.5 were asked, and at every table. They catch partly the same mistakes (2.04 and 2.84 would add up to 4.9; together it is 3.3), so a gear with both gets about 0.5 more on the river than the agreement alone. At 120,000 hands this is also the sharpest figure there is for the agreement itself: on the river alone it is ahead at each of the three tables by 4.6 errors or more, B's too.

### The word in the engine (built 03:45 to 04:12 UTC, off unless it is named; the verdict on it still waits)

`over:adviser=FILE?tables=CARDS&...` (behind `both:COUNCIL|` as well). `agree=`, which the manager proposed, is already a word of the council's. The code: `engine/crates/search/src/adviser.rs`, and a few lines of `over.rs`.

- **What it does.** Wherever the thinking works out a move by itself (pots of two, flop to river), our own file and the named one each play every move of the menu out 1,000 times on the same draws: the other's hand by that file's chances after the hand so far, he on by that file, we on by ours. If both pick the same move, each ahead of the thinker's own mix by more than one error, and it isn't an all-in, it is played. Everything else stays the thinker's.
- **Its numbers:** `adviser-plays=1000` (play-outs a move; 4,000 until point 2 above was read), `adviser-lead=1` (the lead, in errors), `adviser-least=0` (`0.01` is the brake: never a move that our file makes less than once in 100 with that hand; point 1 above took it away), `adviser-streets=` (all three), `adviser-cores=1`, `adviser-salt=1`.
- **The same question, the same answer.** The draws come from the hand so far, our two cards and the salt, and are cut into pieces of 500 with dice of their own, so the number of cores changes nothing.
- **What we show stays the thinker's.** On later streets the hands that we could have made our bets with are those of its solve, not of the agreed moves. After an agreed move that the solve makes less than 1 time in 100, our file plays the rest of that street, with both files asked again.
- **An open council.** The thinker sits behind it and plays where it leaves the file's move alone. There the word works too. At weak tables it has not been measured.
- **Without the word the bot is the very same one** (a test: chance for chance on the same hands), and `forks` lets both bots share one solve, so that the difference between them is the agreed moves alone. It isn't in `NOT_IN_AN_EXAM`: that list holds the council's words only, and the exam's own check (`test_fourth.py`) compares it with those.

**Is it the form of this map?** 300 decisions of the outside bot's table, in 146 of which the map's program had an agreed move, asked again of the engine's word without the brake, with dice of its own: 110 times the same move, 34 times none, 2 times another; and of the 154 others 12 now have one. Weighed as they come up that is as many lost as found (5.8 and 5.9 in 100 decisions): dice, not another rule. **So about one agreed move in four hangs on the dice,** and is worth little: on these decisions the map's picks are worth 21.2 blinds and the word's 23.4.

**What it costs in play** (05:55 to 06:12 UTC, a quiet machine, 60 hands of practice, the same moves for all; the lab's files; seconds for a move that is thought about):

| | Moves | Today: middle | 95 of 100 | Slowest | With the word: middle | 95 of 100 | Slowest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| flop | 51 | 1.94 | 4.44 | 5.81 | 2.06 | 5.15 | 5.31 |
| turn | 38 | 1.11 | 2.45 | 3.24 | 1.18 | 3.07 | 3.63 |
| river | 26 | 0.06 | 0.16 | 0.16 | 0.09 | 0.17 | 0.17 |

| What the two files add to a move, in the middle | Flop | Turn | River |
| --- | ---: | ---: | ---: |
| 1,000 play-outs, one core (the default) | 0.09 | 0.07 | 0.02 |
| 4,000, one core | 0.42 | 0.31 | 0.05 |
| 4,000, four cores | 0.15 | 0.10 | 0.02 |

**Next to nothing:** a tenth of a second on the flop and the turn. (Four cores for 1,000 play-outs gain nothing that this clock can see: the same solve alone swings by two tenths from one run to the next.) The solve itself always runs on one core here. The real files are bigger, so the kit's machines ask the clock again.

### The second file of the real bot: what I think

`four-flopturn` has our file's tree, four times the practice, and finer groups on the flop and the turn. **Its river table is the very same one as `five`'s** (the same sha256). `near`, our lab's stand-in, has other groups on every street. So the lab flatters the real pair on the river, where most of `near`'s gain is (2.6 ± 1.1 of the 4.0).

- **What still differs on the river:** which hands come there (its flop and turn are finer), and the dice of its practice. **What doesn't:** which of our hands look alike, and what a missed difference between two hands costs. If both files make the same mistake there, both agree on it. The rule's own guard, that each file's move must be ahead on real cards and not on groups, takes out a part of that.
- **`big-tree` beside it?** Its groups are `five`'s on all streets; its tree and its practice are others. So it differs where `four-flopturn` doesn't, and not where that one does. Asking three files instead of two costs a half more time, and "all three" leaves fewer moves. I would not put it in the first kit: with the lab's files the farther pair (stranger B with ours) was no better than the near one at the outside bot's table (+3.0 ± 1.4 beside +4.0 ± 1.2).
- **What would settle it for $0:** a lab file with our own river table and other flop and turn groups (`near` with our river), asked at the same decisions as `near`. One hour of practice and half an hour of play-outs. It runs here once the kit stands.
- **What I expect:** the lab's file is coarse, so its thinking leaves more behind than the real one's. A third to a half of the lab's figure would not surprise me, and nothing at all would not either. That is what the kit is for.

### What a clever enemy makes of it (how to measure it, not the measurement)

The agreed move is played every time, not now and then. Somebody who holds both files and our salt can work out for each hand what we would do, and so read our bets better than those of the solve, which mixes. How much that gives him is what LBR6 asks: he knows our play for every hand, keeps his guess of our cards by it, and plays the best simple answer. So: **LBR6 with the file's bets and with wide bets (`fcpa6`, `wide-t`), each against our bot with the word and without it, on the same deals, and the difference is read.** The bar would be the promotion test's: he may not win more, by 2.5 errors. The price is that at each of our decisions he must ask what we would do with each of the hands we could hold: about 600 hands of 0.2 seconds each at 4,000 play-outs. 5,000 hands of each kind are 40 to 80 core hours, a night of two free machines, and a quarter of that with 1,000 play-outs. His hardest form knows the salt; one who doesn't can only guess by the average over salts, and the gap between the two says what a secret salt is worth. If he does win more, the cure is cheap: play the agreed move with a share of 0.5 or 0.7 and the solve's mix with the rest, and ask again.

## More advisers (the manager's question; the plan written 07:58 UTC, before any of it was counted)

Does it get better with three or four files than with two? At the outside bot's table none of our lab files sits, so four can be asked there: strangers A's and B's, `near` and our own. The decisions of `two-o` once more (12,000 hands, the thinking on), 1,000 play-outs a move for each adviser, and now every adviser says of **every** move how far it is ahead of our bot's own mix, not only of its favourite (`strong_map --leads yes`). Never an all-in.

| Form | The move that is played in place of the thinker's |
| --- | --- |
| **pair** (today's) | `near` and ours have the same favourite, each ahead by more than one error |
| all 3, all 4 | the same with A's file, and with A's and B's |
| 3 of 4 | at least three have the same favourite, each of these ahead by more than one error |
| least 2, 3, 4 | the move whose *smallest* lead among the two, three or four is the largest, if each of them has it ahead by more than one error. It needn't be anybody's favourite |
| mean 2, 3, 4 | the move whose *mean* lead is the largest, if that mean is ahead by more than one error of its own: one adviser may be against it |

**The rule.** `two-o` picks one form: the one that wins the most; of two that lie within one error of their difference (paired), the one with fewer advisers, then the one higher up in the table. **More advisers help** if that form is ahead of today's pair by 2.5 errors, hand by hand, on fresh hands: 12,000 more at the outside bot's table (`two-o2`, the same seed from hand 12,000 on), and not behind the pair by more than one error at both strangers' tables together (`two-a2`, `two-b2`, whose hands no form of three has seen; the stranger who sits there is left out as an adviser, so four become three and three become two). If the pick is the pair itself, the answer is no, and nothing fresh is played.

### The pick (READ, 09:09 UTC, on hands that have been looked at before: `two-o`, 12,000 hands)

| Form | Played in 100 hands | Over today's thinking, bb/100 | Less the pair |
| --- | ---: | ---: | ---: |
| **pair** (today's) | 7.6 | +3.35 ± 1.20 | |
| all 3 | 3.6 | +2.93 ± 0.82 | -0.42 ± 0.88 |
| all 4 | 2.1 | +2.12 ± 0.58 | -1.23 ± 1.04 |
| 3 of 4 | 7.2 | +4.96 ± 1.20 | +1.61 ± 0.77 |
| least 2 | 13.8 | +5.34 ± 1.44 | +1.99 ± 0.80 |
| least 3 | 8.4 | +4.38 ± 1.02 | +1.03 ± 1.01 |
| least 4 | 5.5 | +3.53 ± 0.74 | +0.18 ± 1.08 |
| mean 2 | 26.5 | +2.39 ± 1.98 | -0.96 ± 1.57 |
| mean 3 | 26.8 | +4.58 ± 2.02 | +1.23 ± 1.62 |
| **mean 4** | 27.2 | **+6.89 ± 1.76** | **+3.54 ± 1.47** |

(The pair is lower here than the +3.96 above since these are 1,000 play-outs and no brake; the difference is well within the errors.)

**By the rule the pick is `mean 4`:** the most, and nothing else within one error of it (the next, `least 2`, is 1.55 ± 1.38 behind). It is the best of ten, so its figure is flattered.

**One thing changed at 09:10 UTC, before any fresh hand:** 12,000 more hands would leave an error of 1.5 on "less the pair", and 2.5 of those is more than anybody can hope for. So **36,000 fresh hands** at the outside bot's table (`two-o2`, from hand 12,000 on), error about 0.85. The rest of the rule stays: ahead of the pair by 2.5 errors there; and at both strangers' tables together (`two-a2`, `two-b2`, `mean 3` there) not behind it by more than one. Read once, when all of them are there.

### The fresh hands, and the verdict: YES (READ once, 13:14 UTC)

36,000 fresh hands at the outside bot's table, 12,000 at each stranger's, all of them with the thinking on. bb/100, all-ins left out:

| Form | Played in 100 hands | **Outside bot: over today's thinking** | **Less the pair** | Both strangers together | Less the pair |
| --- | ---: | ---: | ---: | ---: | ---: |
| **pair** (today's) | 8.3 | +2.65 ± 0.91 | | +5.47 ± 1.14 | |
| all 3 | 3.9 | +2.55 ± 0.73 | -0.10 ± 0.51 | +4.14 ± 0.87 | -1.33 ± 0.72 |
| all 4 | 2.2 | +1.76 ± 0.51 | -0.90 ± 0.73 | | |
| 3 of 4 | 7.8 | +3.30 ± 0.81 | +0.65 ± 0.53 | | |
| least 2 | 15.2 | +3.53 ± 1.10 | +0.88 ± 0.61 | +8.68 ± 1.35 | +3.21 ± 0.67 |
| least 3 | 9.3 | +4.05 ± 0.90 | +1.40 ± 0.66 | +8.22 ± 1.05 | +2.75 ± 0.84 |
| least 4 | 6.0 | +4.06 ± 0.65 | +1.41 ± 0.77 | | |
| mean 2 | 28.3 | +2.30 ± 1.43 | -0.36 ± 1.08 | +7.41 ± 1.82 | +1.94 ± 1.35 |
| mean 3 | 28.9 | +5.20 ± 1.37 | +2.55 ± 1.04 | **+10.45 ± 1.76** | **+4.98 ± 1.30** |
| **mean 4** | 29.5 | **+6.78 ± 1.32** | **+4.12 ± 1.10** | | |

**Both parts of the rule hold.** At the outside bot's table the mean of four is ahead of the pair by 3.7 errors (2.5 asked). At both strangers' tables the mean of three isn't behind it but ahead, by 3.8 errors. So several advisers, and the mean instead of the agreement, are the form to try on the real files (`adviser-form=mean`), with files that have cards of their own: see "Which files" below.

**What to keep in mind:**

- **These are gains at one move.** At each decision one move is replaced and the file plays on. A bot that plays this way all evening is another thing; only played evenings say it (the kit).
- **It plays another move in 29.5 of 100 hands, the pair in 8.3.** Whatever a clever enemy can make of the pair ("What a clever enemy makes of it"), he can make more of this. That question has to be asked of the mean itself, before it goes into any exam.
- **More files alone aren't it.** `mean 2`, our file and its near relative, is no better than the pair (-0.36 ± 1.08 and +1.94 ± 1.35). The gain came with files that have *other bet sizes and other cards* (A's, B's). The real ones: `big-tree` has other bet sizes and our file's own cards, `four-flopturn` our bet sizes and our own cards on the river, `near` our bet sizes and other cards. None has both. Which of the two matters is asked next.
- **The advisers promise four times as much as they keep:** by their own reckoning the moves would win 27.8 ± 0.9 at the outside bot's table, and 6.8 is what they win. So their leads are good for choosing a move, never for saying what it is worth.

Found after the fact, so only a remark: at the outside bot's table +2.6 ± 0.3 of it lies on the flop, +1.4 ± 0.6 on the turn, +2.9 ± 1.1 on the river. No street loses, at neither table.

### The word for it (built 09:25 to 09:50 UTC, off unless it is named; the lab said yes at 13:14 UTC)

The manager wants no day lost if the fresh hands say yes. So the engine knows it already, beside `adviser=FILE?tables=CARDS` (`engine/crates/search/src/adviser.rs`):

- **`adviser-and=FILE?tables=CARDS`,** once for each file more. Our own file is always asked too.
- **`adviser-form=mean`:** the move with the largest mean lead over our bot's own mix, if that mean is ahead by more than one error of its own (`adviser-lead=`). Never an all-in. Without the word (`agree`) all files have to pick the same move, which with one file is the pair of today.
- **Left out, nothing changes:** the pair's dice and answers are the ones from before, and where nobody is asked it is today's bot to the byte (tests as for the pair; one checks by thousands of other draws that no other move is far ahead of the one that it picks).

**Seconds a move,** a quiet machine, one core, the 60 hands of before, `near`, A's and B's file beside ours:

| | Today: middle, 95 of 100, slowest | The pair | The mean of four |
| --- | ---: | ---: | ---: |
| Flop (51 moves) | 2.13, 4.96, 5.04 | 2.06, 5.15, 5.31 | 2.33, 5.18, 5.19 |
| Turn (38) | 1.18, 3.05, 3.67 | 1.18, 3.07, 3.63 | 1.53, 3.27, 3.68 |
| River (26) | 0.07, 0.15, 0.16 | 0.09, 0.17, 0.17 | 0.12, 0.21, 0.21 |

A fifth to a third of a second more on the flop and the turn. What it does cost is memory: every file more has to be held.

### Which files, and what does a coarse stranger do to them? (the rule written 13:17 UTC, widened 13:29 UTC, while the first of the new files was training and before any was asked)

The manager asked whether more cheap files, an hour of practice each, make it better still. The fresh hands say that files with other bet sizes and other cards helped, and that a near relative alone didn't. And since 12:15 UTC there is news from the real files (`kit/RESULTS.md` on the manager's branch): `four-flopturn` as the only second file wins at the outside bot's table and at ours, but **loses 2.06 ± 0.51 at `small`, a stranger with very few card groups, all of it on the river**. Its river groups are the very same as `five`'s, and so are `big-tree`'s. The guess there: two files that put the same hands into one group make the same mistake, and then agree on it. So `SEVERAL=1` with those two isn't started; a panel of files with cards of their own is made instead (`near`, a tree of 60 other groups, one of 40, a coarse one of 12), which is what the lab's four are, plus a coarse one.

Three more lab files are made ([`cousins.sh`](cousins.sh)), which sit at no table, and one more table is played:

| File | Bet sizes | Cards | Practice | Seeds |
| --- | --- | --- | --- | --- |
| `older` | those of `big-tree` | **our file's own** | 35 minutes | 1,321,884 |
| `twin` | our file's own | 60 other groups | an hour | 1,321,882 (cards), 883 |
| `coarse` | our file's own | 12 groups | half an hour | 1,321,886 (cards), 887 |
| *the coarse stranger, row `two-c`* | *stranger B's* | *10 groups, 15 minutes: the lab's `stranger3.bps`* | | *24,000 hands, 1,321,885* |

They are asked about the hands of `two-o2`, `two-a2`, `two-b2` (60,000), which they have never seen, and about the new ones of `two-c`, 1,000 play-outs a move, no all-in. The outside bot's table counts half, each stranger's a quarter; the coarse stranger's stands by itself ([`kinds.py`](kinds.py)). No form is picked: every question has its own two rows.

1. **Which kind of file helps?** A cheap copy with other cards, if the mean of ours, `near` and `twin` is ahead of ours and `near` by 2.5 errors; other bet sizes on our own cards, if that of ours, `near` and `older` is.
2. **Does the coarse one help?** Yes, if the mean of all with it is ahead of the mean without it by 2.5 errors, at the three tables or at the coarse stranger's, and not behind by more than one at the other.
3. **Does the mean lose at a coarse stranger's when nobody coarse is asked?** `two-c` with ours, `near`, A's and B's file: it is safe if it isn't behind today's thinking by more than one error, it loses if it is behind by two. (B's file has this stranger's bet sizes, which may flatter it.)
4. **Is it the shared cards?** The pair of ours and `older` (the same groups on every street) beside the pairs of ours and `near`, ours and `twin`, on the river of `two-c`: the guess holds if the first is behind both others there by 2.5 errors, and falls if it isn't behind either.

Anything between is "can't say", with its error. Read once, when all four rows are there.

#### READ once, 18:41 UTC: a coarse file belongs among the advisers, and fine files alone lose at a coarse stranger's

60,000 hands at the three tables together, 24,000 at the coarse stranger's. bb/100 over today's thinking, all-ins left out:

| Asked, beside our own file | Three tables | Less `near` alone | **Coarse stranger's** | On its river |
| --- | ---: | ---: | ---: | ---: |
| *pair:* `near` | +4.06 ± 0.73 | | -0.93 ± 1.23 | -1.02 ± 0.97 |
| *pair:* `twin` | +3.77 ± 0.68 | | -1.10 ± 1.21 | -1.72 ± 0.96 |
| *pair:* `older` (our cards) | +3.10 ± 0.74 | | -2.36 ± 1.26 | -2.25 ± 1.00 |
| *mean:* `near` | +4.85 ± 1.15 | | **-8.78 ± 1.88** | -6.28 ± 1.44 |
| *mean:* `near`, `twin` | +6.58 ± 1.11 | +1.73 ± 0.76 | **-6.87 ± 1.81** | -5.54 ± 1.40 |
| *mean:* `near`, `older` | +6.40 ± 1.14 | +1.55 ± 0.71 | **-7.13 ± 1.80** | -6.47 ± 1.39 |
| *mean:* `near`, `coarse` | +5.90 ± 1.05 | +1.04 ± 0.79 | +6.83 ± 1.59 | +2.00 ± 1.24 |
| *mean:* `near`, A, B | +8.61 ± 1.10 | +3.76 ± 0.65 | +8.17 ± 1.60 | +0.31 ± 1.26 |
| ***mean:* `near`, A, B, `coarse`** | **+8.91 ± 1.04** | +4.05 ± 0.72 | **+13.82 ± 1.60** | +3.53 ± 1.25 |

(At stranger A's table A isn't asked, at B's B isn't.)

1. **Which kind of cheap file: can't say.** Other cards +1.73 ± 0.76 (2.3 errors), other bet sizes +1.55 ± 0.71 (2.2), 2.5 asked. They are level with each other, so there is no sign that one kind is the better one. A and B, two files with both, bring twice as much.
2. **The coarse one: YES.** At the coarse stranger's it adds **+5.64 ± 0.74** (7.6 errors), at the three tables it costs nothing (+0.29 ± 0.54).
3. **The mean without anybody coarse is safe there: YES,** +8.17 ± 1.60 over today's thinking. But see the next paragraph: that is B's doing.
4. **Is it the shared cards: can't say.** On that river the pair with our own cards is behind `near`'s by 1.23 ± 0.56 (2.2 errors) and behind `twin`'s by 0.53 ± 0.74.

**After the fact, so only a look, but the manager's panel should know it.** Our bot with fine files alone loses 5 to 9 bb/100 at a coarse stranger's, most of it on the river, and **it loses although their card groups are their own** (`near`, and `near` with `twin`, share no group with ours). So groups of one's own don't cure what happened at `small`. What cures it is a file that is itself *rough*:

| *mean* of ours and | Outside bot's | Coarse stranger's |
| --- | ---: | ---: |
| `near`, `twin`, `older` (three fine ones) | +3.79 ± 1.44 | -5.72 ± 1.78 |
| `near`, A (two fine ones) | +5.20 ± 1.37 | -5.25 ± 1.86 |
| `near`, B (40 groups, four minutes of practice) | +4.63 ± 1.35 | +6.75 ± 1.68 |
| `coarse` alone (12 groups) | +1.10 ± 1.30 | +7.89 ± 1.60 |
| A, B, `coarse`, without `near` | +6.91 ± 1.28 | +16.64 ± 1.54 |

B has this stranger's bet sizes, which may flatter it; `coarse` has ours, so bet sizes aren't needed for the cure. Why it should be so: a fine file believes that the others hold and do what a careful player would, and at a coarse player's table all fine files are wrong about that in the same way. One rough voice in the mean is enough to stop it.

**The forecast for the panel, written before any of its figures is known** ([`panel/`](https://github.com/kvnwg/pokerscribe/blob/claude/fresh-eyes-1/docs/research/runs/strong_map/panel/README.md) on `claude/fresh-eyes-1`): at `small`, `mean-of-five` (with the coarse file) does better than `mean-of-four`, and elsewhere the two are level. Whether `mean-of-four` loses there hangs on how rough its 40-group file is. In the real test `four-flopturn` as the only second file lost 2.06 ± 0.51 at `small`; the pairs of fine files here are behind too, by 0.9 to 2.4, but with errors of 1.2.

**And these are single moves,** each paid by itself, like everything on this page.

*The reader first stopped at its own check, since the two halves of a row were written in the order in which the cores finished; it now sorts them by hand and line before it joins them. Nothing had been read before that.*

### The same with three or more in (the rule written 13:17 UTC, before any of these hands is played)

The pair won +1.1 ± 0.2 there over the file alone, found after the fact. The fresh rows of the map ask again: `many-a2` and `many-b2` (100,000 hands each) and `many-o` (20,000, the outside bot), then `leads-` of each, and [`more.py`](more.py) reads the forms. Two forms only: **the pair**, and **the mean** of every lab file that doesn't sit there.

- **Several advisers belong into these pots too** if the mean is ahead of the file alone by 2.5 errors at both strangers' tables together, and at the outside bot's not behind it by more than one error. The same bar for the pair by itself.
- These pots are rare, so this is worth a tenth of what the pots of two are. And today's bot plays the file there; the next one thinks there too (`many=`, +0.31 ± 0.04 and +0.36 ± 0.09 on the real file). What wins over the file alone needn't win over that.
- The same rows settle the program check of `many-b` (-2.25 ± 1.06 above).

#### READ once, 20:02 UTC: YES for both, and the pair does as well as the mean

100,000 fresh hands at each stranger's table, 20,000 at the outside bot's. bb/100 over all hands, over the file alone, no all-in:

| Form | Played in 100 hands | Both strangers together | A's, B's | Outside bot's |
| --- | ---: | ---: | ---: | ---: |
| **The pair** (`near` and ours) | 2.5 | **+0.89 ± 0.18** | +1.59 ± 0.19, +0.19 ± 0.30 | **+1.09 ± 0.26** |
| **The mean** of all that don't sit there | 5.5 | **+1.12 ± 0.21** | +2.10 ± 0.23, +0.15 ± 0.35 | **+1.00 ± 0.30** |
| *the mean less the pair* | | *+0.23 ± 0.11* | *+0.51 ± 0.14, -0.04 ± 0.18* | *-0.09 ± 0.20* |

- **Several advisers belong into these pots too, by the rule:** the mean is 5.3 errors ahead at both strangers' tables together (2.5 asked) and ahead at the outside bot's as well. The pair by itself passes the same bar (4.9 errors).
- **Here more files bring nothing that shows** (the mean less the pair is 2 errors ahead at the strangers', behind at the outside bot's). One second file is enough for these pots.
- At B's table neither form wins anything that shows. No coarse stranger was asked here, and in pots of two that is where fine files lose. So a coarse file belongs in here as well, until somebody has looked.
- It is over the *file*, as our best bot plays these pots today. The thinking with three or more in (`many=`) wins a part of the same money.
- **What the knower wins there stands:** +6.58 ± 0.24 at both strangers' together on the fresh hands (+6.6 ± 0.5 before), +5.9 ± 0.6 at the outside bot's, a table that this part of the map hadn't seen.

*The advisers were asked twice: the first time the program wrote no leads, since in these pots no bot was named whose mix they could be ahead of. Nothing could be read from that, and nothing was.*

#### Which form goes to the real files? (the rule written 20:31 UTC, before any of these hands is asked)

The manager wants this on the real files. The two forms are level above, and both lack the table where fine files lost in pots of two. So before anything is played on real files: 100,000 fresh hands with five of the coarse stranger (`many-c`, seed 1,321,892), and the coarse file asked at all four tables (`kinds-many-...`, [`kinds.py`](kinds.py) `ROWS many`). bb/100 over the file alone; the three tables together are half the outside bot's and a quarter each stranger's.

- **The mean of all, the coarse one among them, goes to the real files,** unless it is behind the file by more than one error at the coarse stranger's, or the pair (`near` and ours) is ahead of it by 2 errors at the three tables together. In `kinds.py`'s table these are the rows `mean: near, strangers, coarse` and `pair: near`, column "all".
- Then **the pair** goes, if it isn't behind the file by more than one error at the coarse stranger's. Else nothing goes, and the manager hears that.

**READ once, 22:16 UTC: the mean of all, the coarse one among them, goes to the real files.** bb/100 over the file alone ([`kinds-many.txt`](kinds-many.txt)):

| | Steps in 100 hands | The three tables together | The coarse stranger's table (100,000 fresh hands) |
| --- | ---: | ---: | ---: |
| The pair (`near` and ours) | 2.5 | +0.99 ± 0.16 | +0.52 ± 0.10 |
| The mean of all without the coarse one | 5.5 | +1.06 ± 0.18 | +1.30 ± 0.14 |
| **The mean of all with the coarse one** | 5.6 | **+1.34 ± 0.18** | **+1.53 ± 0.14** |

- It is 0.35 ± 0.13 ahead of the pair at the three tables and 1.01 ± 0.11 at the coarse stranger's, so neither point of the rule stops it.
- **With three or more in no form loses at the coarse stranger's.** In pots of two the fine files alone lost 5 to 9 there. The coarse file still helps a little everywhere: +0.28 ± 0.07 and +0.23 ± 0.07.
- Most of it is won on the flop (+0.72 ± 0.12 and +1.02 ± 0.11), nearly nothing on the river.
- The three tables' hands were read before (20:02 UTC) without the coarse file; only its voice is new there. The coarse stranger's hands are fresh.

### And before the flop? (the rule written 18:57 UTC, before any of these spots is judged)

Before the flop our bot plays the file and never thinks, and nobody has asked several files there. Two files that agree won +0.8 ± 0.3 there, found after the fact (the table under "Where two files agree"). It is the cheapest place of all: before the flop the bot has all the time in the world, and the files are the same ones that are asked after it.

Rows `voices-o`, `voices-a`, `voices-b`, `voices-c`: 2,000,000 fresh hands before the flop at the outside bot's table, A's, B's and the coarse stranger's (seeds 1,321,890, 888, 889 and 891), counted spot by spot as in `before-a`, with up to 4,000 play-outs a move (more for frequent spots). Asked: the lab's strangers who don't sit there, `near`, `coarse` and our own file. No all-in. The three tables together are half the outside bot's and a quarter each stranger's; [`voices.py`](voices.py) reads them once, when all four are there.

- **Two forms only:** the pair (`near` and ours have the same favourite) and the mean of all that are asked. The other lines of the reader are a look.
- **A form belongs before the flop** if it is ahead of the file by 2.5 errors at the three tables together and not behind it by more than one error at the coarse stranger's.
- **The mean instead of the pair** only if it is also ahead of the pair by 2 errors at the three tables.
- The same rows fill a hole in the map: what somebody who knows the outside bot by heart would win before the flop.

A practice run of 20,000 hands on seed 1,321,900 (32 spots) only showed that the programs run; it counts for nothing.

**READ once, 01:05 UTC, 1 January 2027: YES, both forms pass, and the mean of all goes on.** bb/100 over the file alone, which is what our best bot plays there ([`voices.txt`](voices.txt) has every line):

| Asked | Another move than the file's, in 100 hands | The three tables | The outside bot | Stranger A | Stranger B | The coarse stranger |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `near` and ours have the same favourite | 9 | +0.63 ± 0.18 | +0.70 ± 0.32 | +0.33 ± 0.10 | +0.78 ± 0.33 | +0.43 ± 0.25 |
| **the largest mean lead of all that are asked** | 31 | **+1.96 ± 0.21** | +2.12 ± 0.37 | +1.43 ± 0.21 | +2.18 ± 0.38 | **+3.86 ± 0.32** |
| *who knows the others by heart* | 32 | +8.79 ± 0.30 | +9.55 ± 0.49 | +6.30 ± 0.48 | +9.75 ± 0.54 | +10.09 ± 0.38 |

- **The mean is 1.33 ± 0.13 ahead of the pair,** ten errors, where the rule asked for two. It wins at every single table by more than five errors.
- **Our own file's idea alone loses here as well** (-0.42 ± 0.22), and `near` and ours together win nothing by the mean. It is the files that learned differently that bring it, as after the flop.
- **A look, not a result: nearly all of it is won facing a raise.** When nobody has raised yet the mean loses a little at the three tables (-0.27 ± 0.04) and wins at the coarse stranger's (+0.91 ± 0.07). So the test on the real files should have the same form facing a raise alone beside it.
- **The warning of this page holds here more than anywhere:** this is one move at a time. In 31 of 100 hands he would move otherwise than the file, and everything after that move is played by the file. Only whole evenings say what is left.
