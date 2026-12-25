# Which street brings search's gain? First on paper

The method was written on 24 December 2026, before any of it ran. $0, lab file 1. Nothing here adopts a version.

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
- The searcher has 20% blind guess and leaves pots of three or more to the file. The river's one searches the river alone
  (`streets=river`), the turn's the turn and the river: the streets before are the file's, as they would be in play.
- Tables: five copies of the file, which stand for strong opponents, and `stations`, `fish247` and `mixed` for weak ones.
- Spots a table: 400 rivers, 80 turns, 200 flops. Seed 1,317,336. The error counts the hand as the unit.

## The result among strong opponents: the flop is the biggest part

Five copies of the file (`results/copies-*.json`, read with `paper.py`):

| Street | Spots | Pots of two, per 100 hands | The file gives up, bb a spot | The searcher | **Gain, bb/100** | Share | Seconds a solve, one core |
| --- | --- | --- | --- | --- | --- | --- | --- |
| River | 400 | 7.6 | 0.54 | 0.07 | **+3.6 ± 0.4** | 37% | 0.09 |
| Turn | 80 | 10.2 | 0.25 | 0.06 | **+1.9 ± 0.3** | 20% | 14 |
| Flop | 200 | 15.5 | 0.31 | 0.05 | **+4.1 ± 0.9** | 43% | 1.7 |
| All three | | | | | **+9.6 ± 1.0** | | |

- **The flop is not a small part.** It gives up less a spot than the river, but it comes twice as often.
- **About half of the paper gain reaches the chips.** In the lab search won +4.3 ± 1.7 among strangers and +5.6 ± 2.6 among copies (X32), not 9.6. With
  the same shares, the flop's part of the +4.3 is **about 1.9 ± 0.8**.
- **That doesn't settle the line of 1.4.** So the match is needed (`PLAN.md`).
- **Gain for the work**, for every 100 hands: the river takes about 1 second and brings 3.6. The flop takes 26 seconds and brings 4.1. The turn takes
  140 seconds and brings 1.9.
- **So flop and river without the turn would bring four fifths of the gain for a sixth of the work.** `streets=flop+river` does that now. It is worth a
  thought for R4, in play and in the price of its paid test.

## Weaker tables

| Table | Street | Spots | Pots of two, per 100 hands | The file gives up, bb a spot | The searcher | **Gain, bb/100** |
| --- | --- | --- | --- | --- | --- | --- |
| `stations` | River | 400 | 6.7 | 0.62 | 0.05 | **+3.8 ± 0.5** |
| `stations` | Flop | 200 | 6.9 | 0.34 | 0.05 | **+2.0 ± 0.4** |
| `fish247` | River | 400 | 7.7 | 0.43 | 0.04 | **+3.0 ± 0.4** |
| `fish247` | Flop | 200 | 10.5 | 0.28 | 0.04 | **+2.5 ± 0.5** |

- **At weak tables the river is worth more than the flop**, and about as much as among strong opponents. Fewer hands are pots of two there.
- The turn at weak tables, `mixed` and more flops among copies weren't run: the match on the river alone (`../river/`) came first, by the manager's word of 12:34 UTC.
- Weak players don't play the solved answer, so read these with care. The match says what is real.

## Pots of three on the river

With the repaired search, 60 rivers of three each (`river3`):

| Table | Per 100 hands | The file gives up, bb a spot | The searcher | **Gain, bb/100** | Seconds a solve |
| --- | --- | --- | --- | --- | --- |
| Copies of the file | 0.4 | 0.33 | 0.24 | **+0.04 ± 0.02** | 0.4 |
| `stations` | 6.7 | 1.10 | 0.24 | **+5.8 ± 2.4** | 0.4 |

- **Among strong opponents they add nothing**: they come up once in 230 hands.
- **At stations they may add more than pots of two do.** They come up as often, and the pots are bigger. So the river match plays them as a player of its own.

## What search asks of a file (for the outside file B)

- **On the turn and the river: two things of the file, and no tree and no card groups.** (1) The chance of every hand at each move made so far, for
  the ranges. (2) The file's own move wherever search doesn't play. Both are the two functions of `lbr::Strategy`, which B's reader has.
- **And a list of bet sizes for the solve.** Today it comes from the file's own tree. Any table menu will do. Bets that were really made are added.
- **A turn or river solve goes to the end of the hand with real cards**: every hand, every river card. So B's card groups don't matter there. They matter
  only in how B itself plays, and so in the ranges the solve starts from.
- **The code is there since 24 December, 14:00 UTC**: `over:streets=river&blind=0.2@NAME` (`engine/crates/search/src/over.rs`), for pots of two on the river, the
  turn as a switch. On our own file it plays the same as our own searcher to the last digit. Pots of three stay with the file. Its trial on
  B is running (`claude/outside-river-1`).
- **On the flop** the solve also needs what each hand is worth at every turn card. That is the leaf tables, and that is what B can't have.

## What it can't say

- The opponent in it plays the solved answer. Real ones don't, so the real gain is another number. **The shares are what it is for.** The
  sum is held against what search really won in the lab: +4.3 ± 1.7 among strangers and +5.6 ± 2.6 among copies (X32).
- The flop's part takes the leaf tables as true. If they are wrong, search's gain there is smaller.
- The file has 10 card groups. One with 200 leaves less to repair, and not necessarily by the same part on each street.
- Weak players don't play the solved answer at all, so there it says least.

## The outside bot's file, 24 December 2026

The same estimate, for search on the river on top of the outside bot's file B (`over:streets=river&blind=0.2@plcp:...`, menu `six-lean`), 200 rivers a table. `search quality` reads
`over:` names only with the code of commit `2cb995e5` (`claude/council-river-1`, not in main), check A only, on pots of two. On one of our own files it gives the same page as the file's own searcher.

| Table | Pots, per 100 hands | The file gives up, bb a spot | With search | **Gain on paper, bb/100** | Seconds a solve |
| --- | --- | --- | --- | --- | --- |
| copies of B | 9.5 | 0.322 | 0.050 | **+2.58 ± 0.35** | 0.12 |
| stations | 7.8 | 0.767 | 0.044 | **+5.63 ± 1.40** | 0.15 |
| fish247 | 8.3 | 0.358 | 0.035 | **+2.67 ± 0.63** | 0.23 |

**B leaves search a little less to win than our lab file** (copies +3.57 ± 0.43 there), but clearly something. Paper counts the most there is to win, against a player who
answers best. A match usually finds less.
