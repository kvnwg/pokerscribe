# ANCHORED: how far should the bot move away from its book?

**Answered (27 December 2026, 13:00 UTC): today's rule stays on all three streets.** C (`known=0.01`: never a move that the book almost never makes) is what our best bot plays by on the flop, the turn and the river (`full/README.md`). A (a small step) is out: it loses to weak players. B (a price on every step
away from the book) beats the plain book everywhere, but not C: before the river it loses 1.26 ± 0.27 to it, and on the river alone it wins 0.2 to 0.3 more among strong strangers and **loses 0.39 ± 0.10 at the three weak tables under the council.** The plan below was written before the first counted hand; what changed
since stands under "Changed on the way". $0, one free machine with 4 cores. It adopts nothing and changes no gate. ± is one standard error, wins are bb/100 (big blinds
per 100 hands).

*This branch's folder `engine/` is that of `claude/cheaper-safety-1` at d2c4cd9fd since 27 December, 03:00 UTC, and on top only `anchor=` for the flop and the turn. Every older name plays the same with it (practice mark ce0ac6116b03), but the folder has another number, so rows of the exam must all come from one commit. All rows of C and D were played with commit 6f799905d or its forerunners, A's and B's with the folder ab839baf0.*

## In very plain words

Our bot has a very big book that says what to do. At the last card it can also stop and think. When it thinks, it has to guess what cards the other one has, and that guess is often wrong.

- **Today's thinker** throws the book away and works everything out anew. If the guess is wrong, it leaves the book for nothing.
- **A quick thinker** we kept as a bad example only leans away from the book a little, toward what seems to win. Last night it won three times as much as today's thinker against a strong stranger.
- **The question:** is leaning a little better than throwing the book away? And if so, how much is a little?
- **The answer:** the best way is to think anew, but never to make a move that the book almost never makes. Leaning with a price on every step is a bit better against strong players who play like the book, and worse against weak ones.

## Answer 1: where the win comes from

In very plain words: the quick thinker wins on the last card, in big pots, against one other player. It wins by holding back: it bets less often than the book, and it finds better folds and better calls. It doesn't win with clever new bets. Today's thinker does the same things but smaller, and it also makes many bets the
book would never make, and those lose.

Fresh hands: 500,000 among five of the outside bot (seed 1,319,431), both bots on the same hands, bb/100 more than the plain file. Every figure below is a part of the first line.

| | Quick thinker | Today's river search |
| --- | --- | --- |
| **Everything** | **+3.29 ± 0.35** (chips +4.21 ± 1.20) | **+0.77 ± 0.13** (chips +0.66 ± 0.67) |
| Flop, turn | +0.14 ± 0.11, +0.11 ± 0.16 | it doesn't think there |
| River, two players in | **+3.10 ± 0.29** | +0.77 ± 0.13 |
| River, three and more | -0.06 ± 0.03 | it doesn't think there |

The river of two, by the pot and by the question:

| | Quick thinker | Today's river search |
| --- | --- | --- |
| Pot under 20 bb | +0.28 ± 0.06 | +0.03 ± 0.02 |
| 20 to 40 bb | +0.60 ± 0.10 | +0.24 ± 0.03 |
| 40 to 80 bb | +0.82 ± 0.15 | +0.11 ± 0.05 |
| 80 bb and more (1 hand in 200) | +1.41 ± 0.22 | +0.40 ± 0.11 |
| Facing a bet | +2.00 ± 0.25 | +0.78 ± 0.12 |
| No bet yet | +1.10 ± 0.16 | -0.01 ± 0.06 |

What the bot does in the place of what the file does, same hands:

| | Quick thinker | Today's river search |
| --- | --- | --- |
| Bets or raises less | +1.21 ± 0.09 | +0.73 ± 0.06 |
| Calls more | +0.84 ± 0.18 | +0.17 ± 0.08 |
| Folds more | +0.78 ± 0.11 | +0.43 ± 0.09 |
| Another size | +0.25 ± 0.06 | +0.12 ± 0.01 |
| Bets or raises more | +0.19 ± 0.12 | -0.01 ± 0.02 |
| A bet the file hardly makes (under 1% with that hand) | -0.17 ± 0.12 | **-0.67 ± 0.04** |

- **The find holds** on fresh hands: +3.29 beside last night's +3.13, and it is the river of two alone. So nothing is lost by leaving out pots of three.
- **How much of it does today's search find?** A quarter: +0.77 of +3.10. Of the quick thinker's win, +2.56 lies in hands where today's search changes something and wins too, -0.04 where it changes something and loses, +0.58 where it does nothing. (Sorted by how the hands came out, so this is a rough cut.) Mostly they see
  the same spots, and the quick thinker gets more out of them.
- **Today's search has a leak of its own:** almost all it gives away are bets the file hardly makes. If it played the file's own moves in their place, it would stand near +1.4 (a sum, not a measurement; the anchor in question 3 measures it).

## Answer 2: is it only this opponent?

**No, but only strong players.** The quick thinker also wins from our own stranger. It loses the river at every weak table. The quick thinker's river (all pots) at each table:

