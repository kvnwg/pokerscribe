# ANCHORED: how far should the bot move away from its book?

**Under way (26 December 2026, 02:35 UTC). This page is the plan, written before the first counted hand.** $0, one free machine with 4 cores. It adopts nothing and changes no gate. ± is one standard error, wins are bb/100 (big blinds
per 100 hands).

## In very plain words

Our bot has a very big book that says what to do. At the last card it can also stop and think. When it thinks, it has to guess what cards the other one has, and that guess is often wrong.

- **Today's thinker** throws the book away and works everything out anew. If the guess is wrong, it leaves the book for nothing.
- **A quick thinker** we kept as a bad example only leans away from the book a little, toward what seems to win. Last night it won three times as much as today's thinker against a strong stranger.
- **The question:** is leaning a little better than throwing the book away? And if so, how much is a little?

## What is known

`big-tree` (our best file) in the seat, among five of the outside bot (somebody else's strong file):

| Who sits on the file | Wins more than the plain file | Where |
| --- | --- | --- |
| Today's river search (a full solve, 20% blind guess) | +1.04 ± 0.26 | `../search_next/river/truth` |
| The same, told the others' true hands | +5.11 ± 0.30 | the same |
| The quick thinker `think:` | +3.13 ± 0.37, the river alone +3.15 ± 0.30 | `../exam/thinker/results/` |

Against it: the quick thinker lost among weaker, coarser strangers (-6.4 ± 2.9 in the audit, -10.62 ± 0.68 on R+). And it differs from today's search in **two** things, not one:

1. **How far it moves:** the file's mix times e^(value / heat), not a new solution.
2. **What it guesses:** it reads a raise of any size as only "a raise", and it has no blind share. Today's search reads the size too and mixes in 20% of any hand.

The second is the business of another session (`claude/weak-seats-1`, `../strong_guess/`). Here it is only held apart from the first, so that the win isn't booked to the wrong one.

## The two candidates

New code, off unless named: `engine/crates/search/src/anchor.rs`, options of an `over:` name. Both play on the river in pots of two, with today's guess and its 20% blind share. Neither throws dice, so an attacker can ask them about every hand.

| | In words | Name | A river takes |
| --- | --- | --- | --- |
| **A. Step** | For every hand: what is each move worth if everybody plays the file afterwards? The file's mix (at least 1% each) times e^(value / heat) | `step=HEAT` | about 1 ms and the file's own answers |
| **B. Anchor** | Today's solve, but each player pays heat times the distance (KL) from the file's mix at each decision, as piKL did in Diplomacy and Hanabi | `anchor=HEAT` | 35 to 170 ms in a test |

Heat in big blinds (`0.5`) or as a share of the pot (`5%`). A small heat is a full solve (B) or the best answer to the file (A), a large one is the file. Tests: the step against a count by hand, one pair of hands at a time; B's solve by the gap that is left, 0 at the solution; a
large heat gives the file, also after a bet the file doesn't know; with less heat a perfect opponent wins less from B.

## The questions and the rows

**1. Where do the +3.13 come from?** `think:` and today's river search on the same hands, counted at the forks (`../exam/thinker/README.md`). New: each fork is written down by itself (`--detail 1`): the players still in, the pot, and which move was played in the place of which.

**2. Is it only this opponent?** The same two at two other tables, and the quick thinker's rows of the exam's own trial for the weak kinds (see "Changed on the way").

| Row | The five others | Seed | Hands |
| --- | --- | --- | --- |
| `where` | The outside bot | 1,319,431 | 500,000 |
| `stranger` | A stranger of our own: `big-tree`'s tree, 60 other card groups, 40 minutes of training (`files.sh other` of `../search_road/programs`) | 1,319,432 | 300,000 |
| `copies` | `big-tree` itself | 1,319,433 | 300,000 |
| `formula`, `amateur`, `learned` | The exam's weak kinds | not played here (1,319,434 to 436 stay unopened) | 900,000 each, played by the exam's trial |

`where` is played on fresh hands, not on those of last night, so it also says whether the +3.13 comes again.

**3. A and B at several heats.** The instrument is the truth test (`exam::truth`): hands are played with the file, and each river of two is worked out exactly over all hands of both, for the file, for today's search and for each candidate on the same rivers. No card luck after the river's start. Beside
them, only to explain: A with the quick thinker's guess (`odd=all`, no blind share), and today's search with it. The four corners say what is due to the step and what to the guess.

| Step | Tables | Seeds | Table numbers of 30 hands |
| --- | --- | --- | --- |
| Choose | the outside bot | 1,319,437 | 2,000 |
| Choose | the stranger, copies, `formula`, `amateur`, `learned` | 1,319,438 to 442 | 750 each |
| Confirm | the outside bot | 1,319,443 | 4,000 |
| Confirm | the other five | 1,319,444 to 448 | 2,000 each |

**The heats, written at 03:43 UTC, before seed 1,319,437 was opened** (from practice hands that are never counted, table below): A at 1, 4 and 16 bb, B at 0.5, 1, 2 and 4 bb, **B with a floor of 0.0001** ("Changed on the way", third point). Beside them, only to explain: `odd=all&step=1` and `odd=all`, both without the blind share, and B at 1 bb with the floor of 1%.

Practice, wins more than the plain file (seeds 1,319,464 to 466; 1,200 to 3,000 hands a table, so only good enough to pick a range):

| | The outside bot | `amateur` | `formula` |
| --- | --- | --- | --- |
| Today's search | +1.0 ± 0.7 | +0.9 ± 2.9 | +2.6 ± 2.5 |
| A, heat 1 | +0.2 ± 1.7 | -13.6 ± 4.4 | |
| A, heat 4 | +0.1 ± 1.4 | -9.0 ± 4.0 | +0.5 ± 1.8 |
| A, heat 16 | -0.4 ± 0.7 | -1.8 ± 1.6 | +0.4 ± 0.6 |
| B, heat 1 | +1.5 ± 0.7 | +1.0 ± 1.7 | |
| B, heat 4 | +0.9 ± 0.6 | +1.5 ± 2.6 | +1.2 ± 0.7 |
| B, heat 16 | -0.1 ± 0.4 | +0.1 ± 1.6 | +0.8 ± 0.5 |

A heat as a share of the pot was no better than one in big blinds and isn't played.

**4. Attackers.** `fcpa6` (1,319,449) and `wide-t` (1,319,450), alone against five seats of the chosen one, by the forks: what the attacker wins more from it than from the file. The size follows the time a hand takes in practice and is written here before they play.

## The rule, written before any counted hand

**Choosing.** A setting is out if at one of the five other tables it is behind the plain file by 0.5 or more. Of what is left, for A and for B each: the largest heat that is within one error (of the difference, on the same rivers) of the best at the outside bot. A large heat stays nearer to the file, so
an attacker has less to take. Of the two, the one with the higher figure at the outside bot is **the chosen one**. The other is played beside it when confirming, to explain.

**A yes needs all of this on the confirming seeds:**

1. Among five of the outside bot it wins at least 1 more than today's river search, and the difference is at least 2.5 errors above zero.
2. At none of the five other tables is it behind the plain file by more than 0.5, 2 errors counted (its figure less 2 errors is above -0.5).
3. Each attacker wins at most 3.5 more from it than from the file, 2 errors counted (his figure plus 2 errors is below +3.5).

**Too short to say:** if condition 2 or 3 fails only by its errors (the figure itself is inside the line), that row is played once more, as long again, on fresh table numbers, and both halves are read together. Then it is over.

**One other chance:** if the chosen one falls at the attackers alone, the other way's best setting may take its place, on seeds 1,319,451 to 458. Because that is a second try, its condition 1 is then read at 2.8 errors.

**What a yes does:** it goes into the next version's plan. It adopts nothing.

**Before anything is read:** `odd` must be 0 (a bot asked about all its hands at once says the same for the one it holds), and at the outside bot the plain chips must lie within 3 errors of the forks for the chosen one too.

## Changed on the way

- **03:23 UTC, before any of these seeds was opened: the three weak rows of question 2 aren't played here.** The exam's trial measured the same quick thinker on `big-tree` there with three times the hands (branch `claude/exam-thinker-lines-6`, `../exam/thinker/results/part-6/`, seeds
  1,319,527 to 529; its lines were read again here and give the same figures). Today's river search is measured at these tables by question 3 anyway. The time goes to question 3.
- **03:43 UTC, before the choosing seeds were opened: a stop that can only say no.** A yes needs at least 1 more than today's search among five of the outside bot. If on the choosing seed no setting that is still in reaches 1 even with 2 of its (paired) errors added, the answer is no and the confirming
  seeds and the attackers aren't played. It can't make a yes easier. The outside bot's table is played first, because it decides this.
- **03:52 UTC, before the choosing seeds were opened: B's floor is 0.0001, not 0.01.** The floor is the chance that a move the file never makes is given, so that it isn't forbidden. The first 100,000 hands of the row `where` say that today's river search loses 0.62 ± 0.08 on bets the file hardly makes
  (less than 1 time in 100 with that hand) and wins everything elsewhere. A low floor makes such a bet dearer. On practice hands (the outside bot, the same 244 rivers) B wins this much more than today's search:

  | B's heat | Floor 1% | Floor 0.0001 |
  | --- | --- | --- |
  | 0.2 bb | | +0.60 ± 0.10 |
  | 0.5 bb | +0.45 ± 0.12 | +0.67 ± 0.16 |
  | 1 bb | +0.43 ± 0.17 | +0.64 ± 0.22 |
  | 2 bb | +0.28 ± 0.25 | +0.35 ± 0.29 |
- For the same reason as the first point `amateur` is played first of the five other tables when choosing. It is where the quick thinker lost most. The rule stays as it was.

## What it can't say

- Pots of three and more are the file's in both candidates. Row 1 says how much lies there.
- One strong stranger is one. The stranger of our own making is a weak player and a relative in its bet sizes.
- The attackers know the bot, but they are two programs, not the best possible answer.

## Seeds

Block 1,319,431 to 1,319,480, "anchored", in `../../seeds.json`. The rows' seeds stand above; 1,319,461 to 1,319,470 are for practice and speed and are never counted; the rest is held. The weak players come from the exam's tuning range (1,316,700). The stranger's training uses the search road's own seeds
(1,318,913 and 1,318,914), so that it is the same kind of file as in that test.
