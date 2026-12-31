# Why does the 50-blind book lose at five `formula` once the bot thinks?

**Status: begun on 31 December 2026, 11:27 UTC, on practice cards, $0. Nothing here is an exam and nothing is adopted.** The look said no ([`LOOK.md`](LOOK.md)); this page asks why.

## What is known before the first new hand

- The new book alone is ahead there (+2.28 ± 0.36), with the thinking it is behind (-1.36 ± 1.10), with the council too it is further behind (-3.12 ± 1.26). The lab saw the same with other files (-1.69 ± 1.19).
- **From the free check's rows, split now: at five `formula` the thinking adds +3.08 ± 0.84 to the old book and -0.56 ± 0.54 to the new one.** So "it goes wrong when it thinks with the new book" (my first suspect) may be the wrong way round: the thinking mends the old book, whose moves are made for 100 blinds, and has little to mend in the new one.
- The bot thinks in pots of two after the flop and nowhere else. So what the thinking levels out lies there. **What stays is what the books do before the flop and in pots of three or more.**

## Step 1, written before its first figure

The two plain files, no thinking, no council, in one chair on the same cards, everybody with 50 blinds, every move that differs priced and sorted into three heaps:

| Heap | If my guess is right |
| --- | --- |
| before the flop | behind or level |
| after the flop, three or more in the pot | behind or level |
| after the flop, two in the pot | far ahead: more than the whole +2.28 |

Then the new book isn't good enough where nobody thinks, against this kind of player. If instead the first two heaps are clearly ahead, my guess is wrong and the thinking is the suspect again (step 2: the look's own bots, every move recorded).

3,000 sessions of 300 hands at `formula`, 1,500 each at `amateur` and `learned`; cards 1,320,800 (held for such things), sessions from 100,000 on, the practice people 1,316,672.

## Step 1, read at 11:44 UTC: my guess was mostly wrong

| New book ahead of the old, plain files, bb/100 | `formula` (900,000 hands) | `amateur` (450,000) | `learned` (450,000) |
| --- | ---: | ---: | ---: |
| **all** | **+2.41 ± 0.16** | +3.52 ± 0.23 | +7.94 ± 0.22 |
| before the flop | **-0.46 ± 0.06** | +0.72 ± 0.07 | +2.90 ± 0.10 |
| after it, three or more in the pot | +0.70 ± 0.08 | +0.06 ± 0.11 | +0.47 ± 0.08 |
| after it, two in the pot | +2.17 ± 0.12 | +2.74 ± 0.19 | +4.57 ± 0.18 |

- **Behind before the flop, as I guessed, but ahead in pots of three or more.** The two together are level (+0.24). So the books alone don't explain a loss of 1.4 to 3.1.
- **`formula` is the only kind where the new book is behind before the flop.** It is most behind where it folds a hand that the old book calls with (-1.47 ± 0.02), and it wins back a part where it does something else more often.

## Step 2, written at 11:45 UTC, before its first figure

**A new guess.** The new book is tighter before the flop, as a game with 50 blinds asks for among strong players. Against `formula` each flop that we see is worth something, and to the whole bot far more than to the plain file, because it knows these players after a while and thinks. The ruler prices a fold before the flop with the plain file's play after it, so it can't show that there; it shows as less won after the flop.

1. **How many flops does each book see at each kind?** If the new one doesn't see clearly fewer at `formula`, the guess is dead.
2. Then the look's two bots, each by itself against the plain file, every move recorded: what a flop is worth to each of them. The guess says: about the same worth a flop, fewer flops.

**Part 1, read at 11:47 UTC: the guess lives.** The plain files, 18,000 hands a kind, everybody with 50 blinds:

| In 100 hands we have a decision after the flop | `formula` | `amateur` | `learned` |
| --- | ---: | ---: | ---: |
| with the old book | 19.2 | 20.5 | 18.8 |
| with the new book | 17.3 | 18.4 | 17.1 |
| **fewer** | **-1.90 ± 0.16** | -2.08 ± 0.17 | -1.73 ± 0.17 |

A tenth fewer at every kind. At `amateur` and `learned` the new book wins enough before the flop to pay for it, at `formula` it doesn't.

**Part 2, written at 11:50 UTC, before its first figure.** 200 sessions of 300 hands at five `formula`, cards 1,320,800 from session 300,000 on, the people 1,316,672: the look's two bots, each against the plain file, every move recorded, read once when all are there (about three hours here). It is also a second look at the same question on fresh cards and other people.

- **The guess says:** after the flop both bots win about the same for each flop that they see, and the one with the new book sees fewer. Then a bot with the old book's play before the flop and the new book's after it would be the thing to try next.
- **It is dead** if the new book's bot wins clearly less for each flop (two errors). Then the thinking or the council works worse with it, and that has to be found.
- **What it can't settle:** the error of the whole difference is about 1.3 bb/100 again, so a difference of 1 for all flops together won't show.

**Beside it, the same three heaps among the strong strangers** `mwi50` and `odd50` (360,000 hands each, plain files): if most of the new book's lead there is made before the flop, the old book's play before the flop would give that lead away.

