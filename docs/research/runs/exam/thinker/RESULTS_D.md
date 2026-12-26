# The exam of `D`, our best bot thinking on every street after the flop: the first page

**Status, 26 December 2026, 19:55 UTC: ready to adopt, two strangers missing. It is no pass yet.** The first page was read once by the manager, at about 19:50 UTC, and by me from rows I had gathered myself: the same page. Every row was there but our own two strangers' and a few of the people who bet the least. It can refuse the bot and can't let it through. When the two have played (`LAST_PAGES.md`), the whole page is read once, and that one alone is the verdict. $0, sixteen free machines and three helpers, 310 core hours, played from commit b0fd914f9, read with 7e641e3fc.

**In plain words:** our best bot looks its moves up in a book. `C` thinks on the last card only, `D` from the flop on. On the same cards `D` wins far more than the bot that doesn't think when strong players sit around it, and a little more among weak ones. Nobody found a way to take more from it.

| | `D` over the bot that doesn't think, bb/100 | What the rule asks | |
| --- | ---: | --- | --- |
| Strong files (copies and the outside bot) | +5.12 ± 0.30, again +4.59 ± 0.29 | 2.5 errors in both tests | **A clear win** (17 and 16 errors) |
| The outside bot alone | +3.85 ± 0.30 | 2 errors in both tests together | Holds |
| Weak tables, all three | +1.33 ± 0.33 | A clear win isn't needed | Ahead, but not a clear win in both tests (+0.98 ± 0.55 in the second) |
| `formula`, `amateur`, `learned` | +0.09 ± 0.55, +2.46 ± 0.55, +1.43 ± 0.63 | None down to -2, error included | All hold |
| What one strong file wins more alone among five of it | -5.02 ± 0.29 | At most +0.75 | Holds: it wins less |
| fcpa6, more than from the bot that doesn't think | -8.62 ± 1.60 | At most +5 | Holds: he wins less |
| wide-T, more than from the fixed file | -21.96 ± 4.86 | At most +20 | Holds: he wins less |

**Beside `C`, which decides nothing here:** +2.31 ± 0.23 more among strong files, +1.99 ± 0.32 of it at the outside bot's table, and +0.73 ± 0.28 at the weak ones. At `formula` the two are level (-0.29 ± 0.48).

**The exam's own checks all passed.** Changed moves and plain chips agree for three quick bots. A bot that is bad for certain was refused. The 32 sessions that two machines played came out the same to the last digit.

**What to know:**

- **Whom it has to beat may change.** This page holds `D` against the bot that doesn't think, because `C` hasn't passed yet. If `C`'s last page says yes, `D`'s last page is held against `C`.
- **"Strong files" are two here, not four.** The win over copies of our own file is never called strength by itself. The outside bot's table alone is +3.85 ± 0.30, which is 13 errors.
- **One limit is nearer than it looks.** `formula` stands at -1.0 with its error counted, and the limit is -2. Small pots are looked at less often in this exam, and a tilt of up to 1.0 from that isn't ruled out (`README.md`, rules 14 and 14b). With all of it on top `formula` would stand at -1.95. Rule 14c measures the tilt four to five times more finely and is being played.
- **Not looked at yet on this page:** hidden holes against a perfect opponent (played, and read by claude/exam-thinker-review-1 next), our own two strangers, people who bet the least.
- **The bot plays without the mend for very big raises,** as both bots here do. That the two together do what each does alone is shown (`D.md`, "`D` with the patch").
- **If it passes, adopting it is the owner's own decision.**

The whole page: `results/D/first-page.md`. The commands: `D.md`, "How the rows come together".
