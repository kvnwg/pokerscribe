# Does longer training leave search on the river less to win?

Written on 24 December 2026, before any figure of it. $0, one free machine, lab files. It adopts nothing.

## Why

The river match (`PLAN.md`, `SPLIT.md`) is played with files of 51.2 million iterations. That visits each spot as often as R+ did. R4 was trained four times as
long. If longer training repairs the river by itself, search has less left to win on R4 than the match says.

## How

- **One training, read twice:** base 1 (seed 1,317,333, 10 card groups, R4's tree and trainer), its snapshot at 51.2 million iterations and its end at 204.8 million. The
  same run, so nothing differs but the length.
- **The paper estimate** (`../streets/PAPER.md`): every river of two that the seat reaches is solved, and the page adds up what the file's play there gives up and
  what search gives up. It costs minutes. A match that sees the same difference would take a day.
- Two tables: `copies` (strong opponents) and `stations` (weak ones). 1,000 rivers each, seed 1,317,336.

## The rule

The figure is the gain at 51.2 million minus the gain at 204.8 million, at `copies`, with the two errors added in squares.

- Above 2 errors: **longer training leaves less.** The page gives the share that is left, and R4 should expect that share of the match's result at most.
- Below -2 errors: it leaves more. Said, and nothing is made of it.
- Between: the page says how big a difference it could have missed.

`stations` is shown beside it and decides nothing.

## What it can't show

- R4 has 200 card groups and these files have 10. A long training can't repair what the groups mix up, so with 200 groups training may repair more. The count
  on R4 itself (`FOR_THE_EXAM.md`) says it outright and stands above this page.
- Paper isn't chips. About half of the paper gain was real for search on all streets.