**The strangers and the council's flops, read at 12:41 UTC** (the whole bots began at 12:40 and need until about 16:00):

| New book ahead of the old, plain files, bb/100 | `mwi50` | `odd50` |
| --- | ---: | ---: |
| **all** (360,000 hands each) | **+3.29 ± 0.26** | **+4.44 ± 0.24** |
| before the flop | +0.66 ± 0.07 | +2.31 ± 0.08 |
| after it, three or more in the pot | -0.02 ± 0.04 | +0.03 ± 0.03 |
| after it, two in the pot | +2.64 ± 0.24 | +2.10 ± 0.22 |

- **Among strong strangers the new book's play before the flop is worth about 1.5,** and that is all of its lead that the thinking had left there (+1.53 ± 0.56). So the old book's play before the flop would be right at most where the council knows that the others are weak, and never as a rule for 50 blinds.
- **The council makes the gap in flops smaller, it doesn't close it:** with it the bot sees 19.4 flops in 100 hands at `formula` with the new book and 20.6 with the old one, 1.15 ± 0.21 fewer (18,000 hands).

## Step 2, read at 16:49 UTC: the loss is real, and it is on the flop

60,000 new hands, other people, the look's two bots each against the plain file (`five`):

| Five `formula`, 50 blinds, bb/100 | with two books | with one | Difference | The look had |
| --- | ---: | ---: | ---: | ---: |
| **all** | +32.53 ± 1.51 | +35.50 ± 1.44 | **-2.98 ± 1.48** | -3.12 ± 1.26 |
| before the flop | +9.96 ± 0.62 | +10.15 ± 0.60 | -0.19 ± 0.64 | -1.00 ± 0.60 |
| **flop** | +13.90 ± 0.73 | +16.45 ± 0.79 | **-2.55 ± 0.71** | -2.54 ± 0.68 |
| turn | +6.18 ± 0.70 | +6.53 ± 0.66 | -0.35 ± 0.71 | +1.11 ± 0.78 |
| river | +2.49 ± 0.64 | +2.38 ± 0.55 | +0.11 ± 0.70 | -0.69 ± 0.51 |

- **The same twice, on cards and people that have nothing to do with each other.** Both together: -3.06 ± 0.96 in all, -2.54 ± 0.49 on the flop. The flop was only a hint in the look; now it is a finding.
- **My guess about fewer flops is half of it at most.** By its own rule it isn't dead: a flop is worth 0.07 ± 0.06 blinds less with the new book, which is one error. But a tenth or a twentieth fewer flops would cost on every street alike, about 0.9 on the flop, and there are 2.5.
- **It is in pots of two (-1.52 ± 0.56) and of more (-1.03 ± 0.53),** and the bot thinks only in the first. So the thinking isn't the cause, and my first suspect in [`LOOK.md`](LOOK.md) was wrong.

**Split afterwards, so hints:**

| On the flop | with two books | with one | Difference |
| --- | ---: | ---: | ---: |
| nobody has bet yet | +10.15 | +11.94 | -1.79 |
| of it: a bet that the plain file wouldn't make | +8.12 ± 0.45 | +9.86 ± 0.53 | **-1.74 ± 0.42** |
| of it: a check where the plain file would bet | -1.56 ± 0.15 | -0.64 ± 0.10 | **-0.92 ± 0.17** |
| of it: a bet that the plain file sometimes makes | +2.82 ± 0.20 | +2.08 ± 0.18 | +0.74 ± 0.25 |

The gap isn't in the first 50 hands of a session. So it isn't that the bot learns more slowly who sits there.

## Step 3, written at 16:52 UTC, before its first figure: is it the council's check against our own file?

**The guess.** The council bets where every kind of weak player model says that it gains, *after weighing what the bet would cost against copies of our own file* (`hedge=0.3`). With the old book these copies play a game for 100 blinds, and at 50 they defend badly: the attacker fcpa6 takes twice as much from them. A bet looks cheap against them. The copies of the new book defend well, so the same bet looks dear and is made less often. Then the old book is bolder by accident, and boldness pays at a table of weak players.

**The test:** the council alone, without the thinking, on both books, with the check as it is and with the check off (`hedge=0`), on the same cards. Only the moves before the flop and on the flop are looked at.

- **The guess holds** if the new book is behind on the flop with the check and that gap is clearly smaller without it (two errors between the two gaps).
- **It is dead** if the gap is as large without the check. Then what is left is the council's own first move: it only leaves the book's move for a clear gain, and the two books' own moves differ.

This is about the cause. A council without its check isn't proposed: the check is a part of what keeps the bot safe.

**Size, fixed at 16:59 UTC:** 250 sessions of 300 hands, new cards and new people again (sessions 400,000 to 400,249), read once when all are there, about 20:30 UTC. **The figure that decides is the flop where nobody has bet yet,** because the gap sits there and the check bears on bets: the gap between the books with the check, less the gap without it. The whole flop stands beside it.
