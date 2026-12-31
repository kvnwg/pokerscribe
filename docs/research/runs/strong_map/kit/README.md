# The kit: do moves that two files agree on win on the real files too?

31 December 2026, $0, free machines. **Status: being tried with lab files; the sizes and the start lines follow. Don't start it yet.**

In the lab they win: +6.2 ± 1.2 bb/100 on fresh hands over our thinking bot at two strangers' tables, +4.0 ± 1.2 at the outside bot's ([`../README.md`](../README.md), "Where two files agree"). The lab's files are coarse, and coarse files leave more behind. So: what is it worth on the real ones?

## What is compared

**Our whole best bot of today** ([`../../exam/braver/FROZEN_BRAVER.md`](../../exam/braver/FROZEN_BRAVER.md), to the letter: file, mend, council, thinking) **with the word `adviser=`, less the same bot without it.** Both sit in one chair on the same hands and share each solve (`forks`, `more:A than B`), so the difference is the agreed moves alone.

- **The second file is `four-flopturn`:** our file's tree, four times the practice, finer card groups on the flop and the turn, the same ones on the river. It sits at none of the tables.
- The word's numbers are its defaults: a move that both files put ahead by more than one error, by 4,000 play-outs each; never an all-in; no brake.

| Table: five of | Why |
| --- | --- |
| the outside bot | no relative of ours |
| `second` | our own making, card groups of another kind |
| `small` | our own making, very few groups |
| our own bot, thinking (`minds:`): `five` with its mend, solving on the flop, the turn and the river, its council shut, without the word | somebody who thinks |

## The rule, written before the first counted hand

It is read once, by `read.py`, when all four tables are whole. The clock, never a figure, says when a machine stops. **Before that nobody looks at a figure,** and `read.py` shows none: only how many evenings there are, and the errors.

- **YES, into the next exam:** all four tables together, each counted alike, are at least 2.5 errors over nothing, and no single one is 2 errors behind.
- **NO** otherwise.
- **NOT YET** if the error of all four together is over the bar below, a table has fewer than 8 evenings, or the outside bot's has fewer than the others. Then more evenings are played, on fresh ones, and still no figure is shown.

The four tables count alike, each with as many evenings: as many as the one of `second`, `small` and our own that has the fewest, always the first ones by their number.

**What a YES doesn't say:** nothing about weak tables, where the word works too when the council leaves the file's move alone, and nothing about an enemy who holds both files ([`../README.md`](../README.md), "What a clever enemy makes of it"). Both belong into the exam.

**Seeds** (block 1,321,981 to 1,322,020): the clock 1,321,981; the tables 1,321,982 (the outside bot), 983 (`second`), 984 (`small`), 985 (our own); practice 1,322,001 to 1,322,005.
