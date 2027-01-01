# A book for two players (from 30 December 2026, $0)

## Like you're five

Our bot learned poker at a table with six chairs. With only two people at the table it is another game: whoever has the button pays the small coin, speaks first at the start and last afterwards. Our bot never
saw that. Today it just pays whatever the other one asks, with any cards. So we write it a second book, only for two. The book is small, because two people can do far fewer things than six, and so our
free computer can write a very fat one in one night. Then we let it play against others and against somebody who looks for holes in it.

**What came out:** the book is good. It beat everybody we sat down with it, and when it also stops to think on the last card, it plays better still. So it is ready to stand next to the big book. It isn't in the bot yet: that needs a yes.

**Status (30 December 2026, 22:55 UTC): done. All eight questions are read (section 7), and by the plan the book may stand on the shelf, with the river thinking over it. The answer is section 10.** Nothing is adopted.
The plan was fixed before the first counted hand; one thing in it changed at 11:16 UTC, before any was played: 74 million rounds, not 148 (section 2, "What was wrong").
Everything is offline: our own bots against each other.

**31 December 2026: does the book make the whole bot better at a table for two?** That is the two-player exam, [`exam/PLAN.md`](exam/PLAN.md). **Read on 1 January 2027: not passed** ([`exam/RESULTS.md`](exam/RESULTS.md)): far better among strong players (about +52 ± 11), level at weak tables, where the error is too wide for the rule. One thing changed since this page was written: today's best bot still calls everything before the flop there, but after the flop its thinking plays real poker (`unless=lost`).

## 1. Does the trainer know this game?

**Yes, tested on 30 December, 07:25 UTC: all three parts pass.** With two seats the engine makes the button the small blind, lets it speak first before the flop and last after it
(`nlhe/src/state.rs`, `small_blind_seat`; the table tree walks the same states). Until now no test held the table trainer to it. `engine/crates/blueprint/tests/two_players.rs` does it in three ways:

1. **The tree.** Who speaks on every street, what the button may do first, what a fold costs.
2. **The answer.** Push or fold with 10 blinds has an exact solution, worked out by another program (`app/solver`). The trainer, set as for our big files, must find it. It can't if the blinds, the order or
   the payments are wrong. Measured after 6 million rounds: it pushes 58.34% of the hands (exact: 58.28%) and calls 37.39% (exact: 37.38%). Against the exact player it gives up 0.00002 blinds a hand.
3. **The play.** The file is read right whichever chair has the button.

**One word means something else at two chairs:** `open_sb` in a menu is chair 1's list. With six players that is the small blind's first raise. With two it is the big blind's raise over a limp. And the `+1.5l` ("1.5 blinds more for each limper") never counts here: a small blind that only
completes is no limper for the engine. So over a limp `five`'s menu raises to 3 blinds. (My first version of the test and of `places.py` expected 4.5. The engine's own rule and test say 3, so both were put right
before anything was trained.)

## 2. The tree

`places.py` counts without the engine. It hits four counts on record exactly (`python3 places.py --check`), and the engine's own count of `five` and `rich` (`blueprint size --players 2`). 100 blinds, the cards of `five` (200 groups a street, so that the council and the thinking can read the book):

| Menu (`menus.txt`) | Places, million | Memory, GB (12 bytes a place) | Rounds for 148 a thousand places, million |
| --- | ---: | ---: | ---: |
| `five`: today's best bot's own menu | 9.5 | 0.1 | 1.4 |
| `opens`: more before the flop | 24.2 | 0.3 | 3.6 |
| `rich`: more everywhere | 130.0 | 1.6 | 19.2 |
| `wide-post`: finer after the flop | 363.2 | 4.4 | 53.8 |
| **`wide`: finer everywhere** | **735.2** | **8.8** | **108.8** |

With six players `five` has 5,497 million places. With two, the same menu has 577 times fewer. So a free machine can hold a far wider menu.

