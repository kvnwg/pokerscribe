# An empty chair: our bot at tables with five, four or three players (from 30 December 2026, $0)

## Like you're five

Our bot learned poker at a table with six chairs, and somebody sat in each. At a real table a chair is often empty. We asked our bot to play there. It didn't cry and it didn't stop. It just forgot everything it knows: it pays every bet with any cards and never says a number itself. So we lay a doll on the empty chair that throws its cards away at once. Then the table looks like the one our bot knows, and it can play again. A bot that had practised at the small table from the start would win only about half a big blind more in a hundred hands.

**Status (30 December 2026, 11:42 UTC): done, all four steps. Our best bot can sit at tables with five, four and three players now. There it plays the hand it would play at six with the empty chairs folded. At six players not one move changes. What it still loses is about half a big blind in a hundred hands, under the line of 1 by the rule written beforehand, so nothing more is needed. It is close at one place: at a table of three among strangers the price is 0.6 beside our first six-player file and about 0.9 beside the second. Two players are another game, and there it still calls everything until it gets a file of its own.**

## What happened until today (step 1)

Asked: `five`, `five` with its mend for big raises, the thinking over both, the council, and all of it together as our best bot (`programs/bots.sh`). Everybody has 100 big blinds. The engine is that of commit 59cdec6f4, nothing changed.

**With six players all of them play as they should. With five, four, three and two every one of them reads the table wrongly, without an error, and plays "check, or else call" with every hand** (`programs/hands.txt`, the answers in `results/today-hands.txt`):

| We hold | Six players | Five, four, three or two |
| --- | --- | --- |
| Aces, first to act | Raise to 2.5 (87%) or call | **Call, always** |
| Seven-deuce, first to act | Fold | **Call, always** |
| Seven-deuce in the big blind, the button shoves 100 blinds | Fold | **Call, always** |
| Aces in the big blind against a raise to 2.5 | Raise again, always | **Call, always** |
| Three nines on K-9-4, facing a bet | Call or raise | **Call, always** |
| Nothing at all on K-9-4, facing a bet | Fold | **Call, always** |
| Ace-five against a raise to 20 | Fold (89%), with the mend | **Call, always** |

**Whole sessions among weak players** (`formula`, practice players of 1,316,671, cards 1,320,911; `results/today-sessions.txt`). No session stopped, and no move was against the rules, so no program would have noticed:

| Players | The file folds / raises | It wins, bb/100 | The council folds / raises | It wins, bb/100 |
| ---: | ---: | ---: | ---: | ---: |
| 6 | 53% / 17% | +13 | 53% / 20% | +39 |
| 5 | 0% / 0% | **-331** | 2% / 5% | **-158** |
| 4 | 0% / 0% | **-264** | 2% / 5% | **-88** |
| 3 | 0% / 0% | **-160** | 1% / 6% | **-25** |
| 2 | 0% / 0% | **-57** | 1% / 11% | **0** |

6,000 hands a cell for the file, 1,500 for the council at four players and fewer. That is far too few for a fair figure (10 to 40 bb/100 of luck either way), and enough for this one. The council does a little better because it makes some moves of its own once it knows the others.

**Why.** One line decides it all: the file follows a hand only if as many players sit there as it practised with (`blueprint/src/table_play.rs`, `place`). Otherwise it is lost from the first card, and a lost file checks or calls. Everybody else leans on it:

- **The mend** answers at exactly six seats, so it leaves the hand to the lost file.
- **The thinking** works with any number of players and does the sums right. But our best bot plays with `known=0.01`: no move that the file makes less than once in a hundred times. A lost file never folds and never raises, so every fold and every raise is thrown away. It is the fault that `../stack_sizes/README.md` found for deep stacks, in another place.
- **The council** opens after some hands and then makes moves of its own. Where it is shut, or wants the file's move, it calls too.

