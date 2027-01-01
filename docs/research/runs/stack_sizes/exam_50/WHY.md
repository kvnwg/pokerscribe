# Why does the 50-blind book lose at five `formula` once the bot thinks?

**Status: all four steps are read (1 January 2027, 19:59 UTC), on practice cards, $0. Nothing here is an exam and nothing is adopted. Today's best bot loses with the new book as well (-2.54 ± 1.25, step 4 at the end), so it stays out.** The look said no ([`LOOK.md`](LOOK.md)); this page asks why.

**The answer so far:** the loss is real (-3.06 ± 0.96 in two counts) and it is on the flop (-2.43 ± 0.39 in three). **With the book for 50 blinds our bot bets less there, and at a table of `formula` players betting pays.** About half of the gap stays when the council's check against copies of our own file is off; split afterwards, that half looks like the new book's own calmer play. The other half is probably the check, but that isn't proven: 1.2 errors where I had asked for two. It isn't the thinking and it isn't slower learning, and fewer flops can be about a third of it at most. I found no fault in the book: it is ahead among strong players and too polite against this one kind.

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

## Step 3, read at 20:18 UTC, written at 20:21 UTC: not decided by its own rule, about half of the gap

75,000 new hands, all 250 sessions, read once. The council alone, each form against the plain file (`five`), bb/100:

| Five `formula`, 50 blinds | with the check: new book, old book, gap | without it: new book, old book, gap | The gap's change |
| --- | ---: | ---: | ---: |
| **flop, nobody has bet yet (decides)** | +9.98, +11.65, **-1.67 ± 0.53** | +12.14, +12.97, **-0.83 ± 0.58** | **-0.84 ± 0.70** |
| the whole flop | +13.83, +16.07, -2.24 ± 0.65 | +16.83, +17.67, -0.84 ± 0.69 | -1.40 ± 0.83 |
| flop, somebody has bet | +3.85, +4.42, -0.57 ± 0.41 | +4.69, +4.70, -0.01 ± 0.36 | -0.56 ± 0.47 |
| before the flop | +9.94, +10.12, -0.18 ± 0.53 | +11.81, +12.65, -0.84 ± 0.61 | +0.66 ± 0.76 |

- **The first half of the guess holds:** with the check the new book is behind on the flop, and that for the third time.
- **The second half isn't shown.** Without the check half of the gap goes, but that is 1.2 errors where two were asked. So neither "it holds" nor "it is dead". To see a change of this size at two errors takes about three times the hands.
- **Against the guess:** before the flop the gap goes the other way (within its error). Both streets together, the gap is -2.43 ± 0.82 with the check and -1.68 ± 0.88 without.

**Split afterwards, so hints.** The flop where nobody has bet yet:

| The gap between the books | with the check | without it |
| --- | ---: | ---: |
| a bet that the plain file wouldn't make | -2.07 ± 0.43 | -1.01 ± 0.45 |
| a check where the plain file would bet | **-1.28 ± 0.12** | **-1.56 ± 0.15** |
| a bet that the plain file sometimes makes | +1.10 ± 0.19 | +1.25 ± 0.23 |
| another size | +0.80 ± 0.17 | +0.65 ± 0.20 |
| two in the pot, all of it | -1.33 ± 0.33 | +0.23 ± 0.38 |
| three or more, all of it | -0.35 ± 0.40 | -1.06 ± 0.43 |

- **The second line looks like the new book itself.** It checks where the old one bets, with or without the council's check. The council only leaves the book's move for a clear gain, so a small one stays lying.
- **The first line and the pots of two are where the check seems to work:** there the copies of the new book defend well, and the bet looks dear.

**What the check costs, seen beside it.** Without it both bots win more at this table, before the flop and on it: +4.87 ± 0.83 with the new book, +4.13 ± 0.74 with the old one. That is no reason to take it out. It is there for the tables where somebody only looks weak, and no such player sat here.

## What follows

1. **I see nothing to mend in the book, and wouldn't buy another one for this.** Another good book for 50 blinds would probably be calm in the same places.
2. **The old book is ahead here by an accident:** it plays a game for 100 blinds, so it bets more than is right with 50, and at this table more is better. Among strong strangers the old book as a whole is 3.3 to 4.4 behind the new one (plain files).
3. **Boldness against weak players is the council's work, not the book's.** The look's bot was that of 30 December. Since then our best bot, where it sits alone, has a council that dares far more, and one that dares more again waits for the next exam. **A bolder council should need the accident less,** so the gap should shrink with it. That can be asked for $0, and it is the bot that would really sit there.

## Step 4, written at 20:37 UTC, before its first figure: does today's best bot still lose with the new book?

**Why ask.** The look seated the best bot of 30 December. At a table of five weak players it is today's best bot that sits, since nobody else there is ours, and its council dares far more and plans ahead. If the old book is ahead only because it happens to be bold, a bolder council should need it less.

**Why it couldn't be asked before:** two bots that plan soon play different hands, and one hand is off by 10 to 20 blinds, so counting chips would take millions of hands. **There is a sharper ruler now,** made on claude/council-judge-1 for more dice: both bots sit behind one chair, one of them moves, and wherever the other would move differently both moves are played on over the same deals against the very players at the table. I made a copy that takes two books, 50 blinds and also the decisions where the council is shut ([`why/two_books.rs`](why/two_books.rs)). The engine is untouched. If the bot with the new book moves on in these deals, the prices add up to the whole difference, not only to its first order. Two things are left out: for today's bot it plays on without its plan (with it a price takes 10 seconds instead of one), and it plays on by the notes it had when the hand began.

