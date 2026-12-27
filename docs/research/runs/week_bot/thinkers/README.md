# Does our bot that thinks get clearly ahead of the week bot?

**Yes, with the one that thinks on every street (D). Among five week bots it wins 3.2 blinds per 100 hands (+3.17 ± 0.73), and that is clear.** Our bare file wins nothing there. The one that thinks
on the river alone (C) helps too, but isn't clearly ahead of them.

**Status: finished on 26 December 2026.** The rule below was written at 12:20 UTC, before the first counted hand. C was read at 12:33 UTC and D at 21:25 UTC, each once, when its run was whole.
$0, adopts nothing, changes no gate.

## The results

All in bb/100 (big blinds won per 100 hands) with one standard error. Clear is 2.5 errors.

| One of ours among five week bots | Wins more than our bare file | So it stands at | Clearly ahead there? | Hands |
|---|---:|---:|---|---:|
| Our bare file | 0 | -0.52 ± 0.51 | no | 3,600,000 |
| **C**, thinks on the river | **+1.44 ± 0.16** (8.9 errors) | +0.93 ± 0.53 | no (1.7 errors) | 100,000 |
| **D**, thinks on flop, turn and river | **+3.69 ± 0.52** (7.0 errors) | **+3.17 ± 0.73** | **yes (4.3 errors)** | 72,000 |

- **The checks hold.** No bot told other chances than it played (`odd` 0). Counted in plain chips the gains are +8.22 ± 3.56 for D and +1.94 ± 1.08 for C: much noisier, and 1.3 and 0.5 errors from the
  figures above. C counted with only its own hand averaged: +1.31 ± 0.32. The two readings of tiny bets never differed in C's 100,000 hands, so the bare file's figure needs no change.

Only shown, no question hangs on them:

- **D against C on the same 72,000 hands: +2.11 ± 0.53.** C has +1.58 ± 0.20 on these.
- **Where D's gain comes from:** flop +0.92 ± 0.22, turn +1.55 ± 0.31, river +1.22 ± 0.36.
- **The other seating, the week bot alone among five of C** (40,000 hands): it wins 2.05 ± 0.37 less than among five of our bare file, so it stands at -3.79 ± 0.52 instead of -1.74 ± 0.37. Five of D
  were not played.

**What this doesn't say:**

- It is one week bot, by one AI in two hours. A better one could do better.
- Neither bot had the council here, the helper against weak players. What they do at weak tables is a question for the exam (`../../exam/thinker/`), not for this page.
- D's check against the chips is a rough one: their error is 3.5, so it would only catch a big mistake. The finer check (only the bot's own hand averaged) was done for C alone, as the rule said.
- D thinks on the spot, and that takes time: 0.2 core seconds a hand here on average, C 0.01.
- D was paused from 14:25 to 21:15 UTC with 1,299 of its 1,440 tables, because its exam needed the machine. Nobody read it in between, and the saved tables are the same to the last letter.

Files: `readings/C.txt`, `readings/D.txt`, `readings/lone.txt`, `pair.py` (D against C, and where D stands).

## The question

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
