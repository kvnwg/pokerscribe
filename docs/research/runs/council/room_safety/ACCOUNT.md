# Can the account book more of what a player loses? ($0, on paper)

**Written on 25 December 2026, 10:03 UTC, for the manager's question of 09:22. Mostly no. Two thirds of what weak players give away is never booked, but nearly all of that is in hands whose cards nobody ever sees, and there a faker could be booked for losses he didn't have. One small change is sound: it books about a quarter more.** Nothing was changed or played by a council.

| Big blinds in 100 hands, for one weak player | formula | amateur | learned | mean |
| --- | --- | --- | --- | --- |
| Gifts less gains, as the account counts them, all hands | 26.7 | 18.4 | 35.3 | 26.8 |
| **Booked today** (cards shown) | 8.7 ± 1.5 | 8.7 ± 2.2 | 9.6 ± 1.9 | **9.0** |
| Not booked: **the player folded in the end** | 14.0 | 5.3 | 20.5 | **13.3** |
| Not booked: another player folded last | 3.8 | 3.6 | 4.4 | 3.9 |
| Not booked: we folded last | 0.2 | 0.8 | 0.8 | 0.6 |

40 tables a kind, 100 hands, our plain file with five weak players, 60,000 hands of theirs. By the plain sum of all their moves, the good ones too, they lose 17, 8 and 33, on average 19.6.

## Four ways to book more

| Way | Can a faker use it? | What it brings, in 100 hands |
| --- | --- | --- |
| **Hands without shown cards, by the average over the hands a player could hold** | **Yes.** He makes the odd move only with hands for which it is cheap | Not sound |
| The same, by the least it can have cost: who limps so often must limp with some bad hands | No | 1.0, and today's account already books 1.9 before the flop |
| Shown hands count more when we would often have folded (divided by the chance that we stay in) | No | 0.3 |
| Moves that our file makes with a chance above 5% | | Nothing to book: there the weak players do better than our file's average, not worse |
| **Shown hands, but a gift is the difference to the average of our file's moves, not to the worst of them** | **No** | **2.4: from 9.0 to 11.4** |

- **Why the average fails.** Somebody who limps first in with the best 30% of hands pays about 0.09 big blinds a limp. The average over all hands says 0.38. So he would be booked four times what he paid. Calling a raise with the best fifth of hands is worse: he pays 0.2 a call at most, and the average says 0.8 to 1.1.
- **Why the last one is safe.** The move is still one that is worse than everything our file does with that hand, and the cards are still shown. Only the size changes: what he truly lost against playing like our file. His best other move is worth at least that much, so on average he never pays less than is booked.
- **The holes of today's account stay:** the figures suppose that everybody plays on by our file, also the faker.

## What it would mean for the price

An account gets 9.0 in 100 hands and 2.5 from the credit (7.5 in a session of 300). Once everybody else is known not to be one of ours, an open hand costs the plain price. So on paper it pays for this many open hands in 100, for one player:

| Price | Today's book | With the last way |
| --- | --- | --- |
| 0.24 | 48 | 58 |
| 0.15 | 77 | 93 |
| 0.10 | all | all |

**So the price matters more than the book.** At 0.10 the account pays for every hand without any change, at 0.15 it nearly does with the new book, and at 0.24 nothing helps enough. That is the second round's question.

**A faker who knows all this** makes one hopeless call on the river, for example. It is always shown, so all of it is booked already today. For him a better book changes nothing, and that is why the price has to cover the whole loss of an open hand.

**What I haven't looked at:** early in a session the price counts for everybody who may be one of ours, so a hand costs up to five times as much until the others are known. At weak tables that may eat a good part of the credit.

## My proposal

The last way as one more word for the lab build (`books=plain`), played beside the chosen version when it gets its new price. Not before the second round and not in its place. It doesn't change what an open hand loses, so the strikes stay as they are, but the accounts behind the best trick have to be read again.

## The programs

`account/books.diff` (on top of the lab build with P: `PEOPLE=1 bash build.sh`) has the program `books`. Seeds 1,317,955 and 1,317,956, weak tables 1,316,696 (practice). `account/where.py` and `account/least.py` read the rows, `account/reading.txt` has all figures. A move was played out 100 times, the calls before the flop 2 times 8,000.
