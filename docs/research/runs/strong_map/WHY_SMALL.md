# Where on the river the agreed move loses at `small`

A look, 31 December 2026, $0, offline, asked for by the manager. **It decides nothing.** The river's hands of the test of `five` with `four-flopturn` gave -2.05 ± 0.29 bb/100 at five of `small`, and a gain at the outside bot's table (the manager's figures; I haven't seen their page). Which kinds of steps lose there, and would something simple have stopped them?

## The answer (14:50 UTC: the checking half is read, 240,000 fresh hands a table)

**It loses at `small` by folding and raising. A third file with river groups of its own takes away the loss there, but it wins no more over the two tables together than a third file with the same groups.** bb/100 over the bot's own river moves, `five` with `four-flopturn`:

| | `small`, check | `small`, all 360,000 | Outside bot, check | Outside bot, all 360,000 | Both tables alike, all |
| --- | ---: | ---: | ---: | ---: | ---: |
| **All agreed steps** | -1.49 ± 0.27 | **-1.51 ± 0.24** | +2.11 ± 0.33 | **+2.19 ± 0.27** | +0.34 |
| Folds | -0.75 ± 0.18 | -0.86 ± 0.16 | +0.57 ± 0.18 | +0.73 ± 0.15 | |
| Raises | -0.66 ± 0.09 | -0.61 ± 0.07 | +0.06 ± 0.09 | +0.11 ± 0.07 | |
| **Kept: `second` isn't against it** (own river groups) | -0.19 ± 0.19 | -0.06 ± 0.16 | +2.11 ± 0.24 | +2.03 ± 0.19 | +0.98 |
| Kept: `big-tree` isn't against it (the same river groups) | -0.58 ± 0.23 | -0.67 ± 0.21 | +2.54 ± 0.29 | +2.51 ± 0.24 | +0.92 |
| Kept: the bot itself makes it 1 in 100 or more | +0.21 ± 0.17 | +0.22 ± 0.14 | +1.50 ± 0.20 | +1.46 ± 0.17 | +0.84 |
| Kept: both `second` and 1 in 100 (named after the first half) | +0.44 ± 0.12 | +0.37 ± 0.11 | +1.06 ± 0.14 | +1.09 ± 0.13 | +0.73 |

What the check had to show, point by point:

| Written before | Found | |
| --- | --- | --- |
| The pair loses at `small` | 5.5 errors | yes |
| `second`'s veto beats the bare pair there by 2.5 errors | +1.30 ± 0.19, 6.8 errors | yes |
| `second`'s veto beats `big-tree`'s there by 2 errors | +0.40 ± 0.19, 2.1 errors (+1.02 in the first half) | yes, barely |
| At the outside bot's, `second`'s veto keeps half of the gain | all of it | yes |
| The 1-in-100 rule beats the bare pair at `small` by 2.5 errors | +1.70 ± 0.21, 8 errors | yes |
| At the outside bot's, the 1-in-100 rule keeps half of the gain | 7 tenths | yes |

- **Which kinds lose at `small` and win nowhere else: raises, and only they come near it.** At `small` they cost 0.61 ± 0.07, at the outside bot's they win 0.11 ± 0.07, which is hardly anything. Leaving them out is worth 0.25 with both tables alike and costs little: the simplest rule of all, but by itself it leaves 0.9 of the loss. Folds lose at `small` and win at the outside bot's, so no rule about folds is right at both.
- **The guess about river groups is half right.** At `small` a file with groups of its own is the better veto; at the outside bot's it is the worse one by about as much (0.48 ± 0.17). Asking *any* third file is what helps at both.
- **The 1-in-100 rule needs no third file** and is the only simple one here that isn't behind at `small`. In the lab the like rule cost 1.9 of 5.5 at other tables (`adviser-least`, which asks our file, not the thinking).
- **What the files say can't be trusted as a size:** they promise about 4 bb a step at both tables, and get -0.6 and +0.8. A bar of two errors instead of one changes next to nothing, since the error only knows the luck of the play-outs and not the fault in the file.
- **What this look can't say:** what the rules do on the flop and the turn, at the exam's other tables, or as whole hands, since every decision is paid by itself. Two tables, both seen now: a rule picked from this page needs fresh hands. And `second` sits at a table of the exam, so a third adviser would have to be another file.

All tables of kinds: `why_small_check.txt`.

## First figures (13:35 UTC, the looking half: 120,000 hands a table)

**`four-flopturn` arrived at 12:42 UTC, so the figures are of the real pair, `five` with `four-flopturn`.** bb/100 over the bot's own river moves, all of the river's pots of two:

| | `small` | The outside bot |
| --- | ---: | ---: |
| **All agreed steps** | **-1.55 ± 0.48** | **+2.34 ± 0.45** |
| Folds | -1.09 ± 0.33 | +1.04 ± 0.28 |
| of these, where the bot would mostly call | -1.06 ± 0.30 | +0.68 ± 0.25 |
| Calls | -0.01 ± 0.22 | +0.60 ± 0.30 |
| Raises | -0.49 ± 0.12 | +0.21 ± 0.08 |
| Bets | -0.06 ± 0.14 | -0.04 ± 0.13 |
| Checks | +0.11 ± 0.15 | +0.54 ± 0.12 |

- **Folds and raises lose at `small`, and the same two win at the outside bot's.** So no kind of step can be forbidden for good: whether a fold is right hangs on how often the others bluff, and the files believe that everybody bets as they do. Bluffs aren't the trouble. Four fifths of the loss sits in pots of 40 bb and more, and so does most of the gain.
- **All files with these river groups promise far too much.** They say that a step wins 4.1 (`five`) and 4.5 bb (`four-flopturn`) at `small`; it loses 0.66. `big-tree` says 2.8, `second` 0.4. At the outside bot's they say 4.0 and 4.2, and it wins 0.93.
- **An adviser with river groups of its own would have stopped it:**

| Kept | `small` | The outside bot |
| --- | ---: | ---: |
| All | -1.55 ± 0.48 | +2.34 ± 0.45 |
| `second` isn't against the step (own river groups, another tree) | **+0.19 ± 0.32** | **+1.87 ± 0.34** |
| `big-tree` isn't against it (the same river groups, another tree) | -0.84 ± 0.44 | +2.44 ± 0.39 |
| Only steps that the bot itself makes 1 in 100 or more | **+0.23 ± 0.23** | +1.38 ± 0.32 |
| Ahead by 2 errors | -1.31 ± 0.47 | +2.36 ± 0.45 |
| No folds | -0.46 ± 0.32 | +1.31 ± 0.36 |
| No raises | -1.05 ± 0.46 | +2.14 ± 0.45 |
| Only pots up to 20 bb | -0.10 ± 0.08 | +0.23 ± 0.09 |

- At `small`, `second`'s veto is 1.02 ± 0.34 better than `big-tree`'s, so it isn't only that a third file is asked. At the outside bot's it is 0.57 ± 0.29 worse. `second` also differs in its flop and turn groups and its practice, so the river groups are the likely reason and not a proven one.
- **The simple rule does about as well at `small`:** never a move that the bot makes less than once in 100 (the word `adviser-least` is near to it, but asks our file and not the thinking). It costs more at the outside bot's (about 0.96 of 2.34, against 0.47).
- **`second` itself can't be the third adviser in an exam where it sits at a table,** and at `small` it is a file of ours too. A new file with river groups of its own would have to be made.

**What the checking half has to show (written before any of it was read; 240,000 hands a table):** the pair loses at `small`; `second`'s veto beats the bare pair there by 2.5 errors and `big-tree`'s veto by 2; at the outside bot's it keeps at least half of the pair's gain; the same for the 1-in-100 rule against the bare pair. What fails is said to be luck of the first half. All tables of kinds: `why_small_first.txt`.

## Written before the first row was read (12:35 UTC)

- **`four-flopturn` isn't on this machine.** The first rows are therefore of a stand-in pair: `five` with `big-tree` (another tree, the same river card groups). `second` is asked beside them: it has river groups of its own. The rows keep the bot's own mix, so `four-flopturn` can be asked at the very same decisions (`--again`) once it is here. Until then nothing on this page is about `four-flopturn` itself.
- **Rows**: `strong_map`, commit bc54c58de of `claude/mixed-pots-1`, unchanged; `five` with its mend in seat 0 up to the river, there today's river thinking (`stop=0.004&iters=1000/1000&blind=0.2&known=0.01`); pots of two; every move paid by the real others with 4,000 draws or more; each file asked with 1,000 play-outs a move, as the adviser is.
- **Tables and seeds** (block 1,322,121 to 1,322,140): five of `small` 121 and 123, five of the outside bot 122 and 124, 140 the try (one row of it was seen), the rest held. **Odd halves look, even halves check:** a kind of step or a rule found in 121 and 122 is only believed if it stands in 123 and 124.
- **A step**: both files have the same favourite, each more than one error ahead of the bot's mix, no all-in. This is the adviser's rule.
- **Kinds**: fold, call, check; a bet or raise by our hand's strength (the share of all other two-card hands that it beats on this board, ties half): under 0.5 a bluff, 0.5 to 0.8 a middling bet, 0.8 and more a value bet. Beside it: the pot, the size of the bet, what the bot's mix would most likely have done.
- **Worth**: the step less the bot's mix, by the real others, in bb/100 over all hands, errors by hand.
- **Simple rules, named now:** no bluffs; no calls; no folds; no raises; no step in pots over 20 bb; no step that the bot makes less than once in 100; twice the lead (2 errors). **Vetoes:** `second` has the same favourite and is ahead by one error; `second` only isn't against it (its lead for the move is over nothing).
- With this many kinds some will look bad by luck. Two errors in the first half are a hint and no more.