**Which one, fixed now:** the widest of `wide`, `wide-post` and `rich` that gets at least 148 rounds for every thousand places in 6 hours at the speed measured here (`five` had 148.8), and fits into 13 GB.
It then trains for 6 hours, not less, even if it reaches 148 earlier. (The speed was measured wrongly: see below.)

**Measured on 30 December, 08:19 to 08:28 UTC** (`blueprint bench`, 4 threads, 120 seconds after a minute of warming up):

| Menu | Rounds a second | In 6 hours, million | Rounds for every thousand places |
| --- | ---: | ---: | ---: |
| `rich` | 9,389 | 202.8 | 1,560 |
| `wide-post` | 6,875 | 148.5 | 409 |
| **`wide`** | **6,831** | **147.5** | **201** |

**So by the rule it is `wide`:** 148 million rounds, a file kept at 74 million. The small book gets 20 million, one kept at 10 million.

**What was wrong (written at 11:20 UTC, no counted hand played yet).** That speed didn't hold. Measured over the first two hours of the real training: 8,604 rounds a second at the start, 3,520 now. The machine does the
same work all the time, about 12 million steps a second. But a round takes 3,580 steps now and took 1,305 at the start, because the book tries more and more of its moves in the first minutes, and three minutes of
testing saw only that. So 148 million rounds would take 12 hours, and the job allows 6. What follows from it:

- **The wide book stops at 74 million rounds, after 6 hours of training. A file is kept at 37 million.** That is about 101 rounds for every thousand places, not 201, and less than the 148 my rule asks for.
- **With the true speed the rule would have picked `wide-post`** (it would have met the 148 even at half its tested speed). I stay with `wide`: a third of its training was done when I saw it, and question c measures directly whether
  so wide a book is good after 6 hours. If it doesn't beat the small book clearly, `wide-post` is the next one to try.
- **Old rounds weigh less during the first 47 million rounds, as set for 148 million.** That is 64% of this training, not 31.8%, and the file at 37 million is still inside that part. What it costs in play isn't known.
- **The save stays.** If question d says that more practice pays, the training can go on from 74 to 148 million for another 6 hours. That doesn't start by itself, and the longer file would be judged on fresh cards.

**And a small book first:** `five`'s own menu, about 25 minutes. It is there early, and it shows whether the wide menu pays.

## 3. The training

`five`'s recipe: every hand at once, 128 hands a deal, old rounds weigh less during the first 31.8% in 40 steps (the wide book: the first 64%, section 2), whole-number regrets. No shared copies, because everything fits. A file is kept at half of the
rounds. It saves every 20 minutes, goes on after a stop, and pushes a sign of life every 20 minutes (`two.sh train`).

## 4. Is it good? Written before the first counted hand

"Clearly" is 2.5 standard errors, and again on fresh cards where the table says so. Everything at 100 blinds, both chairs on the same cards, without the thinking unless it says so.

| | Against | How much | Good if |
| --- | --- | --- | --- |
| a | **B0**, our old rule bot (`--players 2`) | 60,000 deals | the book wins clearly |
| b | **The old book of Phase 6**, which believes in 200 blinds | 1,000,000 deals, twice | the book wins clearly, both times |
| c | **The small book** | 4,000,000 deals, twice | the wide book wins clearly both times: the wide menu pays |
| d | **Itself after half of the practice** | 4,000,000 deals, twice | reported. If the second half still brought 0.5 or more, clearly, more practice is worth a night |
| e | **The heads-up attacker of November** (`crates/lbr`), pot or all in, and 56 sizes | 100,000 hands, its old cards | it wins less, clearly, than from November's best book at 100 blinds: +111.4 ± 6.8 and +592.9 ± 7.7 (`../phase5_100bb/results.md`) |
| f | **The attackers of our gates**, `fcpa6` and `wide-t`, at two chairs | 400,000 and 40,000 deals | reported beside the same from the half-trained book: the second half must not make it clearly easier to attack |
| g | **The book with the river thinking over it**, against the book alone (changed before its first hand, see "Question g") | 180,000 deals, twice | the thinking wins clearly, both times: then it goes over the book. If not, the book plays alone |
| h | Today's best file as it plays at two chairs (it calls everything), and two simple bots | 400,000 deals each | the book wins clearly. A check that nothing is upside down, not strength |