**At two players the bot does the same: it calls everything.** Heads-up is another game (the button posts the small blind, acts first before the flop and last after it), and nothing of ours at 100 blinds knows it. **Our heads-up file of Phase 6 can't take over at 100 blinds.** It practised with 200 blinds and believes in 200 whatever lies on the table, which is the very mistake that `../stack_sizes/README.md` measures at 3 to 6 bb/100. At 200 blinds each it could sit in. For 100 a heads-up file has to be trained. That is a small tree, and a first one costs $0 on a machine like this.

## The mend: a doll on every empty chair (step 2)

**What it does.** A hand with five players is a hand with six in which the first to act has folded; with four the first two have, with three the first three. The button, the blinds, the bets and the stacks stay what they are. One place in the engine lays the hand out like that (`nlhe/src/chairs.rs`), and it does so once, on the outside. So the file, its mend, the council's models and notes and the thinking all see the same hand.

- **It is on wherever a bot of ours is opened by its name** and fewer sit there than its files were made for. How many those are is read from the files themselves. No word in the bot's name is needed.
- **The thinking goes on counting the real cards.** It only ever looks at the two hands still in, so the dolls' cards take nothing from it.
- **Not laid out:** a full table, two players (another game), and a table with an ante, because the dolls would have to pay it.

**Single hands** (`results/mended-hands.txt`). With five, four and three players the file, its mend, the thinking, the council and the best bot answer every hand of step 1 exactly as in the six-player hand it is laid out as:

| We hold | Five, four or three players, until today | Now |
| --- | --- | --- |
| Aces, first to act | Call, always | Raise to 2.5 (90%, 95%, 100%) or call |
| Seven-deuce, first to act | Call, always | Fold |
| Seven-deuce in the big blind, the button shoves 100 blinds | Call, always | Fold |
| Ace-five against a raise to 20 | Call, always | Fold, mostly, by its mend |

**Whole sessions** (the same weak players and cards as in step 1, `results/mended-sessions.txt`):

| Players | The file until today | The file now | The council until today | The council now |
| ---: | ---: | ---: | ---: | ---: |
| 6 | +13 | +13 | +39 | +39 |
| 5 | -331 | **+21** | -158 | **+27** |
| 4 | -264 | **+36** | -88 | **+45** |
| 3 | -160 | **+42** | -25 | **+58** |

In bb/100, 6,000 hands a cell now. As before that is far too few for a fair figure (10 to 40 bb/100 of luck either way), and enough to see that the bot plays poker again: with five it folds 45% and raises 20% of the time, with three 29% and 29%. No session stopped, no move was against the rules. The thinking and the best bot played 100 hands each with five, four and three players: they fold 27% to 40% and raise 23% to 42% of the time, where they folded 0% to 5% and raised 0% to 10% before.

**At six players not one move changes.** Three rows were played by the program from before the change and by the one after it, on the same cards (`results/six-same.txt`): the file, the mend and the council, 40 sessions of 300 hands among amateurs; the mend and the council, 10 sessions of 300 among strong files; the thinking and the best bot, 2 sessions of 150. Every figure is the same to the last digit; only the clock differs.

**The tests** (all fourteen pass). The older ones have all run, and none failed: 895 before the manager's branch was joined, of `nlhe`, `arena`, `play`, `search`, `lbr`, `abr6`, `bank`, `folk`, `exam` and `council`, and the Python tests that seat a bot; and on the joined code (c052cd6d8) once more 820 of `nlhe`, `arena`, `council`, `play`, `search` and `exam`, by 11:08 UTC on 30 December. The slow ones that a pull request leaves to the night weren't run (18 and 16). With main's shelf in (66f77b5b4) everything builds, and the 160 tests that both sides touch pass.

| Test | What would break it |
| --- | --- |
| `nlhe/tests/chairs.rs` | A blind, a stack, the pot or what is allowed differs between the hand and its layout, move by move, in thousands of drawn hands |
| `arena/tests/chairs.rs` | A player sees another hand than the layout, or throws other dice, or is touched at a full table |
| `search/tests/empty_chairs.rs` | A six-player file with fewer players only checks or calls; the thinking gives another answer than the one that sees the small table itself (they differ by 0.00) |
| `council/tests/empty_chairs.rs` | See step 4 |
| `search/tests/chairs_and_shelf.rs` | See "The doll and the shelf of books" |

