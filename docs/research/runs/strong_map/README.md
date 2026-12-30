# A map of strong tables: where does our bot still leave money among strong players?

**Status, 30 December 2026, 19:16 UTC: the question and the way of counting, before the first counted hand.** $0, one container, lab files. No gate, a map: nothing is adopted or dropped by it.

## The question

At a table with five strong strangers our bot makes its moves. Somebody who knows the strangers' files by heart (their chances, not their cards) looks at each of our decisions: which move would have been best, and by how much, if our bot plays on as before? Summed over 100 hands and split by where it is, that is the map.

**It isn't a sum that anybody could win.** Nobody knows a stranger's file, and the best answer to one stranger may lose to the next. The split is what we want.

## Who plays

- **Ours:** the lab file with the tree of our best bot's file (`ours.bps`, 60 card groups, one hour of practice), with its mend for very big raises. After the flop in pots of two, also with our best bot's thinking.
- **Stranger A:** `stranger.bps`, 60 other card groups, the tree before ours, 35 minutes. **Stranger B:** `stranger4.bps`, 40 groups of another kind, again other bet sizes, far less practice. (Made in [`../council/mixed/`](../council/mixed/README.md).)
- No council: among strong players it is shut in nearly every hand.
- Our lab file is much coarser than the real one. So the *size* of each figure is too large for our real bot; which places are large is what carries over, and even that only as a guess.

## How it is counted

The method and most of the program are the other session's (`claude/yardstick-2`, `../three_in/`), so the parts can be added. [`strong_map.rs`](../../../../engine/crates/exam/examples/strong_map.rs):

- Our bot in one seat, five copies of the stranger in the others, 100 big blinds. At a decision of ours the others' hands are drawn as they can be by everything they did (their own strategy's chances), and the rest of the board. Every move of our file's menu is played out on the same draws, our file playing on.
- **The best of several noisy figures looks better than it is.** So the move is picked on one set of draws and paid by another. And it only counts as another move if it is ahead of the bot's own mix of moves by more than one error on the draws that pick it; else the bot's move stands and the gain is nothing.
- **Who picks** (all of them are paid by the strangers who really sit there):
  - `own`: the draws of the very strangers at the table. That is the most somebody could win who knows them. It has their holes in it.
  - `adviser 1`: the other stranger, as if he sat there. What holds here too is no hole of one of them.
  - `adviser 2`: **our own file, as if five of us sat there.** That is what our bot could work out by itself without knowing anybody, if it had the time. (Not in the order; added because it is the nearest to what can really be won.)
- `at most`: the best move paid by the draws that picked it, a little too much, as `own` is a little too little.
- **The ruler:** the same at five copies of our own file, picked and paid by them. What is there isn't a gain: it is how rough the file is.

**Before the flop** the same spots come up again and again. So 1,000,000 hands are played before the flop and every spot is counted (all moves so far, and our two cards but for their suits). Each spot is then judged once, with up to 16,000 play-outs a move, 4 to 16 times as many for the frequent ones, fewer where the answer is plain. A spot that came up fewer than 200 times is taken by chance, with a chance as large as its share of 200, and then counts for 200.
**After the flop** every decision is judged where it comes up, 4,000 play-outs a move. In pots of two our bot thinks, and beside it stands what the file alone would do; the play-outs go on with the file, because thinking inside of them would take years. So "with thinking" says what is left at this one move, not in the moves after it.

| Row | Table | Seed | Size |
| --- | --- | --- | --- |
| `before-a`, `before-b`, `before-ours` | Stranger A, stranger B, five of ours | 1,321,861 to 863 | 1,000,000 hands |
| `two-a`, `two-b`, `two-ours` | the same: after the flop, pots of two | 1,321,864 to 866 | 12,000 hands, more if there is time |
| `many-a`, `many-b`, `many-ours` | the same: after the flop, three or more in | 1,321,867 to 869 | 20,000 hands |

Practice that never counts: 1,321,900. Run by [`play.sh`](play.sh), read by [`read.py`](read.py); A and B count the same each. Errors: after the flop by hand; before it from the play-outs and from the chance of the rare spots.

**The splits:** by street, by seat, by what stands before us, by how large it is, by the pot, by how many are still in, and by what the better move is.

**The other session's figure for three or more in** (at most +7.0 ± 0.5 bb/100 on the flop and the turn) is on another lab file, so that part is counted again here with these files; it has the river too.

**A check of the program:** what our file wins at each table by the first decisions' figures has to be what it wins when the hands are simply played.

**At the end:** three guesses at what would win most for the least work, each with the figure behind it, after a look at what was tried before (`waiting.json`, `KNOWLEDGE.md`).
