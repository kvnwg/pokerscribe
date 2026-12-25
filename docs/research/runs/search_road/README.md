# The road to full search on `big-tree`

Work in progress since 25 December 2026, $0. Nothing here adopts a version or changes a gate, and nothing paid is started from here. ± is one standard error.

**The question:** what is the fastest and cheapest road to full search (flop, turn, river; pots of two first, bigger pots after that) on `big-tree` that wins against
strangers, not only against copies of ourselves, and what does each step cost?

## First hint: leaf values without tables

Search on the flop stops at the turn card and needs a value for "the hand goes on from here". Until now these values came from tables on disk, made for each file by a paid job
(118 GB for R4). `engine/crates/search/src/live.rs` works them out on the spot instead: it plays the file's own strategy out on a few drawn turn and river cards, for the real flop.

On **three** flops of a very small lab file (`six-mwi`, 10 card groups, five minutes of training; `examples/leaf_ways.rs`, practice seed 1,318,951), a perfect opponent wins this much from
the flop's solve, in % of the pot:

| Where the leaf values come from | A perfect opponent wins | Time for one flop, 4 busy cores |
| --- | --- | --- |
| The file's own play, no search | 13.1 ± 1.9 | |
| Today's tables (400 deals a cell) | 11.2 ± 2.0 | 0.7 s |
| On the spot, the file's card groups | 9.2 ± 2.6 | 0.9 s |
| On the spot, 60 card groups made for this flop | **4.2 ± 0.6** | 0.9 s |
| On the spot, 200 card groups made for this flop, five times the cards | **2.9 ± 0.6** | 2.2 s |

What this can't say: three flops are a hint; the file has only 10 card groups, so its tables are coarser than a real file's (200); the judge assumes both players go on after the flop as the
file would; and none of it is chips won at a table.

## Seeds

Block 1,318,911 to 1,318,960, "search-road", in `docs/research/seeds.json`, registered before the first counted hand.

| Seeds | Use |
| --- | --- |
| 1,318,911 | training the lab file to try programs on (10 card groups) |
| 1,318,912 | training the lab file that gets search (60 card groups) |
| 1,318,913 and 1,318,914 | training the stranger, and its own card groups |
| 1,318,915 to 1,318,917 | leaf tables |
| 1,318,921 to 1,318,925 | comparing ways to get leaf values |
| 1,318,931, 1,318,932, 1,318,933 | the lab match: among strangers, among five of the outside bot, among copies |
| 1,318,934 to 1,318,936 | the lab match at the open weak tables |
| 1,318,951 to 1,318,960 | practice and speed, never counted |
| the rest | held |