**The book may stand on the shelf if a, b, e and h are good** and c isn't clearly the other way round (then the small book stands there). d, f and g say what comes next.

**Question g, changed at 18:00 UTC, before any hand of it was played.** It was to be `D`'s thinking on all three streets, for four hours. Measured on practice cards (seeds 1,321,057 to 059), in seconds of one processor
core for a hand:

| The thinking over the wide book | A hand | What four hours on 4 cores give |
| --- | ---: | --- |
| `D`, flop, turn and river, with the book's own sizes | more than 73 (it wasn't done) | fewer than 400 deals |
| `D`, with the sizes of `six-lean` | 67 | 430 deals, an error of about 20 to 30 bb/100: it can't decide anything |
| The river alone, with the book's own sizes | 0.51 | 56,000 deals |
| **The river alone, with the sizes of `six-lean`** | **0.066** | 430,000 deals |

On the flop `D` plays the book on to the end from every point where its solve stops, and the wide book has very many ends. With two players nearly every hand is played, too. So g asks about the river alone, word for word the river
thinker the exam knows (`../exam/thinker/FROZEN_RIVER.md`), with `five`'s own river sizes (half a pot, one, one and a half, all in; a raise of three quarters or all in). All of them stand in the wide book. Both bots get the same luck for their choices, so a hand where
the thinking changes nothing cancels out (spread of a deal 372 instead of 682). **Whether `D`'s whole thinking helps at two chairs stays open:** this machine can't answer it with this book. AIVAT stands beside the result but
doesn't decide, because it was never checked for a bot that thinks.

**Who tests what.** c and d use our own menus, so they say little about strangers. b has another menu (8 opens, 5 re-raises) and believes in other stacks. a, e and f bet sizes that are not in the book: 56 sizes, a
fifth of the pot, two pots, the smallest raise. Weak people of the exam's kinds don't sit at two chairs yet. That is a hole in this test and stands here as one.

**What it costs in play, as far as known:**

| Choice | Why | What it may cost |
| --- | --- | --- |
| 200 card groups | The council and the thinking read them | Unknown at 100 blinds with two players. In November 50 against 200 groups made no difference that the attacker saw |
| No size between the menu's | Memory | e and f measure it |
| 101 rounds for every thousand places in the wide book, not 148 | The 6 hours | d measures what the second half of the practice brought |
| Old rounds weigh less for 64% of the wide book's training, not 31.8% | Found out on the way | Not measured |
| One training, one seed | A night | Two of our trainings differed by 0.1 to 0.5 bb/100 with six players |
| No rake | As all our files | Not measured |

## 5. What is missing

- **The old book of Phase 6 isn't on this machine** and isn't in the private storage. It didn't come, so a partner of our own takes its place (fixed at 13:20 UTC, before the first counted hand): the small book's menu, trained at 200
  blinds and then sat down with 100. It has 18.1 million places and gets 40 million rounds, so about as many for each place as the small book. That answers the same question, what it costs to believe in the wrong
  stacks, but not "are we better than our old book", and it will be said that way. Tried with practice cards (seeds 1,321,054 and 055): it sits down at 100 blinds and makes no illegal move.
- **Its place in the bot** is built on `claude/stack-sizes-1` and tested there: `shelf:LIST`, a list with one book a line (`engine/crates/search/src/shelf.rs`). A book says itself for how many players and blinds it
  is, so this one becomes one more line, and a table of two asks it. The notes about the players stay one set. Whether the whole bot sits down with a shelf of a six-player book and this one is the last check here.
