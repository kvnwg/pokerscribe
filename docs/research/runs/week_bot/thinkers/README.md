# Does our bot that thinks get clearly ahead of the week bot?

**Status: the rule below was written at 12:20 UTC on 26 December 2026, before the first counted hand. C is read (12:33 UTC). D is paused at 14:25 UTC with 1,298 of its 1,440 tables of 50 hands, unread: the machine plays its part of D's exam first, then D's last 142 tables are played and the row is read once.** $0, adopts nothing, changes no gate.

## First result: C

**C wins 1.44 ± 0.16 bb/100 more than our bare file among five week bots: clear (8.9 errors).** That lifts ours there from -0.52 ± 0.51 to **+0.93 ± 0.53**: ahead by the look of it, but not
clearly (1.7 errors). Almost all of what is unsure comes from the bare file's own figure, not from C's gain.

| | bb/100 | Hands |
|---|---:|---:|
| C over the bare file, all hands averaged (**the figure that counts**) | **+1.44 ± 0.16** | 100,000 |
| the same, only the bot's own hand averaged | +1.31 ± 0.32 | |
| the same in plain chips | +1.94 ± 1.08 | |
| The week bot alone among five of C, more than among five of our bare file (only shown) | **-2.05 ± 0.37** | 40,000 |

- With the first long test before it (-1.74 ± 0.37 among five of our bare file), the week bot stands at -3.79 ± 0.52 among five of C.
- **The checks hold**: no chance told otherwise than played, the three ways of counting agree. The two readings of tiny bets never differed in 100,000 hands, so the bare file's figure needs no change.

Our bare file wins nothing among five week bots (-0.52 ± 0.51, `../README.md`). Two new bots think while they play:

- **C** thinks on the river: `over:streets=river&blind=0.2&known=0.01`.
- **D** thinks on the flop, the turn and the river, but makes no move that the file hardly ever makes:
  `over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01`.

Both on top of `big-tree-small` (sha256 `05a2ae68...`), read with `never-all-in+near-all-in+tiny-first`, without the council.

## How it is counted

By the exam's own fork program (`engine/crates/exam/examples/forks.rs`, commit dd8746642 of `claude/weak-seats-1`, with the faster search; `forks.diff` is the patch). The bot plays its hands. Where it
would play otherwise than the bare file, both moves are played out many times and the difference is counted. That is on average exactly what it wins more, with far less luck in it than in the chips.

**The week bot had to be seated in it.** Its sealed code is used as it is, wrapped so that it says its chances for any hand it could hold (`seat/`). Checked: in 5,542 questions from random hands,
with all sorts of bet sizes, the wrapped bot and its own server gave the same moves with the same chances to the last digit. One thing isn't exact: asked about all hands at once on the river, hands that it would
hardly hold are answered from a common solving. This only touches the way "all hands averaged", and C's run counts both ways to check it.

## The rule

| Run | The seat | The five others | Hands | Cards |
|---|---|---|---:|---:|
| C | C, and the bare file with its older reading | the week bot | 100,000 | 1,319,841 |
| D | D | the week bot | 72,000 (the first of C's cards) | 1,319,841 |
| lone | the week bot | C | 40,000 | 1,319,842 |

1. **The figure that answers the question** for each bot is its gain over the bare file among five week bots, by forks with all hands averaged. **Clear is 2.5 errors.** Both are read once, when their run is whole.
2. **Is ours now ahead there?** The bare file's own figure from the second long test (-0.52 ± 0.51, 3.6 million hands, other cards) plus the gain, the errors put together. Again clear is 2.5 errors. That test used the older
   reading of tiny bets. The week bot hardly makes any, and C's run counts how often the two readings differ here: if ever by more than 0.1 bb/100, the new reading's own difference is added.
3. **The instrument has failed** if a bot says other chances than it plays (`odd` above 0), or if forks and chips are 3 errors or more apart, or in C's run the two ways of averaging. Then no figure counts.
4. **Only shown**: the streets, D against C on the same cards, and the run `lone` (what the week bot wins less from five of C than from five of our files; the bare figure there is -1.74 ± 0.37).
5. Two bots are asked, so one of the two could look clear by luck a little more often than one alone. No correction is made, it is said here instead.

Practice hands (1,319,850, never counted) said: C costs 0.02 core seconds a hand, D 0.30, and the errors should be about 0.15 and 0.5 to 0.7. Small pots are looked at less often for D and count more (`--whole-from 20`), with 40 pairs of
play-outs for a fork; C with every hand and 100 pairs.