**Two players: nothing changed.** The bot still checks or calls with everything there. A layout can't help, because heads-up the small blind has the button and acts last after the flop.

**Where the dolls aren't yet.** Research programs that open a council or a searcher by a side door (most examples in `exam` and `council`) seat six and are right only there. `exam play` and `forks` know empty chairs since today (`--chairs`).

## The council and the empty chairs (step 4)

| Question | Without care it would have | Now | The test |
| --- | --- | --- | --- |
| Does it count empty chairs as players who could be one of ours? | **Yes.** An unknown player may be one of ours, and an empty chair looks like one that never shows a hand | No. An empty chair is nobody: surely not one of ours, never a guest | `an_empty_chair_is_nobody_who_could_be_ours`: put strangers on the empty chairs and it fails, a hand then costs four times the price |
| Does it wait for their hands? | No. It has never waited for somebody who has folded | No | `it_does_not_wait_for_the_hands_of_an_empty_chair` |
| Do its accounts share by the right number? | **No.** It would have shared a loss with players who aren't there | Yes, only among those who are | `an_account_is_shared_by_those_who_are_there`: call the empty chairs taken and it fails |

It opens as often as at a small table of its own: in 211, 231 and 220 of 240 hands with two, three and four others.

## The doll and the shelf of books (asked on 30 December, 05:42 UTC)

**The question.** `claude/stack-sizes-1` builds a shelf: a book for each depth of the stacks, one set of notes over all of them (`../stack_sizes/README.md`, "One set of notes, many books"). What does a hand with five players and 50 blinds do when both are in?

**The answer (09:12 UTC): the two fit, and it doesn't matter which comes first.** The hand is laid out for six and goes to the book for 50. I joined that branch (bd80d4e65) with this one in a folder of its own, and nothing clashed. Since pull request 466 the shelf is in main, and the test passes there too.

| Test | What it shows | Where |
| --- | --- | --- |
| `five_players_with_50_blinds_get_a_sixth_chair_and_the_book_for_50` | Two small books, for 50 and for 100. First the doll and then the book, or first the book and then the doll: the same chances in 5,612 decisions with three to six players, everybody 50, everybody 100, or each one of the two. They are those of the right book in the hand laid out by hand, and that book knows the hand | `search/tests/chairs_and_shelf.rs` |
| `two_players_are_left_alone` | With two players no doll comes, in either order | the same |
| Their `a_shelf_by_its_name`, with five players at 50 blinds put beside those at 100 | The whole bot by its name, notes and thinking on, says on the shelf what it says on the plain file for that depth | run once in that folder; their test itself asks five players only at 100 |

**What had to be decided:**

1. **The doll sits on the outside, the shelf below everything.** Either order gives the same moves, but only this one shows the council, its notes, the guesses and the thinking one and the same hand. The shelf does it so already.
2. **A doll's chips never choose the book.** It gets as many as the richest player, but it has folded before anybody is asked, and the depth is reckoned from those still in.
3. **How many chairs?** As many as the smallest table on the shelf that seats everybody (their `Sizes`). With books for six alone that is six, as before.
4. **Two players get no doll.** The hand goes to the shelf's book for two, which `claude/trainer-average-1` trains. Without such a book it goes to one for six, which is lost there: check or call, as today.
5. **The shelf's rule "first the number of players, then the depth" is right for two and would be wrong for three to five.** Today it does no harm, because nobody plans books for three to five. But a book for five players at 100 blinds, put on the shelf alone, would also get the five-player hands with 50 blinds. By the counts here empty chairs cost about half a big blind in a hundred hands, with three players as with five; by theirs the wrong depth costs 4.8 among strangers at 50 blinds, 3.6 with the thinking on. **So no book for three to five goes on the shelf unless there is one for every depth, or the rule is turned round for them first.** I changed nothing there.

