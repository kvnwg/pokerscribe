# Search on the river with our best bot's own file: four of six tables are read, the answer waits for one more

26 December 2026, 01:09 UTC. $0, one free machine with 4 cores. By the plan and the rule of `BIG_TREE.md`, written before any figure with this file. It adopts nothing.

**In one sentence:** when our best bot reaches the last card against one other player and works the hand out anew, it wins 1.0 to 2.3 bb/100 more than its file alone, at every table played so far; the table among five of the outside bot is still to come, and the rule asks for it.

## The figures

bb/100 of play money, ± one standard error. The first three tables decide, by "the most to win".

| `big-tree` and five of | Rivers | The most to win, with the others' true hands (`truth` minus `file`) | Today's search wins (`guess` minus `file`) | What the wrong guess costs (`truth` minus `guess`) |
| --- | --- | --- | --- | --- |
| **`learned`** | 2,969 | **+2.47 ± 0.28** | +1.35 ± 0.27 | +1.12 ± 0.13 |
| **`formula`** | 4,066 | **+5.49 ± 0.39** | +1.36 ± 0.33 | +4.13 ± 0.33 |
| **B, the outside bot's file** | | **to come** | | |
| `amateur` | 1,330 | +6.31 ± 0.61 | +0.99 ± 0.54 | +5.32 ± 0.39 |
| `big-tree` itself | 1,946 | +3.22 ± 0.33 | +2.29 ± 0.30 | +0.93 ± 0.10 |
| Our second stranger | | not here, it only explains | | |

Every river could be worked out, and no move was without an explanation. All four tables are whole. `python3 docs/research/runs/search_next/river/truth/big_tree_read.py DIR` prints the table again from the rows in `lines/big-tree-*.jsonl.gz` (unpacked as `after-river-truth--NAME.jsonl`).

## What it says

1. **Two of the three deciding tables are far above the bar** of 2 errors (8.8 and 14 errors). If the table among five of B is above it too, river search may go on. If it isn't, the rule parks it for good.
2. **Today's search already gets some of it:** 5.0 errors above the plain file at `learned`, 4.1 at `formula`, 7.6 among copies, 1.8 at `amateur`.
3. **There is more left on our best file's river than on the outside bot's.** There the same search lost at `learned` (-1.4 ± 0.3), and even true hands won only +0.2 ± 0.2 (`RESULTS.md`).
4. **At weak tables the guess about the others' hands is the bigger half.** It costs 4 to 5 bb/100 at `formula` and `amateur`, more than search itself wins. Three better guesses failed on 24 December (`../better/RESULTS.md`), but none of them knew anything about the players at the table. The council's models do. That is the next thing to try with this instrument, by the old bar: win back a third of the cost, by 2 errors.

## How far to trust it

- With the outside bot's file the instrument agreed with all five matches. **With this file no match stands beside it yet.** R4 won only +0.28 ± 0.22 at weak tables in its exam with the same search. `big-tree` is another file, and the full test of tonight (`claude/search-road-1`, seat `river`) says it in chips.
- Rivers of two players only. The flop and the turn aren't in it.
- Seeds: 1,318,641, as planned. The table among five of B is played with the same seed by a machine that has that file.
