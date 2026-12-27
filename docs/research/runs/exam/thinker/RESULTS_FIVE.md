# The exam of `five` with today's council and `D`'s thinking: it passes, but it can't be adopted yet

**Status, 27 December 2026, 13:14 UTC: all three questions say yes.** Read once, with every row there. A second program, written before anybody had opened a row, gives the same figures and the same verdict. **"Not to be adopted yet" stands beside the yes:** the bot that sat here has no mend against very big raises. Who becomes our best bot is the owner's decision. $0, about 590 core hours on free machines, 8.5 million hands, played from commit 005f4eb0c.

**Like you're five.** Our bot has a book, a helper that watches weak players, and a head that thinks. We gave it a new book. Against strong players it now wins more than before, for certain. Against weak players it does about as well as before. But the new book has a weak page about very big raises. The page that mends it exists, and it costs something against weak players.

| | The new bot over today's best, bb/100 | What the rule asks | |
| --- | ---: | --- | --- |
| Strong files, all four | **+1.22 ± 0.18** (+1.54 ± 0.25, again +0.90 ± 0.26) | 2.5 errors in both tests | **A clear win** (6.1 and 3.4 errors) |
| The three strangers alone | +1.42 ± 0.21 | 2 errors in both tests together | Holds (6.6 errors) |
| Weak tables, all three | +0.42 ± 0.35 (+0.17 ± 0.47, +0.67 ± 0.51) | A clear win isn't needed | About level |
| `formula`, `amateur`, `learned` | +1.32 ± 0.58, +0.03 ± 0.64, -0.09 ± 0.57 | None down to -2, error included | All hold (`amateur` and `learned` at about -1.2 with the error) |
| What one strong file wins more alone among five of it | -1.24 ± 0.30, strangers -0.92 ± 0.34 | At most +0.75 | Holds: it wins less |
| fcpa6, more than from the same bot without its thinking | -10.59 ± 1.70 | At most +5 | Holds: he wins less |
| wide-T, more than from the same bot without its thinking | -24.21 ± 2.42 | At most +20 | Holds: he wins less |

**Over the bots that don't think:**

| bb/100 | What the thinking adds to `five` | The new bot over `big-tree` with the council, which doesn't think |
| --- | ---: | ---: |
| Copies of `big-tree` | +5.31 ± 0.20 | +6.79 ± 0.32 |
| Our small stranger, our bigger stranger, the outside bot | +3.47 ± 0.19, +3.17 ± 0.19, +3.69 ± 0.23 | +5.11 ± 0.32, +5.20 ± 0.32, +5.10 ± 0.35 |
| **All four** | **+3.91 ± 0.10** | **+5.55 ± 0.16** |
| `formula`, `amateur`, `learned` | +0.56 ± 0.35, +1.71 ± 0.35, +1.92 ± 0.35 | +1.93 ± 0.53, +2.33 ± 0.56, +1.68 ± 0.52 |
| **All weak tables** | **+1.40 ± 0.20** | **+1.98 ± 0.31** |

**Beside the exam:** BR6 finds no hole in the new file's tree by its limit (4.37 more, 5 allowed, so close to it). A perfect opponent finds none in this bot on the river or the turn (he can't see one that opens and closes on the flop). Somebody who fools the council's notes wins no more from it. People who bet the least cost it nothing (+1.39 ± 0.55 over the same bot without its thinking).

**The exam's own checks all passed.** The bot that is bad for certain was refused (-11.77 ± 0.60). Changed moves and plain chips agree for the three quick bots. 6,618 sessions were played by two machines, and not one came out different.

## Two things for the owner

**1. Neither bot has its mend for very big raises in this exam.** Today's best bot plays with one (`../../council/FROZEN_BIG_RAISES.md`). So both sides of this comparison are a little different from what would really play.

**2. The mend of `five` costs something at the weak tables,** 0.71 ± 0.16 bb/100 under the council (`claude/trainer-average-1`, `../../preflop_search/README.md` there, part 8). `big-tree`'s own mend leaned the same way, about 0.29 ± 0.17 over all its measurements. **With both mends counted in, the lead at the weak tables would be about 0.** This is arithmetic over separate tests, done after the reading. It changes no verdict, and nobody has played it:

