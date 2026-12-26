# The exam of `C`, our best bot thinking on the river: the first page

**Status, 26 December 2026, 13:40 UTC: ready to adopt, two strangers missing. It is no pass yet.** The first page was read once, at 13:33 UTC, with every row there but our own two strangers' (their files wait for the owner's computer). It can refuse the bot and can't let it through. When the two have played, the whole page is read once, and that one alone is the verdict. $0, ten free machines, 60.5 core hours, played from commit 0a654b59c.

**In plain words:** our best bot looks its moves up in a book. `C` does the same, but on the last card it stops and thinks. On the same cards it wins clearly more than the bot that doesn't think when strong players sit around it, and about the same among weak ones. Nobody found a way to take more from it.

| | `C` over today's best, bb/100 | What the rule asks | |
| --- | ---: | --- | --- |
| Strong files (copies and the outside bot) | +1.94 ± 0.31, again +2.71 ± 0.32 | 2.5 errors in both tests | **A clear win** (6.2 and 8.5 errors) |
| The outside bot alone | +1.71 ± 0.30 | 2 errors in both tests together | Holds |
| Weak tables, all three | +0.33 ± 0.19 | A clear win isn't needed | About level |
| `formula`, `amateur`, `learned` | +0.02 ± 0.28, +0.57 ± 0.34, +0.40 ± 0.35 | None down to -2, error included | All hold |
| What one strong file wins more alone among five of it | -2.75 ± 0.23 | At most +0.75 | Holds: it wins less |
| fcpa6, more than from today's best | -7.50 ± 1.07 | At most +5 | Holds: he wins less |
| wide-T, more than from the fixed file | -15.54 ± 4.59 | At most +20 | Holds: he wins less |

**Beside the exam:** a perfect opponent finds no hole in it on the river or the turn, and somebody who fools the council's notes wins no more from it than from today's best (both passed by rules written before; the figures stand on the page). People who bet the least cost it nothing: +0.20 ± 0.74.

**The exam's own checks all passed.** The same file under a second name read exactly 0. A bot that is bad for certain was refused in both ways of counting. The 32 sessions that two machines played came out the same to the last digit.

**What to know:**

- **The bot plays without the mend for very big raises,** which came into our best bot at 13:25 UTC, after this exam had begun. Both bots here lack it, so the comparison is fair. The pair was tested with `D` on 26 December: the two do together what each does alone (`D.md`, "`D` with the patch").
- **"Strong files" are two here, not four.** The win over copies of our own file is never called strength by itself. The outside bot's table alone is +1.71 ± 0.30, which is 5.7 errors.
- **What the two missing strangers could still change:** they count in the strong average, in the strangers' own line and in the seating with one strong file among five. On a lab stranger `C` was +2.01 ± 0.18 without the council.
- **One thing here isn't exact:** the council's notes come partly from hands in which nobody thinks, because small pots are looked at less often. Measured twice, it can't be seen, but a lean of up to 1.0 bb/100 at the weak tables isn't ruled out (`README.md`, rules 14 and 14b). With such a lean on top `C`'s worst weak table would stand at -1.5, and the limit is -2.
- **If it passes, adopting it is the owner's own decision.**

The whole page: `results/C/first-page.md`. Again, from a checkout of 0a654b59c with `kit/rows/`, `kit/settings.json` and `kit.py` of 1bc86c927 put in: `python3 kit.py read --strangers-missing`. The kit on this branch prints the same page, letter for letter. Rows: `kit/rows/`.
