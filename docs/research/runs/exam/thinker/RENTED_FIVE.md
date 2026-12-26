# The rented exam can't adopt `five` with the council, as it is read now

**Found on 26 December 2026, 15:31 UTC, while planning the next exam of a thinking bot. $0, no judging hand anywhere, nothing changed in that exam: this is for the manager and for claude/exam-four-1, before the rented exam starts.**

**In plain words.** The rented exam (`../fourth/PLAN.md`, "A new file of ours in the same exam") asks two things about `five`: is the file alone better than `big-tree`, and is `five` with today's council better than our best bot, `big-tree` with the same council? Only the second one can change our best bot. **But it is read with so few hands that even a clearly better file fails it almost every time.** The answer would be "not yet" after about $4, and we would have learned about the second question nearly nothing.

| True lead of the file: strong files, weak tables | `five` alone is adopted | With the council, as it is read now | With the council, in three steps (below) |
| --- | --- | --- | --- |
| +0.8, +0.6 | 100 in 100 | **0 in 100** | 75 in 100 |
| +1.0, +0.6 (about what the lab promises) | 100 in 100 | **0 in 100** | 86 in 100 |
| +1.4, +0.8 | 100 in 100 | **2 in 100** | 92 in 100 |
| No better, or worse by 1 | 0 in 100 | 0 in 100 | 0 in 100 |

The exam's own judge says so (`judge` in `tools/exam/read.py`, 2,000 made-up readings a line, the errors from the third exam's own rows; `rented_five.py`).

## Why

- **The council thinks slowly, so its rows are short:** 600 sessions at a strong table, 1,800 at a weak one and 450 in the other seating, where a plain file gets 15,000 or 18,000.
- **In the third exam that did no harm.** The council was held against R4, a plain file that also sat in the file's own long rows. So the reader took two steps: what the council adds (few hands, but it is calm), and what the file is worth (many hands).
- **Now today's best has a council itself, and it sits in the short rows only.** So the reader takes one step (`measured`: "who == best and r[best] not in other[names]"), and all the noise between two different files comes in with 600 sessions. For a new council on the **same** file, for which this was built, that is right: the two make nearly the same moves.
- `PLAN.md` there works out the chances for a next council. The cell for a new file is empty.

**The third exam's rows show how much it is** (one table, one test, bb/100, 900 sessions at a strong table, 500 at a weak one, 300 in the other seating):

| | One step | Two steps, as it was read |
| --- | --- | --- |
| Strong tables | 1.13 to 1.21 | 0.28 to 0.37 |
| Weak tables | 1.94 to 2.44 | 1.16 to 1.43 |
| The other seating | 1.94 to 2.26 | 0.29 to 0.53 |

A clear win over four strong tables needs 2.5 errors in each test. With one step and 600 sessions the error is about 0.72, so 1.8 would be needed, twice. And the limits (2 at a weak kind, 0.75 in the other seating, errors included) stay open in half of the runs.

## The mend, if the manager wants it

**Three steps instead of one, on the same cards:**

    five + council  -  big-tree + council   =   (five + council - five)        the council's own few sessions
                                              + (five - big-tree)              the files' many sessions
                                              - (big-tree + council - big-tree)   the council's own few sessions

1. **Plain `big-tree` takes a seat in the council's sessions too** (one arm more in the group `council`; today it holds `five-council`, `five`, `big-tree-council` and `r-plus`). A plain file costs next to nothing.
2. **The reader adds the three.** The council's sessions are kept one by one already (`keep`), and `in_two` in `read.py` works out the error from single sessions, the part that the steps share included.

**No limit and no bar changes, and the average is the same one.** It is the reading that the owner has allowed for the way to R+ ("two steps"), now for the way to today's best. Whether that word covers it is the manager's call. It has to be written down before the first judging hand.

**What it can't mend:** the weak kinds' own limits stay open in about 15 of 100 runs with the council's 1,800 sessions there.

**What hangs on it:** "The best bot changes only if F with today's council is adopted" (`../fourth/PLAN.md`). And the next exam here, `five` with `D`'s thinking, takes its first piece from the same rows (`FIVE.md`): the files' many sessions, and the council's few ones with plain `big-tree` in them. Without the mend that exam can't be read.

## Checked: the kit does it now, and the sum is right

**claude/exam-four-1 built it (5fca73cde). I checked it from outside, at cdbff6f02 and again at e819b1992 (26 December 2026, 17:54 UTC): it holds.** That branch said "READY" at 20:17 UTC (f5700a289), **and it holds there too (20:32 UTC).** Since e819b1992 only words have changed on the cards and in the notes, the page of what the next launch really runs has come, and the kit's tests no longer hang on who sits in the exam that day. Everything below played again at f5700a289: the same sums, the same four old pages byte for byte, all of the exam's tests, and the reader for `five` (`kit/new_file.py`) takes the pages that its reader prints.

| What I looked at | |
| --- | --- |
| The figure and its error, 200 made-up tables, against my own sum from the single sessions | The same: 2 in a thousand million million apart at most |
| The pages of the four older exams, by the reader before and the new one | The same, byte for byte, and the same as in the repository |
| Who sits in the council's sessions | `five` with the council, `five`, `big-tree` with the council, R+, and now plain `big-tree` |
| The exam's own tests there | All pass (177) |
| `rented_five.py` there | The table above again: 86 in 100 for a file that is +1.0 / +0.6 better, 0 for one that is no better |