## What it still loses (step 3)

Every figure is bb/100 with one standard error, read once, when its count was complete (`results/counts-3.txt`, `results/counts-5.txt`, `results/counts-luck.txt`).

| Players | Table | **The price: the file that practised there minus ours with dolls** | Price plus two errors | Of it, the dolls (`e` minus `o6`) | Of it, the practice (`o` minus `e`) |
| ---: | --- | ---: | ---: | ---: | ---: |
| **3** | strangers | **+0.61 ± 0.16** | 0.93 | +0.07 ± 0.16 | +0.54 ± 0.16 |
| | the weak tables | **+0.53 ± 0.13** | 0.80 | +0.76 ± 0.13 | -0.23 ± 0.12 |
| | `formula` / `amateur` / `learned` | +0.72 ± 0.18 / -0.10 ± 0.24 / +0.96 ± 0.26 | | | |
| **5** | strangers | **+0.45 ± 0.15** | 0.75 | +0.03 ± 0.15 | +0.42 ± 0.15 |
| | the weak tables | **+0.39 ± 0.15** | 0.69 | +0.29 ± 0.15 | +0.10 ± 0.15 |
| | `formula` / `amateur` / `learned` | +0.54 ± 0.23 / +0.28 ± 0.29 / +0.34 ± 0.28 | | | |
| **4** | | not counted: five and three agree | | | |

- **Rule 1 holds at five and at three players:** price plus two errors is under 1 at both tables. Nothing more is needed: no file of its own for five, four or three players, and no count with the thinking on. How far the luck of training could change that stands below.
- **There is a price, it is only small.** At three it is about four errors from nothing at both tables, at five about three.
- **One doll costs about as much as three:** 0.45 and 0.39 with five players, 0.61 and 0.53 with three, and those differences are smaller than their errors. So four players aren't counted, as the plan says.
- **Among strangers the dolls cost nothing that can be seen,** with one or with three. The price there is practice, which a big file has. At the weak tables with three dolls it is the other way round; with one doll it can't be told apart.
- **The luck of training** (complete at 11:41 UTC, read once). Every price here has `o6` on one side. `o6b` is the same recipe with another seed, in the same chair on the same cards:

| Players | Table | `o6b` minus `o6` | So the price beside `o6b` would be about | The price beside `o6` |
| ---: | --- | ---: | ---: | ---: |
| 3 | strangers | -0.25 ± 0.16 | **+0.86** | +0.61 ± 0.16 |
| | the weak tables | +0.01 ± 0.12 | +0.52 | +0.53 ± 0.13 |
| 5 | strangers | +0.15 ± 0.15 | +0.30 | +0.45 ± 0.15 |
| | the weak tables | +0.01 ± 0.15 | +0.38 | +0.39 ± 0.15 |

- **What it changes:** at the weak tables nothing. With five players among strangers the price isn't clearly above luck: up to 0.45 of luck still fits, and the price is 0.45. By rule 4 it is called no more than luck. **With three players among strangers the verdict hangs on which six-player file one takes:** beside `o6b` the price would be 0.86, and with two errors (about 0.16 each) 1.18, over the line. The rule was written for `o6`, and by it 0.93 is under 1. The two files for three players agree with each other (`o3b` minus `o6`: +0.59 ± 0.16 and +0.71 ± 0.13), so the wobble is on our side.
- **Why I would still leave it there:** most of that price is practice (0.54 of the 0.61, or of the 0.86 beside `o6b`), and the real file has 41 times the lab's. And the real bot thinks after the flop, which these files don't. Neither was measured here. Whoever wants to know it better can put the thinking over `o3` and `o6` (`programs/think.sh`, cards 1,320,898 to 901, $0); by the rule it isn't due.

## The plan of step 3, written at 05:41 UTC on 30 December, before any counted hand

