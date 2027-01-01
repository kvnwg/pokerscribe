# The answer book: a second book, only for playing against bad players ($0, lab files)

**Status (1 January 2027, 02:20 UTC): the files are trained and the plain files are played, unread. Part b) plays since 02:19 UTC, about ten hours.**

**Like you're five:** our robot's book was written for playing against good players. This is a second book, written only for playing against bad ones. The robot may open it only when the lock says that everybody still in the hand is a bad player. Here we ask whether such a book would be worth having at all.

## Why again

On 25 December practised files won 6 to 33 bb/100 more at weak tables as plain files ([`BOLDER.md`](../../trainer_hands/weak_seats/BOLDER.md)). As a second file behind a switch they failed for two reasons ([`two_files`](../two_files/README.md)): the gate let them play in 3 to 44% of the hands only, and the dearer price ate the gain. Both have changed: **`next`** ([`FROZEN_NEXT.md`](../../exam/told/FROZEN_NEXT.md)) is told that it sits alone, its door is open nearly always against weak players, and an open hand costs it nothing there. And behind a lock the book may be far greedier than p = 0.2.

**The question:** with `next`'s council on both, does a book practised with p = 0.5 or 0.9 win clearly more than the plain file, at weak tables whose makers it never met? (p: each other seat's chance, in every practice deal, to be a weak player.)

## p = 1 breaks the training, so it is 0.9

The trainer builds a book's average from the moves of the seats that play our own strategy while another one learns. With p = 1 there is no such seat. Tried on 31 December, 25 seconds: 21.7 million situations touched, **none with an average.** The file would be the last step of the learning and not its average. With 0.9 an average is there, but only one other seat in ten adds to it, so it is thinner than the others'. That may cost the 0.9 books something, and it isn't measured here.

## The files

The weak seats' lab ([`lab.sh`](../../trainer_hands/weak_seats/programs/lab.sh)): tree `six-mwi`, 20 card groups, 128 hands a deal, main's `practise`. 20 minutes each by the clock, on 4 cores, with nothing beside it.

| File | Who sits there | p | Seed | Judged at |
| --- | --- | --- | --- | --- |
| `base` | nobody weak | 0 | 1,322,801 | all five |
| `GR5`, `GR9` | invented players, amateurs | 0.5, 0.9 | 802, 803 | `learned`, the folk |
| `TD5`, `TD9` | learned types, doubles | 0.5, 0.9 | 804, 805 | `formula`, `amateur` |
| `GTDR5`, `GTDR9` | all four kinds | 0.5, 0.9 | 806, 807 | `gut` |
| `S` | nobody weak, other card groups, 11 minutes | 0 | 808 | the attackers' own file |

The discounts end after 27% of the rounds that I expect in 20 minutes (measured first: 14.5 million for the base, 8 to 9.5 million for the others).

**Trained from 23:20 to 01:55 UTC.** Million rounds: base 16.7, GR5 13.1, GR9 12.3, TD5 11.1, TD9 9.8, GTDR5 11.6, GTDR9 10.8, S 9.2. That is more than I had expected, so the discounts ended a little earlier than after 27% (base 23%, the books 17 to 22%). Of the situations a training touched, 52% have no average in the base, 64 to 69% in the books with 0.5 and 74 to 85% in those with 0.9 (few people get that far, and there the file plays its last step).

## How it is judged

**Only honest tables:** no book sits at a table whose makers it practised with, and the council there goes without the relative of its players.

| Table | People | The council's kinds | Cards of a) and b) | Cards of c) |
| --- | --- | --- | --- | --- |
| `formula` | 1,316,699 | T, D, R | 1,322,811 | 1,322,821 |
| `amateur` | 1,316,699 | G, T, D | 812 | 822 |
| `learned` | 1,316,699 | G, R | 813 | 823 |
| the folk | 1,317,841, 849, 859 in turn | all four | 814 | 824 |
| `gut` | 1,316,655 | all four | 815 | 825 |

- **a) The plain files,** 24,000 sessions of 300 hands a table.
- **b) `next`'s council without its planning** (without `ahead=` and `trust=`) on the base and on each book, 1,000 sessions a table.
- **c) For the better p of b): `next`'s council to the letter,** with the planning, on both, 100 sessions a table.

**What is read** is what is left of a book's gain with the same council on both files, as on 25 December: the difference of the plain files from a), and on top of it the difference of what the council wins on each. The second part is priced: every changed move is played out 60 times against the very players. That takes out most of the luck.

## The rule, written before any counted hand

1. **After b):** if the book is ahead by less than 2 bb/100 for both p, the five tables together, it ends there: **NO.** Else the p that is further ahead goes on.
2. **After c), it goes on to be built** (a word that opens the book at our first decision of a hand, if the told door is open to everybody still in) **if all of this holds:**
   - the book is ahead by at least 2.5 errors and at least 5 bb/100, the five tables together;
   - it isn't 2 errors behind at any table;
   - at the folk and `gut` together it is ahead by 2 errors.
3. Else **NO.** Each part is read once, when all of it is there. `read.py` refuses before, and no count is made longer.

**Beside it, no rule:** `fcpa6` and `trap6` against each file without a council, 100,000 deals (1,322,831): what a cheat could win who gets the book opened.

## What it can't tell

- **There is no lock here.** The book is played in every hand, also in those where the door would be shut. Among strong players that would cost a lot, and nobody sits there in this test.
- **The council's "our own file" is the file that it sits on.** So on a book it asks "is this player like the book?", and a book for weak players may look more like them than our own file does. A real one would keep asking about our own file. The share of open hands stands in the tables to show it.
- **Small files:** 20 card groups and about 0.02 rounds a situation, not `five`. The lab's base plays worse than our real file, so more may be left to win here.
- **One training of each file.** The luck of a training isn't in the errors.
- **No mend** (these files have none) and no thinking on the flop, turn and river: `next`'s council alone.
- `gut` and the folk's crowds have been used by other studies. They were never practised with, but they aren't fresh.

## Trade-offs (safeguard 1)

| Choice | What it may cost | How it is seen |
| --- | --- | --- |
| 0.9 in place of 1 | Unknown, probably little: nine of ten seats are weak | Not measured |
| 20 minutes a file, equal time and not equal rounds | The books get about 40% fewer rounds than the base, which counts against them | The rounds stand on this page |
| 100 sessions in c) | An error of about 1 to 1.5 over the five tables (a guess), so a book that is truly 5 ahead passes in half the cases only | The error in c) |

**Time** (from trials on practice cards): 2.6 hours of training, about 0.7 for a), 10 for b), 8 for c), 2 for the attackers. So about a day.

**Seeds:** 1,322,801 to 1,322,840, `answer-book` in `docs/research/seeds.json`; 840 is practice, never counted. `lab.sh` does everything (`bash lab.sh all`), from main 8bbd7b145 with `seeds.patch`, which only lets the council's room deal from these seeds.