| The five others | Everything | The river alone | Played by |
| --- | --- | --- | --- |
| The outside bot | +3.29 ± 0.35 | +3.04 ± 0.29 | here |
| `big-tree` itself | +25.16 ± 0.44 | +16.77 ± 0.36 | here, 300,000 hands |
| `formula` | +6.70 ± 0.40 | **-3.44 ± 0.29** | the exam's trial, 900,000 hands |
| `learned` | +5.35 ± 0.26 | **-1.17 ± 0.17** | the same |
| `amateur` | -10.81 ± 0.42 | **-4.89 ± 0.31** | the same |
| The exam's own weak stranger | -3.54 ± 0.27 | **-2.15 ± 0.22** | the same, 1,000,000 hands |
| Our own stranger | +2.82 ± 0.42 | +1.98 ± 0.35 | here, 300,000 hands |

**The leak of today's search is the same at both strangers.** What the moves do that the file hardly makes (under 1% with that hand), river of two:

| | The outside bot | Our own stranger | `big-tree` itself |
| --- | --- | --- | --- |
| Today's search, everything | +0.77 ± 0.13 | +0.22 ± 0.14 | +3.10 ± 0.15 |
| Its bets that the file hardly makes | **-0.67 ± 0.04** | **-0.81 ± 0.05** | -0.09 ± 0.04 |
| The quick thinker's | -0.17 ± 0.12 | -0.85 ± 0.17 | +3.08 ± 0.16 |

That is what C takes away.

How we read it (not measured by itself): the quick thinker takes the file's word for what the others do next. Where that is true (copies) it wins enormously, where it is roughly true (a strong bot) it wins, and where it is wrong it loses.

Files: `results/where.txt`, `results/stranger.txt` and `results/copies.txt` are the full splits, the `.jsonl.gz` beside them have a line for every table number (those of `where` in two halves). The list of every single fork (45 MB) isn't kept; `programs/forks.sh` makes it again from the seeds.

## Answer 3, so far: how far to move

**C, by its own line: no. It wins +0.88 ± 0.10 more than today's river search, and the rule asks for +1.** That is still twice today's search, 9 errors above zero, and the same on two sets of hands. The rule has no second try for this line. Read at 06:03 UTC, when the outside bot's table was whole.

Among five of the outside bot, rivers of two worked out exactly, the same rivers for all:

| Wins more than the plain file | Choosing seed (1,319,437, 60,000 hands, 5,174 rivers) | **Confirming seed** (1,319,443, 120,000 hands, 10,563 rivers) |
| --- | --- | --- |
| Today's river search | +0.83 ± 0.23 | +0.92 ± 0.16 |
| **C**, `over:streets=river&blind=0.2&known=0.01@NAME` | +1.71 ± 0.17 | **+1.80 ± 0.12** |
| **C more than today's search** | +0.88 ± 0.15 | **+0.88 ± 0.10** |
| Today's search, told the others' true hands | +5.30 ± 0.28 | +5.18 ± 0.19 |

**Does it do harm elsewhere? No, it helps most where the players are weak or strange** (30,000 hands each, 1,900 to 2,700 rivers each, the stranger read at 08:09 UTC, the others at 06:52; the line was "not more than 0.5 behind the plain file, 2 errors counted"):

| The five others | Today's search over the file | **C over the file** | C more than today's search | Line held |
| --- | --- | --- | --- | --- |
| `amateur` | -0.01 ± 0.51 | **+2.71 ± 0.36** | +2.72 ± 0.36 | yes |
| `formula` | +0.21 ± 0.42 | **+1.36 ± 0.29** | +1.15 ± 0.29 | yes |
| `learned` | +1.61 ± 0.35 | **+2.03 ± 0.21** | +0.42 ± 0.21 | yes |
| `big-tree` itself (copies) | +3.09 ± 0.34 | +2.76 ± 0.23 | -0.33 ± 0.30 | yes |
| Our own stranger | -0.07 ± 0.27 | **+2.01 ± 0.18** | +2.08 ± 0.21 | yes |

What it means: where the guess of the others' hands is wrong (weak players, a stranger), the moves the file hardly makes cost money, and forbidding them turns today's search from "nothing" into a clear win. Where the guess is right (copies), it costs at most a little. The quick thinker is the opposite: it lost the river at all three weak tables.
So wherever a river search plays anyway, it should play with `known=0.01`. By the rule here C still isn't reason enough for a version of its own: the table that decides said +0.88, not +1. C is whole now (`results/judge-known.txt`): the five other tables and both attackers hold their lines, only the table that decides says no. A and B come next.

### A and B: the choice (read at 23:52 UTC, when all six tables were whole)

In plain words: leaning toward what seems to win (A) is great against strong players and bad against weak ones, because it believes that the others play like our book. Working the river out anew, but paying a price for every step away from the book (B), is better than the book everywhere.

**A is out at every heat. B goes on with heat 4 (floor 0.0001).** More than the plain file, bb/100, on the choosing seeds (60,000 hands at the outside bot, 22,500 at each other table):

