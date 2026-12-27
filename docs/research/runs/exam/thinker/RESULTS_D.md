# The exam of `D`, our best bot thinking on every street after the flop: passed

**Status, 26 December 2026, 22:50 UTC: `D` passes, held against `C`.** The whole page was read once with every row there: by the manager at 22:05 UTC, and here at 22:03 UTC from rows gathered apart from theirs. Both got the same page. Its first line: "passes: adopted on the owner's word". $0, 390 core hours on free machines, played from commit b0fd914f9, read with 2adbfcd76.

**In plain words:** our best bot looks its moves up in a book. `C` thinks on the last card only, `D` from the flop on. `C` passed its own exam half an hour before, so `D` had to beat `C`, not only the book. It does: among strong players it wins about 2 big blinds per 100 hands more than `C`, and about 4 more than the bot that doesn't think. Among weak players it is a little ahead. Nobody found a way to take more from it.

| | `D` over `C`, bb/100 | What the rule asks | |
| --- | ---: | --- | --- |
| Strong files, all four | +2.34 ± 0.21, again +1.88 ± 0.24 | 2.5 errors in both tests | **A clear win** (11 and 8 errors) |
| The three strangers alone | +1.94 ± 0.18 | 2 errors in both tests together | Holds (11 errors) |
| Weak tables, all three | +0.73 ± 0.28 | A clear win isn't needed | Ahead, but not clearly in both tests (+0.62 ± 0.46 in the second) |
| `formula`, `amateur`, `learned` | -0.29 ± 0.48, +1.40 ± 0.55, +1.09 ± 0.40 | None down to -2, error included | All hold |
| What one strong file wins more alone among five of it | -2.17 ± 0.20, strangers -1.98 ± 0.24 | At most +0.75 | Holds: it wins less |
| fcpa6, more than from the bot that doesn't think | -8.62 ± 1.60 | At most +5 | Holds: he wins less |
| wide-T, more than from the fixed file | -21.96 ± 4.86 | At most +20 | Holds: he wins less |

**Over the bot that doesn't think** (the same limits hold there too):

| | `D` over it, bb/100 |
| --- | ---: |
| Copies of our own file | +5.85 ± 0.29 |
| Our small stranger, our bigger stranger, the outside bot | +3.61 ± 0.27, +2.92 ± 0.30, +3.85 ± 0.30 |
| All four | +4.06 ± 0.15 |
| `formula`, `amateur`, `learned` | +0.09 ± 0.55, +2.46 ± 0.55, +1.43 ± 0.63 |
| All weak tables | +1.33 ± 0.33 |

**Beside the exam:** a perfect opponent finds no hole in it on the river or the turn (he can't see one that opens and closes on the flop), and somebody who fools the council's notes wins no more from it than from today's best. Both passed by rules written before; the figures stand on the page. People who bet the least cost it nothing: +1.26 ± 0.85.

**The exam's own checks all passed.** Changed moves and plain chips agree for three quick bots. A bot that is bad for certain was refused. The 32 sessions that two machines played on purpose came out the same to the last digit.

**What to know:**

- **`formula` is the nearest table, and it stays inside.** Over `C` it stands at -1.25 with its error counted, over the bot that doesn't think at -1.0, and the limit is -2. Small pots are looked at less often in this exam. When this page was read, a tilt of up to 1.0 from that wasn't ruled out, and with all of it `formula` would have been just past the limit. **Rule 14c settled it at 22:42 UTC** (`README.md`): at `formula` the shortcut reads -0.10 ± 0.14, so it can flatter a bot there by 0.17 at most. That leaves `D` at -1.42 over `C`. At the worst table, `learned`, it can be 0.75, where `D` is +1.09 ± 0.40 ahead. It was measured with `cut`, a quick bot, not with `D`.
- **The bot plays without the mend for very big raises,** as every bot here does. That the two together do what each does alone is shown (`D.md`, "`D` with the patch").
- **The second candidate,** the same bot with another gate for raises, isn't judged: its own test elsewhere says no.
- **The owner's word** on what happens after a pass stands in `../../../MANAGER.md` (26 December, 12:53 UTC). The manager carries it out.

## Plain chips at `formula`: chance, or something the count misses?

The manager's question of 22:07 UTC, looked at after the reading; it decides nothing. At `formula` plain chips say -3.19 ± 1.41 over `C`, and the changed moves say -0.29 ± 0.48. Session by session the two are **2.90 ± 1.38 apart, 2.1 errors.**

**My answer: chance, as far as these rows can tell.** Four reasons:

1. **The tilt of rule 14 can't make this gap.** Chips and changed moves are counted from the same hands, with the same small pots left out and the same notes. A tilt would move both alike. So the gap says nothing about the tilt, and rule 14c answered that by itself (above).
2. **More than half of it comes from `C`'s side, and there it doesn't repeat.** In these rows `C` over the bot that doesn't think is -1.63 ± 0.80 apart at `formula`. In `C`'s own exam, on other cards, it is +0.59 ± 0.99, the other way. `D` over the bot that doesn't think is +1.26 ± 1.49 apart, 0.8 errors.
3. **Among seven tables two such gaps aren't strange, and they point both ways.** `amateur` is -2.55 ± 1.38 apart, so there the chips like `D` better than the changed moves do. All seven together would be this far apart about one time in six. The three weak tables together are -0.47 ± 0.85 apart, the four strong ones +0.64 ± 1.19.
4. **No other place shows a lean.** The quick bots of this exam's own check, one of them at `formula`, agree (+0.42 ± 0.62 there), and 24 million hands of one quick bot ruled out a lean of 0.7 or more (rule 12).

The figures come from `results/D/gap.py`.

| Changed moves less plain chips, bb/100 | `D` over `C` | `D` over the bot that doesn't think | `C` over it, these rows | `C` over it, its own exam |
| --- | ---: | ---: | ---: | ---: |
| `formula` | +2.90 ± 1.38 | +1.26 ± 1.49 | -1.63 ± 0.80 | +0.59 ± 0.99 |
| `amateur` | -2.55 ± 1.38 | -3.36 ± 1.40 | -0.81 ± 0.77 | +0.94 ± 0.84 |
| `learned` | -1.76 ± 1.66 | -0.47 ± 1.78 | +1.29 ± 1.09 | +0.54 ± 1.29 |

**What speaks against chance:** it isn't one lucky hand. Both tests show it (+2.7 and +3.1), and it stays at +2.30 ± 1.19 without the ten largest sessions. Chips alone are too noisy to settle it: with their error `D` could be anywhere from -6 to -0.4 there. Both ways of counting weighed together, `D` stands at about -0.4 ± 0.5 over `C` at `formula`. The next exam with this thinking (`FIVE.md`) plays `formula` on fresh cards and shows the same two figures.

The whole page: `results/D/last-page.md`; the first one, read at about 19:50 UTC against the bot that doesn't think: `results/D/first-page.md`. The commands: `D.md`, "Which commit reads `D`'s last page". The rows: `kit/rows-D/`.
