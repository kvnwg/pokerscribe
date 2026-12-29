# Search on the river with our best bot's own file: yes, it wins at every table, and a better guess would win much more

26 December 2026, 01:48 UTC (four tables were read at 01:09, the last one that decides at 01:48). $0, two free machines with 4 cores. By the plan and the rule of `BIG_TREE.md`, written before any figure with this file. It adopts nothing.

**In one sentence:** when our best bot reaches the last card against one other player and works the hand out anew, it wins 1.0 to 2.3 bb/100 more than its file alone, at every one of the five tables, also among five of the outside bot.

**The answer, by the rule: yes, and today's search gets some of it.** At all three deciding tables both the search with the true hands and today's search are at least 2 errors above the plain file. So a match may be proposed. It is already playing: `river` is one of the two searchers in tonight's test of full search (`../../../search_road/PLAN.md` on `claude/search-road-1`).

## The figures

bb/100 of play money, ± one standard error. The first three tables decide, by "the most to win".

| `big-tree` and five of | Rivers | The most to win, with the others' true hands (`truth` minus `file`) | Today's search wins (`guess` minus `file`) | What the wrong guess costs (`truth` minus `guess`) |
| --- | --- | --- | --- | --- |
| **`learned`** | 2,969 | **+2.47 ± 0.28** | +1.35 ± 0.27 | +1.12 ± 0.13 |
| **`formula`** | 4,066 | **+5.49 ± 0.39** | +1.36 ± 0.33 | +4.13 ± 0.33 |
| **B, the outside bot's file** | 5,091 | **+5.11 ± 0.30** | +1.04 ± 0.26 | +4.07 ± 0.18 |
| `amateur` | 1,330 | +6.31 ± 0.61 | +0.99 ± 0.54 | +5.32 ± 0.39 |
| `big-tree` itself | 1,946 | +3.22 ± 0.33 | +2.29 ± 0.30 | +0.93 ± 0.10 |
| Our second stranger | | not here, it only explains | | |

Every river could be worked out, and no move was without an explanation. All five tables are whole. `python3 docs/research/runs/search_next/river/truth/big_tree_read.py DIR` prints the table again from the rows in `lines/big-tree-*.jsonl.gz` (unpacked as `after-river-truth--NAME.jsonl`, the one of B as `after-river-truth-b--b.jsonl`).

**One thing to know about these rows (added 26 December, 03:55 UTC; found while the same program was checked for `council-river`):** `big-tree` sat here with the plain way of reading bets that its tree doesn't know, not with the way our best bot has (`read=never-all-in+near-all-in`, `tools/exam/make_config.py`). The file, today's search and the search with true hands all had the same way, so every comparison above is fair, but it is about the file with the plain reading. On 600 hands at `formula` the bot's own way reaches 39 rivers instead of 36 and changes 10 of the 36 values, most by less than 2 chips and one by 670 (today's search in a pot of 18,702). Tonight's test of full search (`../../../search_road/`) has the bot's own way.

## What it says

1. **All three deciding tables are far above the bar** of 2 errors: 8.8, 14 and 17 errors.
2. **Today's search already gets some of it:** 5.0 errors above the plain file at `learned`, 4.1 at `formula`, 4.0 among five of B, 7.6 among copies, 1.8 at `amateur`.
3. **There is more left on our best file's river than on the outside bot's.** There the same search lost at `learned` (-1.4 ± 0.3), and even true hands won only +0.2 ± 0.2 (`RESULTS.md`).
4. **The guess about the others' hands is the bigger half, among strangers too.** It costs 4 to 5 bb/100 at `formula`, at `amateur` **and among five of B**, a strong bot. That is two to five times what today's search wins there. Only among copies (0.9) and at `learned` (1.1) is it small. Three better guesses failed on 24 December (`../better/RESULTS.md`), but none of them knew anything about the players at the table. The council's models do. That is the next thing to try with this instrument, by the old bar: win back a third of the cost, by 2 errors (`claude/cheaper-safety-1`, `docs/research/runs/council_river/`, started the same night). For strong strangers the models of weak players can't help. There the question is open, and it is the bigger prize: `claude/weak-seats-1` takes the 4.07 apart first, then tries the solve's own answers (Pluribus's way) and a library of strong files (`docs/research/runs/strong_guess/`, seeds 1,319,201 to 1,319,240).

## How far to trust it

- With the outside bot's file the instrument agreed with all five matches. **With this file no match stands beside it yet.** R4 won only +0.28 ± 0.22 at weak tables in its exam with the same search. `big-tree` is another file, and the full test of tonight (`claude/search-road-1`, seat `river`) says it in chips.
- Rivers of two players only. The flop and the turn aren't in it.
- Seeds: 1,318,641, as planned, for all five. The table among five of B was played by a second machine that has that file.
- **Our second stranger didn't sit here.** It only explains, and its file is on no free machine.
