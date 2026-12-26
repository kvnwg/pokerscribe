# STRONG GUESS: which guess of the others' hands wins something back among strong strangers?

**Under way (26 December 2026, 02:12 UTC). The plan below was written before any counted figure.** $0, one free machine, seeds 1,319,201 to 1,319,240.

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

## Step 1: take the cost apart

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

## Step 2: the ideas

1. **A library of strong files** with other card groups and other bet sizes. Every move is read by each of them, and each counts by how well it foretold this player's moves so far.
   The file that sits in the others' seats is never in the library.
2. **Pluribus's way:** where search has solved a street itself, the others' moves there are read by the solve, with the size that was really bet in its tree. In our code today that isn't so: only our own hand is read
   by the solve, the others' always by the file (`search/src/over.rs`, `ranges`: the solve is asked only for `m.seat == me`).

Chosen by bits and bb/100 on seed 1,319,211, confirmed once on 1,319,221, with big-tree in the seat if a machine has it.