| | The outside bot | `amateur` | `formula` | `learned` | Our own stranger | Copies |
| --- | --- | --- | --- | --- | --- | --- |
| Today's river search | +0.83 ± 0.23 | +0.32 ± 0.48 | +0.80 ± 0.44 | +1.31 ± 0.43 | +0.49 ± 0.31 | +2.75 ± 0.33 |
| A, heat 1 | +1.57 ± 0.48 | **-11.21 ± 1.15** | **-5.65 ± 1.17** | **-2.37 ± 0.63** | +0.11 ± 0.71 | +25.14 ± 0.87 |
| A, heat 4 | +2.39 ± 0.35 | **-4.94 ± 0.75** | **-1.06 ± 0.62** | +0.74 ± 0.42 | +2.00 ± 0.49 | +15.37 ± 0.65 |
| A, heat 16 | +1.29 ± 0.19 | **-0.99 ± 0.30** | **-0.50 ± 0.28** | +0.77 ± 0.25 | +1.18 ± 0.26 | +6.03 ± 0.31 |
| B, heat 0.5 | +1.68 ± 0.21 | +0.76 ± 0.41 | +1.13 ± 0.37 | +1.26 ± 0.36 | +1.59 ± 0.29 | +4.20 ± 0.33 |
| B, heat 1 | +1.84 ± 0.21 | +0.82 ± 0.38 | +1.03 ± 0.34 | +1.30 ± 0.33 | +1.92 ± 0.28 | +4.59 ± 0.32 |
| B, heat 2 | +1.91 ± 0.20 | +0.77 ± 0.36 | +1.15 ± 0.31 | +1.19 ± 0.30 | +2.20 ± 0.27 | +4.97 ± 0.32 |
| **B, heat 4: chosen** | **+1.94 ± 0.19** | **+0.71 ± 0.34** | **+1.19 ± 0.29** | **+1.16 ± 0.27** | **+2.28 ± 0.26** | **+5.11 ± 0.29** |

Heat 4 of B against today's search on the same rivers: +1.11 ± 0.14 at the outside bot, +1.79 ± 0.21 at our own stranger, +2.36 ± 0.22 among copies, and no clear difference at the weak tables (+0.38 ± 0.40, +0.38 ± 0.34, -0.16 ± 0.29).

- **Out means** 0.5 or more behind the plain file at one of the five other tables (bold). A at heat 16 falls at `amateur`, and by a hair at `formula`.
- **The outside bot's table was read alone first, at 21:29 UTC,** because the stop asks for it. The stop didn't stop anything: heat 1 and 4 of A and heat 1, 2 and 4 of B could still reach +1.
- **B's best heat is the largest that was tried.** A larger one could be as good and would stay nearer to the file. It isn't tried now: the rule chooses among those written down.
- **The quick thinker's guess doesn't help A:** at heat 1 it loses 10.75 ± 1.18 at `amateur` and 7.35 ± 1.24 at `formula`. So the loss there comes from the step, not from the guess.
- B's floor pays: heat 1 with 0.0001 wins +1.00 ± 0.09 more than today's search at the outside bot, with 1% +0.70 ± 0.06.
- Everything: `results/choose-ab.txt`, the rows in `results/choose-ab-1.tar.xz` and `-2`, the program `programs/choose.py`.

**Confirming, since 23:56 UTC:** the same setting on the held seeds, the outside bot first. C plays beside it on the same rivers, to say which of the two is better; that decides nothing in the rule. Built from this branch's engine; on 24 table numbers of the choosing seed it gives the same 845 values as the program that chose, digit for digit.

**The table that decides, on fresh cards (27 December, 00:46 UTC, when it was whole): condition 1 holds.** Among five of the outside bot, seed 1,319,451, 120,000 hands, 10,452 rivers, the same for all:

| | More than the plain file | More than today's search |
| --- | --- | --- |
| Today's river search | +0.89 ± 0.17 | |
| **B, heat 4** | **+2.28 ± 0.15** | **+1.39 ± 0.10** (asked for: +1, and 2.8 errors above zero; it is 13) |
| C, beside it, deciding nothing | +1.97 ± 0.13 | +1.08 ± 0.11 |
| Today's search, told the others' true hands | +5.29 ± 0.21 | +4.40 ± 0.14 |

B wins **0.31 ± 0.09 more than C** on the same rivers. C's own verdict stays as it was read on its own seed (+0.88 ± 0.10): it isn't judged a second time by these hands.

**B holds: a yes on all eight rows (read once, 27 December, 08:20 UTC, when all were whole; `results/judge-b.txt`, rows in `results/confirm-b.tar.xz`).** But the rule asks whether B is better than the plain file and than the old river search. It doesn't ask whether B is better than C, the rule that our best bot plays by since. So
the last column, B less C on the same rivers, was added before the five tables were read. It decides nothing in this rule, and it is the more important one:

| Among five of | Today's river search over the file | **B over the file** | Line held | **B less C** |
| --- | --- | --- | --- | --- |
| The outside bot | +0.89 ± 0.17 | **+2.28 ± 0.15** | yes | **+0.31 ± 0.09** |
| Our own stranger | +0.39 ± 0.17 | **+2.25 ± 0.15** | yes | +0.17 ± 0.10 |
| Copies | +2.64 ± 0.18 | **+5.22 ± 0.19** | yes | **+2.40 ± 0.13** |
| `formula` | +0.60 ± 0.28 | **+0.65 ± 0.22** | yes | **-0.47 ± 0.15** |
| `amateur` | -0.67 ± 0.36 | **+0.42 ± 0.23** | yes | **-2.00 ± 0.16** |
| `learned` | +0.65 ± 0.22 | **+0.74 ± 0.15** | yes | **-0.81 ± 0.10** |
| The three weak kinds, the mean | | | | **-1.10 ± 0.08** |
| `fcpa6` alone against five of B | | he wins **9.12 ± 1.58 less** than from the file | yes | |
| `wide-t` alone against five of B | | he wins **25.46 ± 4.24 less** | yes | |