**The files.** The recipe of `../stack_sizes/README.md` at 100 blinds (tree `six-mwi` with merged limps, 128 hands a deal, 30 card groups, 20 million rounds). Only the number of players differs (`programs/train.sh`):

| File | Players | Seed | Who |
| --- | ---: | ---: | --- |
| `o6` | 6 | 1,320,881 | Our bot today, with dolls on the empty chairs |
| `o6b` | 6 | 884 | The same recipe again: the luck of training |
| `o5`, `o3` | 5, 3 | 882, 883 | Our bot if it had practised there |
| `o3b` | 3 | 894 | `o3` again: the luck of training at three |
| `s5`, `s3` | 5, 3 | 885, 886 | The strangers, with card groups of their own (893) |
| `e5`, `e3` | 5, 3 | 892, 891 | As `o5` and `o3`, with only as much practice as `o6` had in these very hands |

**Why `e5` and `e3`.** In a round every player practises once. `o3` spends all of it at three players. `o6` comes there only when the first three have folded. So `o3` is better for two reasons: no dolls, and more practice. The first stays with a big file, the second shrinks (`five` had 818 million rounds, 41 times the lab's, though in a bigger tree). `e3` gets as many rounds as `o6` had there: 20 million times the chance that the first three fold for `o6` (42.8%, so 8.56 million; for `e5` the chance that the first one folds, 80.7%, so 16.14 million; `chair_look folded`). It decides nothing; it says which reason it is.

**The figure.** Everybody has 100 blinds. The file that practised at N players and `o6` sit in the same chair, on the same cards, against the same others. **The price of the empty chairs is what the first wins more**, in bb/100. Two kinds of table, as there: strangers (`s5` or `s3` in all other chairs), and the exam's three weak kinds (tuning players 1,316,672 to 674; the figure is the mean of the three). The weak ones play as they do at six, by how far they sit from the button; real people play more hands when fewer sit there, and these don't.

| Count | Cards | Arms | Size | Expected error |
| --- | ---: | --- | --- | ---: |
| Three players, strangers | 1,320,896 | `o3`, `o6`, `o3b`, `e3`; then `o6`, `o6b` | 60,000 sessions of 300 hands | 0.17 |
| Three players, weak | 1,320,896 | the same | 24,000 sessions of each kind | 0.13 |
| Five players | 1,320,895 | `o5`, `o6`, `e5`; then `o6`, `o6b` | the same two | the same |
| Four players, only if five and three disagree | 1,320,897 | `o4`, `o6` | the same two | the same |
| With the thinking on, only if it is needed | 1,320,898 to 901 | over each file, at its forks | written before it starts | |

The sizes were written at 07:15 UTC on 30 December, before the first counted hand. From practice (cards 1,320,913, 96 sessions a table, `o3` and `o6`) I looked at the speed and at how much a session spreads, 42 bb/100 among strangers and 27 to 41 at the weak tables, and not at who won. A file plays more than fifty thousand hands a second, so these counts take minutes and are ten times those of the stack sizes. **From here on the cards aren't the largest luck, the training is.** `o6b` takes longest to train and is counted last, on the same cards.

**How it is read**, once, when a row is complete:

1. **Price plus two errors under 1 bb/100** among strangers and at the weak tables: nothing more is needed at that number of players.
2. **Price minus two errors over 1** at either: the hole is real there. Then the thinking is put over both files, as `../stack_sizes/README.md` did, because our best bot thinks after the flop and may close it.
3. **In between:** the same, because rule 1 doesn't hold.
4. **The luck of training** is what `o6b` wins more or less than `o6`, and at three players `o3b` than `o3`. A price that isn't clearly above it is called "no more than luck" and not a hole.
5. `e5` and `e3` split the price: `e` minus `o6` is the dolls, `o` minus `e` the practice.

**What this can't show.** The real file `five` isn't in the lab. Its price should be nearer to the dolls' part than to the whole.
