# STRONG GUESS: the guess is wrong mostly about the turn, and the 20% of "any hand" is a third of the cost

**Step 1, 26 December 2026, 03:55 UTC: the first answer, on lab tables. Not yet on our best file.** $0, one free machine, seeds 1,319,201 to 1,319,240. The plan below was
written and pushed before any counted figure.

**REQUEST: a machine with our best file (big-tree) and the outside bot.** One command, about 70 minutes on 4 cores (`outside:` takes what `outside_bot/small/get.sh` made):

```
bash docs/research/runs/strong_guess/programs/step1.sh FILE.bps CARD_TABLES outside:B-small.plcp:buckets-200 OUT
```

## Step 1: where the guess is wrong

A lab file (12 minutes of training) sits in the seat. Among five of the outside bot a wrong guess costs it 3.83 ± 0.39 bb/100, close to the 4.07 ± 0.18 of our best file there. So
this small table is a fair stand-in. Figures: bb/100 won over today's guess.

| The real chances put in for | Five of the outside bot, 9,330 of 18,000 hands | Five lab strangers, 18,000 hands |
|---|---:|---:|
| **All moves, and no "any hand": the whole cost** | **+3.83 ± 0.39** | **+2.25 ± 0.16** |
| All moves, but the 20% of "any hand" stay | +2.49 ± 0.29 | +1.41 ± 0.12 |
| Only the moves before the flop | +0.12 ± 0.10 | +0.26 ± 0.05 |
| Only the moves on the flop | +0.53 ± 0.22 | +0.42 ± 0.07 |
| **Only the moves on the turn** | **+1.34 ± 0.18** | **+0.55 ± 0.09** |
| Only checks | +0.64 ± 0.13 | +0.28 ± 0.05 |
| Only calls | +0.85 ± 0.15 | +0.54 ± 0.07 |
| Only raises of a size our file knows | +0.37 ± 0.10 | +0.47 ± 0.08 |
| Only raises of a size it doesn't know | +0.36 ± 0.23 | (there are none) |
| No move, but the 20% taken away | +0.08 ± 0.38 | +0.10 ± 0.25 |

One bot in all five other seats; one standard error. The outside bot's table is half done: it waits while the library's files are trained, then goes on to its full length.

**What it says:**

1. **The turn is the worst read street.** Before the flop hardly anything is lost, although two in three of the outside bot's raises there have a size we don't know.
2. **Odd sizes are not the main thing.** Rivers after an odd raise cost more because their pots are bigger. The real chances of the checks, or of the calls, win more than those of the odd raises.
3. **The 20% of "any hand" is a third of the cost** (1.3 of 3.8, and 0.8 of 2.3). It is worth nothing today and it stands in the way of any better guess. So a better guess has to come
   **with** a smaller share: with the 20% in place even a perfect reading of every move wins back only two thirds.

## Why the turn is read so badly

A move says something about the hand. Counted in bits, for each move by itself, how much of that does each reader catch? (Each with its own best share of doubt. 274 rivers.)

| Moves of the outside bot | All there is | Our lab file | A second lab file, other card groups | Both | Both and a solve of the turn |
|---|---:|---:|---:|---:|---:|
| Before the flop | 1.45 | 0.81 | 0.82 | 0.91 | |
| Flop | 0.61 | 0.11 | 0.10 | 0.13 | |
| Turn | 0.59 | 0.11 | 0.11 | 0.14 | 0.16 |

- **Before the flop our file catches more than half, after it less than a fifth.** On the flop and the turn two strong files make the same move with different hands.
- **A twin catches four fifths.** A file with the *same* card groups and bet sizes, trained a second time with other random numbers, reads 0.33 of 0.41 bits on the turn. A file with other card groups reads 0.15 of it.
  So what differs between strangers is mostly how they put hands together, not luck in the training.
- **So today's guess believes far too much after the flop.** The best share of "this move says nothing" is about 0.4 on the flop and 0.45 on the turn, and 0.05 to 0.2 before it. That holds for both strangers,
  the lab's and the outside bot. Today's guess has no such doubt about a single move, and 20% of "any hand" at the end instead.