In plain words: B believes a bit more than C that the others play like our book. Against those who do (copies) that wins a lot, against strong strangers a little, and against weak players it loses 1.10. The best bot's council plays some of the hands against weak players itself, so what is left of the loss under it isn't known from this table.
That is what lines 2 and 3 of "B on every street" ask, with the council on top, against today's best bot. **Read at 13:00 UTC: it falls there (next section), so B isn't in the next version.**

## B on the river, under the council, against today's best bot: no (read once, 27 December, 13:00 UTC, 37 of 38 blocks)

In very plain words: we let the new river thinker and today's river thinker sit in the same chair, against three kinds of weak players. The new one trusts too much that they play like our book. They don't. So it wins a little less than today's.

| B less today's river rule, both under the council | Hands | **bb/100** | Line 2 | Council open | Council shut |
| --- | ---: | ---: | --- | ---: | ---: |
| `formula` | 88,800 | **-0.33 ± 0.16** | falls (2.1 errors behind) | -0.24 ± 0.14 | -0.09 ± 0.08 |
| `amateur` | 177,600 | **-0.84 ± 0.14** | falls (6.1 behind) | -0.68 ± 0.11 | -0.16 ± 0.08 |
| `learned` | 44,400 | **-0.01 ± 0.21** | holds | +0.11 ± 0.14 | -0.12 ± 0.16 |
| **Mean of the three** | | **-0.39 ± 0.10** | falls (4.0 behind) | **-0.27 ± 0.08** | **-0.12 ± 0.06** |

- **Today's river rule stays, on all three streets.** The attackers' rows aren't needed any more and stay unread (the manager's word, 08:20 UTC).
- The first rows of the same tables, too noisy to count, say the same: -0.45 ± 0.32. Without the council the loss was 1.10 ± 0.08; the council takes about two thirds of it away.
- **Where the loss is:** two thirds of it where the council is open, that is where it knows everybody in the hand, says "play as the file does" and leaves the river to the thinker. (I had expected most of it where the council is still shut. That was wrong.)

**The one form that is left, "B while the council is shut, today's rule with the council's guess (`hands=posterior@river`) while it is open".** Nothing of it is built. The shut part is from these rows, what the guess wins where it is open from `../council_guess/README.md` (on `main`; the same three kinds, other cards):

| Against today's best bot | Weak tables, the mean of the three | Strong strangers |
| --- | ---: | ---: |
| B while the council is shut | -0.12 ± 0.06 | at most +0.31 ± 0.09 (`outside`) and +0.17 ± 0.10 (`stranger`), as without the council |
| The council's guess while it is open | +0.13 ± 0.04 | +0.00 ± 0.02 |
| **Both** | **+0.01 ± 0.07** | **about +0.2 to +0.3** |
| The guess alone, without B | **+0.13 ± 0.04** | +0.00 ± 0.02 |

**This machine's judgement: don't build it for the next exam.** Beside the guess alone, B would win 0.2 to 0.3 among strong strangers and lose 0.1 at weak tables. That is too small for the exam to see on either side, and the guess alone already has the part that is proven.

Print: `results/every-weak.txt`. All rows that were read, of all four machines: `results/every-weak.tar.xz`.

## B on every street: no (read once, 27 December, 06:19 UTC, when all 280,000 hands were there)

In very plain words: thinking B's way is good on the last card and bad before it. B pays for every step away from the book. Before the last card the pots are small, so a step seldom seems worth its price, and B stays too close to the book. The way our best bot thinks there today is better.

**B on the flop and the turn loses 1.26 ± 0.27 against `known=0.01` there,** with B on the river in both bots and the best bot's council on both. The rule asked for at least 2.5 errors ahead; it is 4.6 behind.

| `every` more than `river`, among five of the outside bot | bb/100 |
| --- | --- |
| **Everything** | **-1.26 ± 0.27** |
| Moves on the flop | -0.42 ± 0.07 |
| Moves on the turn | -0.82 ± 0.11 |
| Moves on the river (the same way to think, other hands come there) | -0.01 ± 0.24 |
| First half of the sessions, second half (two machines) | -1.52 ± 0.38, -1.00 ± 0.38 |
| Chips on the same hands, a check | +3.0 ± 4.3 |

- **So `river` counts from here on:** B on the river alone, with today's rule on the flop and the turn, is read against today's best bot at the three weak tables and against both attackers (lines 2 and 3 below). **`every d` is no longer needed at the weak tables,** and its rows there stay unopened. For the attackers `every` was played in one
  run with the others and isn't read either.
- The loss is on both streets that B was new on, so it isn't luck on the river. Why it loses there is a guess: 4 big blinds of price suit river pots. A price that grows with the pot, or a small one before the river, wasn't tried. The plan said no new heat, and that stands.
- The error is larger than practice said (0.27, not 0.15 to 0.2): a few big pots make most of it. It doesn't matter here. For the weak tables the spread is looked at again, alone.
- Rows: `every/anchored-1/` here (sessions 0 to 6,999) and `docs/research/runs/anchored/every/pluribus-yardstick-1/` on that machine's branch (7,000 to 13,999). Print: `results/every-outside.txt`.

### The plan (written on 27 December at 03:00 UTC, before any counted hand)

In very plain words: B is good on the last card. Our best bot also thinks on the two streets before it, and there it still thinks the older way. Should it think B's way there too?

