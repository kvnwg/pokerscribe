# The second file on the real files: NO (read once, 31 December 2026, 12:15 UTC)

**In short:** our whole best bot of 30 December asked a second file of ours, `four-flopturn`, and played the moves that both like better than its own thinking. It wins 1.14 ± 0.30 bb/100 more with every table counting alike, 3.8 errors. But at `small`'s table it is 4 errors behind, and the rule allows 2 at the most at any single table. So it stays off, and the exam of the pieces isn't played with it.

Whole evenings of 150 hands, the same cards with and without the second file, bb/100 (`read.py`; twelve free machines from about 09:00 to 12:10 UTC, commit ea0894982 and 74b6c7d93; $0):

| Five of | Evenings | In all | Flop | Turn | River |
| --- | ---: | ---: | ---: | ---: | ---: |
| the outside bot | 376 | **+2.24 ± 0.41** | +0.34 ± 0.17 | +0.45 ± 0.28 | +1.46 ± 0.25 |
| `second` | 384 | +0.24 ± 0.59 | -0.06 ± 0.19 | +0.16 ± 0.41 | +0.14 ± 0.37 |
| `small` | 336 | **-2.06 ± 0.51** | +0.18 ± 0.15 | -0.19 ± 0.38 | **-2.05 ± 0.29** |
| ours, who think | 184 | **+4.16 ± 0.83** | +0.68 ± 0.16 | +0.51 ± 0.76 | +2.96 ± 0.33 |
| each table alike | | **+1.14 ± 0.30** | +0.28 ± 0.08 | +0.23 ± 0.24 | +0.63 ± 0.16 |

- **When it was read:** the hour was moved once, from 11:15 to 12:15 UTC, by the errors alone (0.42, then 0.45); nobody had seen a figure.
- **`near`** (60 card groups of its own) had played 68 evenings on one machine, error 0.76, and is not read. Its rows are dropped; the next kit asks it on fresh evenings.
- **What is left if one only counts the three strangers:** +0.14 ± 0.29. The gain is ours and the outside bot's.

**Why, as far as one can guess** (looked at after the verdict): `four-flopturn` has finer cards on the flop and the turn, but its river groups are the very same as `five`'s. Where two files put the same hands into one group they make the same mistake there, and then agree on it. In the lab, where agreeing won at every table, the second file had river groups of its own. claude/shared-tree-lines-4 looks at which river steps lose at `small` (`../WHY_SMALL.md`).

**Next:** advisers with card groups of their own, one of them coarse, asked together (`../panel/`, claude/fresh-eyes-1): a pick on one set of evenings, a check on fresh ones.

**The coarse one** is made by [`../coarse.sh`](../coarse.sh): the tree of `five`, 12 card groups of its own, an hour of practice on a free machine (seeds 1,322,181 for the groups and 1,322,182 for the practice; 1,322,181 to 1,322,200 are kept for such advisers).
