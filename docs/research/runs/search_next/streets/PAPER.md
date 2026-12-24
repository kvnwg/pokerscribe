# Which street brings search's gain? First on paper

Written on 24 December 2026, before any of it ran. $0, lab file 1. Nothing here adopts a version.

## The question

Search in pots of two can start on the flop, on the turn or on the river. A river solve is cheap. A turn solve costs a hundred times more. A flop
solve needs leaf tables, which some files can't have. So: what part of the gain does each street bring?

## The estimate

- `search quality --table NAME` plays hands at one table from the first deal on, and takes **every** pot of two that the seat reaches on a street.
- At each such spot it solves the rest of the hand far enough to be the measure. Then it asks what the plain file's play on **this street
  alone** loses against that opponent, with the best play after it, and what the searcher's play loses.
- The street's gain a hand is the file's loss minus the searcher's, summed over the spots and divided by all hands dealt. So how often a street
  comes up, and how big the pots are, is counted by itself. Times 100 it is in bb/100.
- Each street counts only its own play, so the three add up.
- The searcher has 20% blind guess and leaves pots of three or more to the file. On the river it starts there (`from=river`), on the turn there
  (`from=turn`): the streets before are the file's, as they would be in play.
- Tables: five copies of the file, which stand for strong opponents, and `stations`, `fish247` and `mixed` for weak ones.
- Spots a table: 400 rivers, 80 turns, 200 flops. Seed 1,317,336. The error counts the hand as the unit.

## What it can't say

- The opponent in it plays the solved answer. Real ones don't, so the real gain is another number. **The shares are what it is for.** The
  sum is held against what search really won in the lab: +4.3 ± 1.7 among strangers and +5.6 ± 2.6 among copies (X32).
- The flop's part takes the leaf tables as true. If they are wrong, search's gain there is smaller.
- The file has 10 card groups. One with 200 leaves less to repair, and not necessarily by the same part on each street.
- Weak players don't play the solved answer at all, so there it says least.