**That ruler hasn't been checked against anything yet, so it is checked first, on the bot of 30 December's council** (five `formula`, 50 blinds, cards 1,320,800, people 1,316,672, 100 deals a price):

1. **The same bot with other dice** (120 sessions of 300 hands) has to read 0 within 2.5 errors.
2. **Both ways round** (300 sessions, the same ones): the old book moves at the table and the new one plays on, and the other way. Both measure the same difference, so they have to agree within 2.5 errors.
3. **Beside it, no bar:** its gap next to what is known, -3.06 ± 0.96 for the whole bots, -2.43 ± 0.82 for the council alone up to the flop.

If 1 or 2 fails, the figure for today's bot isn't read before the reason is found.

**Then today's best bot's council** (told that it sits alone, with its plan), 240 other sessions, 64 deals a price, the old book moves at the table. By a trial of 240 hands the error will be about 1.

- **The book can be asked again** if the gap, error included (1.96), is better than -2: the exam's own line for one weak kind.
- **It stays out** if that fails and the gap is 2 errors or more behind.
- **Otherwise it isn't decided.** Then 240 more sessions are played once, and all 480 are read by the same lines with 2.2 errors instead of 2 and 1.96.

**What it can't say:** nothing about the other weak kinds, and nothing about the thinking beside the council. A yes here only opens the question again; the book would still need its whole exam.

**Paused at 20:39 UTC, two minutes after its start,** before its first block was whole: the manager needs this machine for the library of small files ([`../../strong_map/library/README.md`](../../strong_map/library/README.md)) and calls the question of the 50-blind book closed for now. No figure exists. It is about seven hours of this machine, `why/night.sh`, whenever there is time.

**Goes on since 1 January 2027, 02:58 UTC:** the library is done and the machine is free. Nothing in the rule above is changed. All of it is there at about 10:00 UTC; it stops at once if something more important comes.

**Paused again at 03:12 UTC** with one block of its first check played and nothing read: the manager's next question goes first ([`HELPS.md`](../../strong_map/library/HELPS.md)). The rule stays as it is.

**Goes on since 1 January 2027, 08:17 UTC:** that question is answered. The rule is unchanged, nothing has been read, and the block that was played counts. All of it is there at about 15:30 UTC.

**The ruler passes its check (read once at 13:09 UTC, when its last block was there).** Its bot is the one of 30 December; bb/100 that the new book is ahead of the old one, one of it among five `formula`:

| | Sessions | New less old |
| --- | ---: | ---: |
| 1. The same bot with other dice: has to be 0 | 120 | -0.41 ± 0.86 |
| 2. The old book moves, the new one plays on | 300 | -2.52 ± 0.77 |
| The other way round | 300 | -2.06 ± 0.73 |
| One less the other, the same sessions: has to be 0 | 300 | -0.46 ± 0.89 |
| *Both ways together* | 300 | *-2.29 ± 0.60* |

Both lie within 2.5 errors of 0, in fact within 0.6. And it finds what whole hands had found (-3.06 ± 0.96 for the whole bots, -2.43 ± 0.82 for the council alone up to the flop). Where the council is shut for both nothing is lost (-0.24 ± 0.23 and +0.07 ± 0.21); the loss sits where it is open, most of it before the flop (-2.28 ± 0.44 and -1.40 ± 0.45).

**So today's bot may be read.** Its 240 sessions have been running since 13:08 UTC; nothing of them has been looked at.

**Today's bot (read once at 19:58 UTC, 240 sessions of 300 hands): the new book stays out.** Its council, told that it sits alone and with its plan, is **2.54 ± 1.25 bb/100 behind with the new book**. By the rule's lines: with the error included the gap may be 5.0, far from the -2 that would ask again, and it is 2.04 errors behind, where two were enough.

| Today's bot, new less old, bb/100 | |
| --- | ---: |
| Before the flop | -2.16 ± 0.67 |
| Flop | -1.59 ± 0.51 |
| Turn | -0.29 ± 0.64 |
| River | +1.50 ± 0.72 |
| The council shut for both | -0.19 ± 0.27 |
| **All** | **-2.54 ± 1.25** |

- **It is a close call, and that is said here:** 2.04 errors, and one of 2.0 was the line. Had it been 1.99, another 240 sessions would have been due. The line was written first, so it holds.
- **My guess is out:** a bolder council doesn't need the old book less. The bot of 30 December lost 2.29 ± 0.60 by the same ruler, today's loses as much.
- The loss sits in the same place as before, before the flop and on the flop, where the council is open. The two bots move differently in 47 of 100 hands here, in 25 with the older council.
- **So nothing at 50 blinds is asked again with this book.** What would have to change is the book or the way the council uses it at 50 blinds, not how bold it is. Nobody is on that now.

The rows of all 48 blocks are in [`why/step4_rows.tar.xz`](why/step4_rows.tar.xz): unpack them beside [`why/read.py`](why/read.py), then `read.py ruler` and `read.py next`. $0.