**What is built.** `anchor=HEAT` now also works on the flop, and on a turn that stops at the river card (`engine/crates/search/src/flop/near.rs`). The rounds are the river's: file x e^(value / heat) against the mean of the values so far, a price of heat times the distance from the file at each own decision,
and a stop when half of what both could still win, prices taken off, is under `stop=`. Off unless named.

| Name | Flop and turn | River |
| --- | --- | --- |
| `D`, today's best bot | `known=0.01` | `known=0.01` |
| **`river`**: `D` with `&anchor=4&floor=0.0001` | `known=0.01` | B |
| **`every`**: the same without `known=0.01` | B | B |

- **B's leaves need nothing else.** Behind a leaf the look ahead lets both play the file, and there the price is 0, so nothing has to be taken off a leaf's value. The other player still picks among his four ways to play on, as in `D`, and pays nothing for the pick: it is there so that the search doesn't trust its leaves too far, it isn't a move.
- **`known=0.01` doesn't stay beside B,** because B on the river was chosen and confirmed without it. The low floor does its work: a move that the file never makes is dear. In one name together, `known=` is the flop's and the turn's, `anchor=` the river's.
- **No new heat.** 4 big blinds, as on the river.
- **What it may cost:** the flop's pots are small beside 4 big blinds, so B stays very near the file there, and what `D` wins on the flop by going further may be lost. That is what the row at `outside` asks.

**Checked before any row:**

| Check | |
| --- | --- |
| Old names play as before | D's practice hands give the mark of all machines (`ce0ac6116b03`). `D`, `C`, `D2` and river B give the same values digit for digit as this branch's engine of yesterday, 80 hands each |
| On a river the new solver and the river's own, which is tested against counts by hand, find the same play | at heats of 0.2, 1 and 4 big blinds, within 0.005 wherever hands come; the measure of what is left to win agrees to 5 digits |
| A very large heat is the file, a small one is near the ordinary solve | flop, turn and river, with and without picks at the leaves |
| Beside `known=` it is the river's alone | flop and turn digit for digit those of `known=0.01` |
| Two machines play the same | twenty sessions of `outside` (6,980 to 6,999) came out the same digit for digit here and on `pluribus-yardstick-1` |
| All tests of `search` and `exam` | 506 pass, none fails (14 slow ones run on demand, as before) |

**How it is measured.** `forks` with two bots in one chair (`more:every than river`), both under the best bot's council, word for word as it sat its exam (`../exam/thinker/FROZEN_EVERY_STREET.md`, without the mend for very big raises): the same hands, both asked at every decision, and each difference priced by playing on, with our own cards and
the others' averaged (`--ways all`). Pots under 40 big blinds at the flop are looked at less often and count for more; nothing on average. Programs: `programs/every.sh` plays, `programs/every.py` reads (tests beside it).

| Row | Seed | `HANDS` | `WHOLE` | `PAIRS` | `ARMS` | Sessions that count | Who plays them |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `outside`: among five of the outside bot | 1,319,471 | 20 | 40 | 300 | `every river` | 0 to 13,999 | this machine to 6,999, `pluribus-yardstick-1` from 7,000 |
| `formula` | 1,319,472 | 300 | 40 | 300 | `every d`, and again `river d` | 0 to 349 | `quick-bot-1` |
| `amateur` | 1,319,473 | 300 | 40 | 300 | the same two | 0 to 449 | `quick-bot-1` |
| `learned` | 1,319,474 | 300 | 40 | 300 | the same two | 0 to 119 | `quick-bot-1` |
| `fcpa6` | 1,319,475 | 20 | **0** | 100 | `every river d` | 0 to 799 | `cheaper-safety-1` |
| `wide-t` | 1,319,476 | 10 | **0** | 100 | `every river d` | 0 to 399 | `cheaper-safety-1` |

- **The attackers have to be looked at in every hand (`WHOLE=0`).** They win in pots that are small at the flop. In practice `wide-t`'s figure went up and down by 446 from one session of 10 hands to the next with `WHOLE=40`; with every hand looked at it was about 73 in C's row. The council is a stranger to an attacker and
  keeps no notes, so short sessions lose nothing.
- **The weak kinds** (error of at most 0.15 on the mean of the three, asked for by the manager): in practice a session's figure spread by 5.7 at `formula`, 6.2 at `amateur` and 1.8 at `learned`, at 78, 55 and 64 core seconds a session. The numbers above bring the mean's error to 0.15 in the shortest time. Both rows together are
  about 34 core hours: 8.5 hours of one machine. Three share them: `quick-bot-1` from session 0 upward, `pluribus-yardstick-1` from the top downward once its half of `outside` is in, this machine from the middle (175, 225, 60) upward once its own is.
- Twelve practice sessions a kind say little about a spread. **So the spread, and only the spread, may be looked at in the real rows** (`programs/every.py spread`, which prints no gain), and the numbers that count may then be raised before anything is read, never lowered.
  - **Looked at so at 06:22 UTC, on the first 50 sessions a kind of `river d`:** 4.2 at `formula`, 5.3 at `amateur`, 3.2 at `learned`. With the numbers above that is an error of 0.147 on the mean, so they stay. The row `outside` ended with twice the spread of its practice, so the spread is looked at once more when all
    sessions are there; if the mean's error is above 0.15 then, more are played before anything is read.

