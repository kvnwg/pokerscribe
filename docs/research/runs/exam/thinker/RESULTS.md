# The exam of `C`, our best bot thinking on the river: passed

**Status, 26 December 2026, 22:10 UTC: `C` passes, and `D` has beaten it since (`RESULTS_D.md`).** The whole page was read once at 21:30 UTC, with every row there: by the manager, and here from rows gathered apart from theirs. Both got the same page. Its first line: "passes: adopted on the owner's word". Whether it becomes our best bot is the owner's own decision. $0, 97 core hours on free machines, played from commit 0a654b59c.

**In plain words:** our best bot looks its moves up in a book. `C` does the same, but on the last card it stops and thinks. On the same cards it wins clearly more than the bot that doesn't think when strong players sit around it, about 2 big blinds per 100 hands, and about the same among weak ones. Nobody found a way to take more from it.

| | `C` over today's best, bb/100 | What the rule asks | |
| --- | ---: | --- | --- |
| Strong files, all four | +1.98 ± 0.22, again +2.11 ± 0.20 | 2.5 errors in both tests | **A clear win** (9 and 10 errors) |
| The three strangers alone | +1.74 ± 0.17 | 2 errors in both tests together | Holds (10 errors) |
| Weak tables, all three | +0.33 ± 0.19 | A clear win isn't needed | About level |
| `formula`, `amateur`, `learned` | +0.02 ± 0.28, +0.57 ± 0.34, +0.40 ± 0.35 | None down to -2, error included | All hold |
| What one strong file wins more alone among five of it | -2.15 ± 0.16, strangers -1.71 ± 0.18 | At most +0.75 | Holds: it wins less |
| fcpa6, more than from today's best | -7.50 ± 1.07 | At most +5 | Holds: he wins less |
| wide-T, more than from the fixed file | -15.54 ± 4.59 | At most +20 | Holds: he wins less |

**Table by table among strong files:** copies of our own file +2.95 ± 0.33, our small stranger +2.07 ± 0.30, our bigger stranger +1.45 ± 0.27, the outside bot +1.71 ± 0.30. So it gains most among its own copies, as always, and the win holds without them.

**What the last page added to the first** (13:33 UTC, "ready to adopt, strangers missing"): our own two strangers' tables. Among five of each `C` wins more, in both tests, and each of them wins less alone among five of `C`. So they say what the outside bot's tables said.

**Beside the exam:** a perfect opponent finds no hole in it on the river or the turn, and somebody who fools the council's notes wins no more from it than from today's best (both passed by rules written before; the figures stand on the page). People who bet the least cost it nothing: +0.20 ± 0.74.

**The exam's own checks all passed.** The same file under a second name read exactly 0. A bot that is bad for certain was refused in both ways of counting. The 32 sessions that two machines played on purpose came out the same to the last digit.

**What to know:**

- **`D`, the same bot thinking from the flop on, passed half an hour later, held against `C`** (`RESULTS_D.md`): +2.11 ± 0.16 more among strong files.
- **The bot played without the mend for very big raises,** which came into our best bot at 13:25 UTC, after this exam had begun. Both bots here lack it, so the comparison is fair. The pair was tested with `D` on 26 December: the two do together what each does alone (`D.md`, "`D` with the patch"). With `C` nobody has played the pair.
- **One thing here isn't exact:** the council's notes come partly from hands in which nobody thinks, because small pots are looked at less often. The finest of three counts can't see that it matters: +0.10 ± 0.10 bb/100 over the weak tables, at most 0.75 at one of them (`README.md`, rule 14c, 22:42 UTC). `C`'s nearest table, `formula`, stands at -0.5 with its error and at -0.7 with the most that this can flatter it there; the limit is -2.
- **The bigger stranger sat in the small form of its file,** as the page says: every number the same, in fewer bytes (`LAST_PAGES.md`).

The whole page: `results/C/last-page.md`; the first one: `results/C/first-page.md`. Again, from a checkout of 0a654b59c with `kit/rows/` from here, `kit/settings.json` of da1ef004c and `kit/small_forms.json` of 0060fb32d put in: `python3 kit.py read`. The kit on this branch prints the same page, letter for letter. The rows that the first page was read from are those of e808376b6.