- The book itself never goes into the repository. Its sha256 and size will stand here.

## 6. The programs

`two.sh` has every step: `build` (with the tests), `room` (old files in their small form, to make room on the disk), `try` (the whole way on a tiny scale, practice seeds), `speed`, `train`, `judge`, and `after`, which waits for the book and then does all the rest by itself, the thinking last and for four hours. `match.py` plays
two named bots heads-up in pieces. `read.py` reads one question at a time and refuses a match that isn't whole. The whole way ran on a tiny scale at 07:40 UTC (`two.sh try`): every program takes a file of two players. The training there had a practice seed. The matches took the first few deals of the counted seeds, but with that throwaway file. `places.py` counts trees. `engine/crates/blueprint/examples/heads_up_lbr.rs` points November's attacker at a table file.

**Seeds** (`../../seeds.json`, `two-players`): 1,321,021 the book, 022 the small book, 023 the partner at 200 blinds. Cards: 1,321,031 and 032 (d), 033 and 034 (b), 043 to 046 (a, four programs side by side; it was 035, whose next three belong to c and f), 037 and 038 (f), 040 and 039 (g),
041 (h), 036 and 042 (c). Practice: 1,321,051 to 060. e plays its old cards again, seed 778.

## 7. What came out (every question read once, when it was whole)

All measured, 30 December 2026. bb/100 at 100 blinds, both chairs on the same cards, hands that are all in early scored by their equity. AIVAT beside it.

| | Question | Deals | Result | AIVAT | |
| --- | --- | ---: | ---: | ---: | --- |
| a | Against B0, our old rule bot | 60,000 | +15.19 ± 2.42 | +14.82 ± 1.89 | clearly |
| g | The book with the river thinking over it, against the book alone | 180,000 | +7.26 ± 0.85 | +8.03 ± 0.72 | clearly |
| g | Again, other cards | 180,000 | +7.36 ± 0.85 | +7.57 ± 0.72 | clearly |
| h | Against the bot that calls everything (so plays our best six-player file at two chairs) | 400,000 | +217.10 ± 1.67 | +216.52 ± 1.39 | clearly |
| h | Against `tag` | 400,000 | +35.01 ± 0.73 | +35.04 ± 0.59 | clearly |
| h | Against `tag-loose` | 400,000 | +30.53 ± 0.80 | +30.45 ± 0.65 | clearly |
| c | The wide book against the small one | 4,000,000 | +2.36 ± 0.33 | +2.44 ± 0.20 | clearly |
| c | Again, other cards | 4,000,000 | +1.83 ± 0.33 | +2.13 ± 0.20 | clearly |
| d | The book against itself after half of the practice | 4,000,000 | +2.95 ± 0.35 | +2.95 ± 0.21 | clearly |
| d | Again, other cards | 4,000,000 | +2.39 ± 0.35 | +2.53 ± 0.21 | clearly |
| b | Against our own partner who believes in 200 blinds | 1,000,000 | +6.54 ± 0.66 | +6.31 ± 0.39 | clearly |
| b | Again, other cards | 1,000,000 | +5.36 ± 0.66 | +6.17 ± 0.40 | clearly |

What an attacker wins who knows the book and looks for holes. Less is better:

| | Attacker | From the book | From the book after half of the practice | From November's best book at 100 blinds, the same cards |
| --- | --- | ---: | ---: | ---: |
| e | November's, pot or all in, 100,000 hands | 56.6 ± 7.6 | 39.5 ± 7.7 | 111.4 ± 6.8 |
| e | November's, 56 sizes, 100,000 hands | 175.0 ± 6.5 | 187.1 ± 6.5 | 592.9 ± 7.7 |
| f | `fcpa6`, 400,000 deals | 85.4 ± 1.7 | 86.0 ± 1.7 | not measured |
| f | `wide-t`, 40,000 deals | 92.4 ± 5.4 | 111.8 ± 5.5 | not measured |