**The rule, the manager's, word for word:** at `outside` B on every street at least 2.5 errors ahead of D with B on the river alone; no weak kind 2 errors behind (with the council on top as in the best bot); the attackers fcpa6 and wide-t win no more by 2 errors. If flop and turn don't win: B on the river alone goes into the next version.

- **Changed at 03:30 UTC, before any row of a weak table or an attacker was opened (the manager's word):** the last two lines are read **against `d`, today's best bot,** and no longer against `river`. The reason: B was only ever held against the plain file and the older river search, while what it would replace is
  `known=0.01`, and on this page's own choosing rows B is about 1.2 behind that at the three weak tables without the council (`amateur` -2.34 ± 0.54, found by `claude/exam-thinker-1`). In full:
  1. `outside`: `every` at least 2.5 errors ahead of `river`. Read once, when it is whole. If it holds, the rows of `every` count below, if not those of `river`.
  2. No weak kind 2 errors behind `d`, **and the mean of the three kinds isn't 2 errors behind either**: one noisy kind can hide a small loss, the mean can't so easily.
  3. `fcpa6` and `wide-t` win no more from it than from `d` by 2 errors.
  4. The one that counts and holds 2 and 3 goes into the next version. If `every` wins at 1 and falls at 2 or 3, `river` is read by 2 and 3 in the same way (this machine's proposal, the manager's yes at 03:35 UTC, before anything was read). If neither holds them, today's rule stays on all three streets.
- The weak kinds and the attackers are read when all of them are whole. **Changed at 08:20 UTC, before that reading (the manager's word):** line 2 is read alone as soon as the three weak tables are whole. If `river` falls there, today's river rule stays and the attackers' rows needn't be finished.
- **Seen too early (08:21 UTC, this machine's mistake):** while looking up what a row holds, ten sessions of `learned` (90 to 99, of 120) were on the screen with their gains. No rule and no number of sessions was changed after that, but for this one table "nothing was looked at" isn't true any more.
- **Beside it, deciding nothing (asked for by the manager at 08:20 UTC):** the same figure split into the decisions where the council was open and those where it was shut. The rows don't hold that, so sessions have to be played again with `OPEN=1` (`forks --open`, off unless named).
  `every.py split` refuses a session that doesn't come out the same as the counted one, digit for digit.
- `odd` must be 0 everywhere.
- **What it can't see:** a gain under about 0.4 at `outside`. A "no" then means "not shown", and the bot with B on the river alone is the safer choice anyway.
- Practice for time and spread, never counted: seed 1,319,480, 8,240 hands at `outside`, 3,600 at each weak kind, and the attackers. Its gains were on the screen in the first 320 hands and say nothing (outside +1 ± 4); of the others only time and spread were looked at.

### The weak tables again (written on 27 December at 09:10 UTC, before any hand of it was played)

**The first rows of the three weak tables were whole at 08:46 UTC and weren't read, because their error is 0.32 on the mean.** 0.15 is what was promised. One session of `amateur` alone makes 83% of that table's spread and one of `formula` 51%. The reason: with `WHOLE=40` a hand with 2 big blinds in the pot
at the flop is looked at once in 20 times and then counts 20 times. When such a hand grows into a big pot, it drowns everything else. Twelve practice sessions didn't show it. (Looked at for this: only how far each session is from the middle, without its sign.)

- **So the weak tables are played again, and only the new rows count for line 2.** The rule itself stays: no weak kind 2 errors behind, and the mean of the three not 2 errors behind either. The first rows are printed beside it afterwards and decide nothing. So the ten sessions of `learned` that were seen too early don't count either.
- **New: `WHOLE=10`, so no hand counts more than five times.** In four practice sessions with every hand looked at, 5, 10, 20 and 40 were about equally good for the time they take; the small numbers have no rare giants.
- **Twice as fast in thinking:** the two bots play the same flop and turn, so each is solved once for both (`forks --share 1`). A counted session came out the same digit for digit with it and without. 100 pairs of play-outs in place of 300: they are 2 to 5% of the noise.
- **The split by whether the council was open is in the same rows** (`--open 1`).
- Seed 1,319,477: `formula` sessions 30,000 to 30,303, `amateur` 10,000 to 10,607, `learned` 20,000 to 20,151, 300 hands each, in 38 blocks of about 17 minutes (`programs/blocks.sh`). Expected error on the mean: 0.15 to 0.17.
- **Read once: when all 38 blocks are there, or at 13:00 UTC with the whole blocks that are there then,** whichever comes first (`every.py again whole` or `so-far`). The hour is fixed whatever the spread is. **Changed at 09:53 UTC, before anybody had seen a row (the manager's word):** it was 12:10 UTC, and the
  helpers started 45 minutes later than planned. "Whole blocks only" is new too.
- **Beside the rule's figure, deciding nothing (the manager's word, 09:53 UTC):** the split open and shut for each kind, and one line for "B while the council is shut, today's rule with the council's guess (`hands=posterior@river`) while it is open", as far as the rows allow it: they give the shut part. What the guess wins where it is open
  isn't in them.

| Machine | Its blocks, in this order (skip what another machine has pushed) |
| --- | --- |
| this one | 0, 1, 2, ... |
| `pluribus-yardstick-1` | 37, 36, 35, ... |
| `quick-bot-1` | 18, 19, 20, ... |
| `cheaper-safety-1` | 17, 16, 15, ... |

### Could the council's notes choose the river's rule? (thought through on 27 December before the rows were read; nothing is built)

**Yes, and it is little code. By the rows read since, it would mend about two thirds of the loss (0.27 of 0.39), and what is left isn't worth it now: see "B on the river, under the council".** The idea is the manager's: B while nobody still in the hand is taken for weak, today's rule (`known=0.01`) otherwise.

- **The question can be asked already.** `Council::opens` says at any decision whether everybody still in has paid (each of them is taken for weak) and enough hands are counted. It moves nothing and is quick. The word `hands=` of `both:` (off in our best bot) asks it the same way.
- **What would be new:** a third word of `both:`, say `river=B|C`, which holds two searchers over the same file, equal but for the river. At a river decision that the council leaves to the searcher, it asks `opens` and takes C if the answer is yes, B if not.
  Both must be asked with the notes as they were when the hand began, so that the bot stays the same for all of its hands. Off unless named. Tests: with B = C it is today's bot move for move; with a council that never opens it is `river`.
- **Why it can't mend all:** where the council is still **shut**, early in a session or with one weak and one unknown player in the pot, this choice plays B, as `river` does. That is the -0.12 ± 0.06.
- **What would reach further: a softer question.** The notes hold a leaning towards "weak" long before anybody has paid. "C as soon as one player in the hand leans to weak" would switch earlier. It needs a new number (how much leaning), and that number has to be chosen on other seeds than it is judged on.
- **The default is a choice between two small things.** Without the council, B is +0.31 ± 0.09 (`outside`) and +0.17 ± 0.10 (`stranger`) against C among strong strangers, and -1.10 ± 0.08 at the weak tables. So while nothing is known, C is the safer default, and "B only once everybody still in looks strong" is the other form worth a look.
  It gives up a part of +0.31 at most.
- **An opponent who pretends:** whoever plays weakly on purpose gets C instead of B. Both hold against `fcpa6` and `wide-t`, so he gains little by it. It must be measured all the same.

**What it could win at most: about 0.3 at `outside`.** That is small beside the other work.

## Answer 4: attackers

**Both attackers win less from C than from the plain file.** The attacker sits alone among five seats of the bot and knows how it plays, its thinking included. The line was at most +3.5 more, 2 errors counted. Read at 07:20 UTC.

| Attacker | Hands | He wins more from C than from the file | Chips on the same cards, as a check | Line held |
| --- | --- | --- | --- | --- |
| `fcpa6` | 12,000 | **-5.49 ± 1.83** | -4.38 ± 5.48 | yes |
| `wide-t` (bets sizes the file doesn't know) | 8,000 | **-27.91 ± 2.58** | -37.78 ± 7.35 | yes |

He gets something from C's extra folds (+7.75 and +9.86) and loses more to its checks, calls and raises. `odd` is 0. Today's search wasn't played here, so this doesn't say that C is better than today's search against attackers, only that a river search with this rule opens no hole that these two find.

## How many holes does the rule leave open? (big-tree, 08:41 UTC)

The request of `claude/weak-seats-1` (`../strong_guess/README.md`, "The split"), played here word for word because this machine has the file: an attacker who knows our play exactly and answers best with every hand, on the river, among five of the outside bot (seed 1,319,211, 4,500 hands, 407 rivers). "Holes": how much of what the plain file gives him beyond today's search is still there.

| Our river | He wins more than from `known=0.01` | Holes left | In the lab, on a small file |
| --- | --- | --- | --- |
| The plain file | +14.6 ± 1.7 | 100% | 100% |
| **C**, `known=0.01` | 0 | **61%** | 59% |
| `known=0.01&only=rest`: rare folds, calls and checks held back | -2.1 ± 0.7 | 55% | 48% |
| **`known=0.01&only=raises`: rare bets and raises held back** | **-13.5 ± 2.4** | **25%** | 24% |
| Today's search | -22.6 ± 1.7 | 0% | 0% |

So big-tree says the same as the lab file: this attacker lives mostly from the folds and calls that C forbids, and the leak of today's search is in the bets. Holding back only the bets closes three quarters of the holes. On the same rivers `only=raises` wins as much from the outside bot as C does (-0.02 ± 0.55; so few rivers can't say more). `results/attack-big-tree.txt` has everything the program printed.

Beside `fcpa6` and `wide-t` (above), who find nothing in C: they know the bot too, but they try few moves and look only a little ahead. This one is stricter, on the river alone.

## If the guess gets better one day: which form can use it?

All three can take it in without new code: the guess of the others' hands goes into the solve at one place, and A, B and C begin only after it. They differ in what they do with it. Practice hands only (310 rivers among five of the outside bot, seed 1,319,467, never counted), with a perfect guess, the others' true hands:

| With the others' true hands | More than today's search | More than the same without the form |
| --- | --- | --- |
| Today's search | +3.57 ± 0.88 | |
| A, step, heat 1 | +6.04 ± 1.97 | +2.48 ± 1.94 |
| B, anchor, heat 1 | +4.00 ± 0.91 | +0.44 ± 0.27 |
| C, known | +2.16 ± 0.98 | **-1.41 ± 0.59** |

- **C is a brake for a bad guess.** With a perfect guess the moves the file hardly makes begin to pay, and C forbids them. So C has to be measured again whenever the guess is changed, and loosened (a smaller share than 1 in 100) or dropped if the guess becomes good.
- **B gives way by itself:** it leaves the file when that pays more than it costs. By this little practice it is the form that would keep the most of a better guess at the least risk.
- **A trusts the file twice,** for the others' hands and for their next moves. A better guess of the hands mends only the first. That is why it wins the most here and loses at `amateur`.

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

**C. Known** (added at 04:12 UTC, "Changed on the way"): today's search as it is, but a move that the file makes less than 1 time in 100 with that hand isn't played; its share goes to the hand's other moves. `known=0.01`. The plainest of the three.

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
- **04:12 UTC, the choosing seed is playing at the outside bot's table and none of its figures has been looked at: a third candidate, C (`known=0.01`).** The manager asked for it after answer 1. It is played on the same rivers of the choosing seeds at all six tables, and is under the same rule as A and
  B: out if it is behind the file by 0.5 or more at one of the five other tables; the chosen one is the highest at the outside bot of what is still in; the stop counts it too.
- For the same reason as the first point `amateur` is played first of the five other tables when choosing. It is where the quick thinker lost most. The rule stays as it was.

- **05:09 UTC, before any confirming seed was opened: C is confirmed first and alone.** The manager asked for it, with an answer by 08:45 UTC, because C may go into the version that sits the exam. A and B were stopped after 750 of their 2,000 table numbers at the outside bot's table; they weren't read, and go on afterwards.
  - C goes from its +0.88 ± 0.15 on the choosing seed straight to the confirming seeds, without the five other tables of the choosing step: the confirming seeds ask the same question more strictly. **The rule for a yes stays word for word.**
  - The outside bot's table keeps its 4,000 table numbers (1,319,443). The five others get 1,000 each instead of 2,000 (1,319,444 to 448): in practice C's figure over the file had an error of 0.83 at `amateur` on 40 numbers, so about 0.17 on 1,000, enough for a line at -0.5. "Too short to say" still
    allows as many again. Order: the outside bot, `amateur`, `formula`, `learned`, copies, the stranger (after its training).
  - If a form of A or B later does better, it is confirmed on the held seeds 1,319,451 to 458, at 2.8 errors, as a second try.
- **05:19 UTC, before the attackers' seeds were opened: their sizes.** `fcpa6` 600 table numbers of 20 hands (12,000 hands, 1,319,449), `wide-t` 800 of 10 (8,000 hands, 1,319,450), 100 pairs of play-outs. In practice (seed 1,319,470) 160 and 80 hands had errors of 4.5 and 5.0, so about 0.5 each at these sizes.
- **05:31 UTC, a plan beside this one: D (`full/README.md`).** The manager asked for it: `full`, the searcher of the deciding test on `claude/search-road-1`, with C's rule on the flop, turn and river, on the same hands as that test. Other machines play it; nothing here changes.
- **07:10 UTC: the attackers before the stranger.** The stranger's training was cut off after 17 of 40 minutes by a time limit of this session. It started again from the beginning at 07:20 UTC, after the attackers. No row was lost or read early.
  The figure is what the attacker wins more from five of the bot than from five of the file.
- **Said openly:** on 310 practice rivers of another seed (1,319,467) C was no better than today's search (-0.31 ± 0.55). That is 2 errors below the choosing seed's +0.88. The confirming seed decides.

- **23:28 UTC, before any of A's and B's five other tables was opened: how they are chosen and confirmed.** Choosing: `programs/choose.py`, the rule above word for word (tried on four made-up cases). It opens nothing before all six tables are whole. The outside bot's table was read at 21:29 UTC, as the stop asks for.
  - Confirming: on the held seeds, as said at 05:09 UTC, because this is a second try. 1,319,451 the outside bot (4,000 table numbers), 1,319,452 `amateur`, 453 `formula`, 454 `learned`, 455 the stranger, 456 copies (2,000 each, the plan's size), 457 `fcpa6` (600 of 20 hands), 458 `wide-t` (800 of 10).
    **Condition 1 is read at 2.8 errors,** everything else word for word.
  - Order: the outside bot first, then the five others, then the attackers. If condition 1 fails at the outside bot, the answer is no and the rest isn't played. That can't make a yes easier.
  - The seeds are used up with this. So the "one other chance" of the rule can't be played for the other way without new seeds; if it comes to that, the page asks for them.

## Checked on the way

- **C plays in a program run of its own, on the same rivers.** The file's value is the same digit for digit in both runs; today's search differs by a few chips on a third of the rivers. The reason: the test lets the file play every line that comes up less than 2 times in 1,000 (`rare`), counted over all
  settings that play together, so with more settings beside it a few more lines are solved. On the first 338 rivers that moves today's search by +0.006 ± 0.003 bb/100. Each setting is compared with today's search of its own run, and nothing here is read that finely.

## What it can't say

- Pots of three and more are the file's in both candidates. Row 1 says how much lies there.
- One strong stranger is one. The stranger of our own making is a weak player and a relative in its bet sizes.
- The attackers know the bot, but they are two programs, not the best possible answer.

## Seeds

Block 1,319,431 to 1,319,480, "anchored", in `../../seeds.json`. The rows' seeds stand above; 1,319,477 is the weak tables' second one; 1,319,461 to 1,319,470 and 1,319,480 are for practice and speed and are never counted; the rest is held. The weak players come from the exam's tuning range (1,316,700). The stranger's training uses the search road's own seeds
(1,318,913 and 1,318,914), so that it is the same kind of file as in that test.