| bb/100 | The lead read here | `five`'s mend | `big-tree`'s mend, all measurements | The lead with both, about | With the error counted |
| --- | ---: | ---: | ---: | ---: | ---: |
| `formula` | +1.32 ± 0.58 | -0.22 ± 0.21 | -0.09 ± 0.08 | +1.2 ± 0.6 | 0.0 |
| `amateur` | +0.03 ± 0.64 | -0.87 ± 0.32 | -0.49 ± 0.34 | -0.4 ± 0.8 | -1.9 |
| `learned` | -0.09 ± 0.57 | -1.03 ± 0.28 | -0.29 ± 0.39 | **-0.8 ± 0.7** | **-2.3, past the limit of -2** |
| All three | +0.42 ± 0.35 | -0.71 ± 0.16 | -0.29 ± 0.17 | 0.0 ± 0.4 | |

- **What it means:** the bot that passed here isn't quite the bot that would play. With the mend as it is today, I can't say that it holds the limit at `learned`. It doesn't say that it breaks it either.
- **What is under way:** half of the mend's cost comes from raises to 4 and 4.5 blinds. `claude/trainer-average-1` tests whether the mend may stay silent there (part 10). If that is safe, it gives back about 0.35 of the 0.71.
- **My advice:** decide about `five` after part 10. Its lead among strong files doesn't hang on the mend: there the mend changes next to nothing (+0.08 ± 0.01 among the outside bot, nothing among copies). Against somebody who learns to raise very big it is worth 84 ± 15.

## What to know

- **The second test among strong files is lower than the first** (+0.90 against +1.54). The two are 1.8 errors apart, which happens about once in 13 times by luck.
- **Among copies of `big-tree` the lead is the smallest and not clear** (+0.61 ± 0.34, the second test -0.23 ± 0.50). The strangers carry the win, and they are the ones that count.
- **The new file's own lead is most of it.** `five` with the council stood +1.56 ± 0.16 over `big-tree` with the council among strong files in the rented exam. The thinking adds about 0.3 less to `five` than to `big-tree` there.
- **The weak tables' shortcut.** Small pots are looked at less often. Rule 14c (`README.md`) allows a tilt of up to 0.17 at `formula` and 0.75 at `learned`. Both bots think here, so most of it falls out of the difference. All of it, on one side alone, would leave `learned` at -1.96, just inside.
- **Plain chips against changed moves.** The hole finder had left a mark: among copies the chips stood 6.7 above the changed moves, 2.2 errors. **It doesn't repeat.** Here the chips stand 1.6 ± 1.5 below them at that table. The three weak tables are 0.3 ± 0.7 apart, the four strong ones 1.3 ± 0.8. The largest gap of this exam is in the other seating: there the chips like our bot better by 4.0 ± 1.5, 2.7 errors. In `D`'s own rows the same gap points the other way (1.4 ± 1.5, and 2.0 ± 1.0 for `C`), so I take it for luck.
- **Try number 3 of a thinking bot,** and the first on a new file. All three passed.

**Where everything lies:** the page as it was printed: `results/FIVE/page.md`. The second reading: `results/FIVE/second.txt`, its program `second.py` (it was tried on `D`'s known page and on a made-up exam first). The rows: `kit/rows-FIVE/`. The rule, the sizes and who played what: `FIVE.md`.

```text
git worktree add --detach ~/five-read 5f99bb563; cd ~/five-read       # the programs of the played commit, and the settings with the lines that came later
python3 docs/research/runs/exam/thinker/gather.py docs/research/runs/exam/thinker/kit/rows-FIVE FIVE
EXAM=FIVE python3 docs/research/runs/exam/thinker/kit/new_file.py read
python3 docs/research/runs/exam/thinker/results/FIVE/second.py docs/research/runs/exam/thinker/kit/rows-FIVE        # from today's branch
```