- **a: the book beats B0 clearly** (6.3 errors), with no illegal move in 120,000 hands. The book of Phase 6 beat B0 by +16.3 ± 4.1, but with 200 blinds, so the two figures don't compare the two books.
- **g: the river thinking wins clearly both times,** +7.31 ± 0.60 over both sets of cards. By the plan it goes over the book. This is its best case, though: the thinker works out the other one's cards from the book, and here the other one
  really plays by the book. Against strangers it wasn't measured at two chairs. (AIVAT stands beside it and doesn't decide: it was never checked for a bot that thinks.)
- **c: the wide menu pays**, +2.10 ± 0.24 over both sets of cards. Both books have our own kind of menu, so this isn't strength against strangers.
- **b: believing in the wrong stacks costs about 6 bb/100** (+5.95 ± 0.47 over both sets of cards). The partner stands in for the old book of Phase 6, so this doesn't say that we beat our old book.
- **e: the attacker wins clearly less** than from November's best book: 54.8 less with two bets (5.4 errors), 417.9 less with 56 sizes (41 errors). So a wide menu closes most of the hole that odd bet sizes tore.
- **f: more practice didn't make it easier to attack.** Deal by deal, the whole book against the half-trained one: `fcpa6` wins 0.63 ± 1.74 less, `wide-t` 19.45 ± 4.64 less.
- **An attacker who holds this very file still wins a lot from it:** 57 to 175 bb/100, by which bets he may make. That is the worst case, somebody who knows our chance for every move with every hand. (Corrected at 18:05 UTC: here stood "much
  more than from our six-player files". That was my guess and it is wrong for `wide-t`; the two games can't be compared like that.)
- **d: the second half of the practice brought +2.67 ± 0.25.** The plan said that 0.5 or more makes more practice worth a night. So it is.

**The files** (on the free machine, never in the repository):

| File | Bytes | sha256 |
| --- | ---: | --- |
| The book, 74,000,000 rounds, done at 16:03 UTC | 1,470,325,500 | 63f3fcd0115513f3041e30ab3380d9248becaa02b35c2f4f932179e47a985c25 |
| The same book in its small form (`blueprint small make`, 31 December, 00:48 UTC) | 620,186,019 | 6c6c15c6be0efc47c0ba6a203ef8f7fb28576f7f7ab19697e426f163d8ec3160 |
| The same after 37,000,000 rounds | 1,470,325,500 | 3b2b46176870f733f27e0d3c51ee7de24032e9cf758dfaecc8f4750327a75689 |
| The small book, 20,000,000 rounds | 19,062,684 | ea38c25c526c03de035359e984b0d36f184bd67fca01b587098f2278232b145d |
| The partner at 200 blinds, 40,000,000 rounds | 36,133,087 | a2c06e258f63a32fac930a894788310d85cc7a67d2b9443a461706cc65daead2 |

**The small form is the same book** (measured): `small check` asked all 735,161,817 numbers and found none different, and `small undo` gives the old file back byte for byte (the same sha256). It lies only on this machine; no locked copy is stored yet.

The programs that trained and played are built from the engine of commit 247537940.

## 8. Its place in the bot: the shelf holds it, and nothing else changes

Checked on 30 December, 18:02 UTC, with main's engine (commit e5cc58666) and practice cards (seed 1,321,056). The whole bot of today (its council with one set of notes, here with the river thinking) sat down twice in the same chair with the
same cards, once on each of two shelves (`shelf.sh`, rows in `results/shelf/`). Every move, every chance and every note was compared:

| Table | The two shelves | Hands | What differs |
| --- | --- | ---: | --- |
| Two chairs | this book alone, or `five` with its mend and this book | 500 | nothing; all 655 moves asked this book |
| Three chairs | `five` with its mend, or both | 60 | nothing; no move asked this book |
| Six chairs | `five` with its mend, or both | 60 | nothing; no move asked this book |

Three things to know before it goes into the bot:

1. **The thinking on every street is too slow over this book.** One move took 124 seconds (one core, on a busy machine). The bot uses the same thinking words for every book on its shelf. So either the thinking gets words of its own for each book, or a
   table of two thinks on the river alone (0.066 seconds a hand).
2. **What the council is worth at two chairs is not measured.** It moved away from the book in 346 of the 655 moves there, against the simulator's simple bots. All its exams were at six chairs.
3. **The council takes this file only from a shelf.** Named alone, it refuses it ("the council plays six"). A shelf with one line is enough.

## 9. How long it thinks

Measured on 30 December, 22:33 to 22:48 UTC, on this free machine while nothing else ran (`clock.sh`, rows in `results/clock.txt`; practice cards, seed 1,321,060; against the small book). Milliseconds for one move, from the complete hand
to the move back. No guard time was set, so there are no fallbacks to count. Speed is reported and decides nothing.

| | Moves | Median | p95 | p99 | Longest |
| --- | ---: | ---: | ---: | ---: | ---: |
| The book alone | 270,414 | 0.002 | 0.004 | 0.005 | 0.13 |
| With the river thinking, all moves | 13,686 | 0.004 | 166 | 355 | 710 |
| With the river thinking, only its moves on the river | 1,846 | 132 | 418 | 568 | 710 |
| The whole bot (council, this book on its shelf, river thinking), all moves | 13,686 | 0.9 | 162 | 360 | 847 |

The first three rows are on one core. The whole bot had four and doesn't use them for a single move: the river thinking on four cores took the same time as on one.

## 10. The answer

**By the plan the book may stand on the shelf, with the river thinking over it.** a, b, e and h are good, c is good too, and g says that the thinking goes over the book. Today our bot has nothing for two players and calls every bet with any cards; the book wins
217 bb/100 from that.

| The job | |
| --- | --- |
| Does the trainer know this game? | Yes, with a test (section 1) |
| The tree | `wide`, 735 million places, 101 rounds for every thousand. The aim was 148; the speed test was twice too hopeful (section 2) |
| Trained at 100 blinds | Done, 74 million rounds in 6 hours, $0 |
| Against the old 200-blind file | **Not done as asked.** The file isn't on this machine. A partner of our own who believes in 200 blinds took its place: +5.95 ± 0.47 |
| Against B0 | +15.19 ± 2.42 |
| Against itself after half of the practice | +2.67 ± 0.25 |
| The heads-up attacker | He wins about half (two bets) and less than a third (56 sizes) of what he won from November's best book |
| `D`'s thinking over it | **Not done as asked.** `D` takes 67 seconds a hand over this book. The river part of it was tested instead: +7.31 ± 0.60 |
| Its place in the bot | The shelf holds it and nothing else changes (section 8) |

**What is still open, and for whom:**

1. **To put it into the bot** needs a yes from the owner, because some costs aren't known (section 4, "What it costs in play"). It also needs a small change in the engine: thinking words for each book of the shelf, or the river alone for a table of two. With `D`'s words
   one move took two minutes there.
2. **The council at two chairs.** It leaves the book in more than half of the moves there (346 of 655, against simple bots), and nobody has measured what that is worth. Until then the careful way is the book with the river thinking and without the council. That needs a table of weak
   people for two chairs, which doesn't exist yet.
3. **Going on from 74 to 148 million rounds:** 6 more hours on a free machine, $0. Doubling from 37 million brought 2.67, so by the plan it is worth a night. The next doubling will probably bring less; that isn't measured. The save is kept. It would be judged on fresh
   cards, against this file.
4. **Not tested at all:** other stacks than 100 blinds, real strangers, weak people. Every opponent here is ours.