- **More files help, slowly.** Two files catch a third more than one. By the usual rule for averages (each two files agree about 40%), eight files with card groups of their own would catch twice as much as one, and no number of them more than 2.3 times.
- A solve of the turn (Pluribus's way) reads as well as a file does, not better, and adds a little beside one. In our code today the others' moves are never read by the solve.
- Blurring our own file over other card groups helps very little (0.11 to 0.12).

**Next:** the ideas judged in bb/100: doubt about each move by street with a smaller share at the end, and a library of files with other card groups and other bet sizes (three are in training).

## The question

On the river our search has to guess which hands the other player holds. Today it reads every move of the others with our own file: how often would *we* make this move with each
hand? Then it mixes in 20% of "any hand at all". Among five of the outside bot that search wins +1.04 ± 0.26 bb/100 over the plain file. With the others' true hands it would win
+5.11 ± 0.30 ([`../search_next/river/truth`](../search_next/river/truth)). So the wrong guess costs **4.07 ± 0.18 bb/100**. How much of that can be won back without
knowing the stranger's file?

**The bar**, as on 24 December: win back a third of the cost (1.36 of 4.07 among five of the outside bot) by 2 errors, and lose at most 0.5 among copies and at each weak kind.
Choose on one seed, confirm once on another. This is a measurement, not a gate: somebody else reviews it before it decides anything.

## What the rows we have already say

The 5,091 rivers of big-tree among five of the outside bot, split again (no new hands):

| Raises of the other player before the river | Rivers | What the wrong guess costs, bb/100 | Of the pot |
|---|---:|---:|---:|
| All of a size our file knows (within 10%) | 49% | 0.88 ± 0.05 | 1.7% |
| One is up to 50% off | 33% | 1.92 ± 0.14 | 2.7% |
| One is further off | 18% | 1.27 ± 0.11 | 2.5% |

So four fifths of the cost come after a size that our file doesn't know. But those are also the big pots: as a share of the pot the guess is only one and a half times worse there.

## The plan for step 1

`exam::reads` ([`programs/strong_guess.patch`](programs/strong_guess.patch), on commit 0818f0ca8) puts the player's real chances in for some of the moves only. The rest
is read by our file as today, and the 20% of "any hand" stay. Then today's search plays the same river with that guess, and its play is worked out exactly over all hands, as in the truth test.

- By street: before the flop, flop, turn. By kind: check, call, a raise of a size our file knows, a raise more than 10% off (`odd`).
- Each one alone put right, and each one alone left wrong. The parts don't add up: a guess is a product of its moves.
- Beside them: the 20% taken away from today's guess, and the 20% added to the truth.
- **Two checks:** all moves read by our file must give today's search digit for digit, and all moves read truly without the 20% must give the truth. Both are tests (`exam/tests/reads.rs`).
- A second measure that needs no search: how far the guess is from the real hands, in **bits**. 0 is the truth. It has much less luck in it than bb/100, so ideas are sorted by it first and then judged in bb/100.

Tables: a lab file (12 minutes of training) in the seat, 100 bb, six players.

| Table | Others | Hands |
|---|---|---:|
| Lab strangers | Five of a lab file with other card groups and the same bet sizes | 18,000 |
| The outside bot | Five of its small file: other card groups **and** other bet sizes | 18,000 |
| Copies | Five of the seat's own file | 6,000 |

The outside bot against a lab file is a harder table than against big-tree. So these figures say **where** the guess is wrong; how much it is worth has to be counted with big-tree in the seat, on a
machine that has it. Seeds: 1,319,201 the trial (108 rivers, to time the program), 1,319,202 step 1.

## The plan for step 2

1. **A library of strong files** with other card groups and other bet sizes. Every move is read by each of them, and each counts by how well it foretold this player's moves so far.
   The file that sits in the others' seats is never in the library.
2. **Pluribus's way:** where search has solved a street itself, the others' moves there are read by the solve, with the size that was really bet in its tree. In our code today that isn't so: only our own hand is read
   by the solve, the others' always by the file (`search/src/over.rs`, `ranges`: the solve is asked only for `m.seat == me`).

Chosen by bits and bb/100 on seed 1,319,211, confirmed once on 1,319,221, with big-tree in the seat if a machine has it.
