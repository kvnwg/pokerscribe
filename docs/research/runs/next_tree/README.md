# The next tree: how does our next file learn to answer foreign bet sizes?

**ANSWER: no. Neither form passes, and the full-size training isn't proposed.** (18:00 UTC, 25 December 2026. Read once at 17:59 UTC with all four machines, by the rule in `PLAN.md`. $0.)

> **Since 05:37 UTC, 26 December 2026, this no holds only for equal memory.** With equal card groups (36 for both) and four times the training the bigger tree is **1.26 ± 0.11 ahead** among strangers, and 0.90 ± 0.14 already after 40 minutes. Here it had 42 card groups against 60. [`longer/PLAN.md`](longer/PLAN.md)

Each form minus today's tree (`mwi`, 40 minutes), at equal memory in training and equal training time. bb/100, ± one error over four pairs of trainings:

| | Strong tables | Weak tables | Passes? |
| --- | --- | --- | --- |
| **One bigger tree** (`wide`, 40 minutes) | **-0.40 ± 0.15** | **-0.34 ± 0.18** | **No, 5 of 6 points fail** |
| **Two files, the nearer one answers** (`two`, 20 + 20 minutes) | **-1.10 ± 0.13** | **-2.03 ± 0.17** | **No, 5 of 6 points fail** |
| Two files with twice the training (40 + 40) | -0.08 ± 0.12 | -0.68 ± 0.27 | No: it had to be ahead by more than 0.83, what today's tree gained from 20 to 40 minutes |
| Today's file, always taking the nearest known size (`nearest`) | +0.07 ± 0.10 | +0.14 ± 0.13 | No rule for it. Too small to matter |

**In one sentence:** a file that knows more sizes wins more from the opponent whose sizes we copied, but over all strong opponents it isn't ahead, and at the weak tables it is behind.

**What this "no" doesn't say:** the bigger tree is still catching up. It was 0.83 ± 0.21 behind after 20 minutes and 0.40 ± 0.15 after 40. Full size trains far longer. See "What stays open".

**The manager's decision (25 December 2026, read here at 18:04 UTC): no full-size training of the next tree, and the look with longer lab trainings isn't started now.**

## All figures

| Minus today's tree, 40 minutes | `wide` | `two`, 20 + 20 | `two`, 40 + 40 | `between` alone | Today's tree, 20 minutes | `nearest` |
| --- | --- | --- | --- | --- | --- | --- |
| **Strong tables** | **-0.40 ± 0.15** | **-1.10 ± 0.13** | -0.08 ± 0.12 | -0.47 ± 0.19 | -0.83 ± 0.12 | +0.07 ± 0.10 |
| Outside bot (we know its sizes) | -0.03 ± 0.19 | -0.34 ± 0.18 | **+0.99 ± 0.16** | **+0.78 ± 0.20** | -1.00 ± 0.18 | -0.11 ± 0.11 |
| `third` (sizes nobody knows) | -0.53 ± 0.28 | -1.86 ± 0.27 | **-1.11 ± 0.22** | -1.08 ± 0.36 | -0.59 ± 0.15 | +0.32 ± 0.11 |
| `lean` (only today's sizes) | -0.63 ± 0.19 | -1.11 ± 0.15 | -0.12 ± 0.10 | -1.12 ± 0.20 | -0.90 ± 0.15 | 0.00 |
| `lean` with resized bets | +0.24 ± 0.28 | -0.27 ± 0.33 | +0.83 ± 0.25 | +0.43 ± 0.29 | -1.06 ± 0.27 | +0.15 ± 0.12 |
| **Weak tables** | **-0.34 ± 0.18** | **-2.03 ± 0.17** | -0.68 ± 0.27 | -2.37 ± 0.38 | -1.28 ± 0.25 | +0.14 ± 0.13 |
| Folk | -0.20 ± 0.35 | -4.05 ± 0.36 | -0.49 ± 0.78 | -3.72 ± 1.13 | -2.97 ± 0.75 | +0.07 ± 0.19 |
| Formula | -0.09 ± 0.26 | -1.73 ± 0.25 | -1.29 ± 0.46 | -1.68 ± 0.56 | -0.47 ± 0.47 | +0.07 ± 0.21 |
| Amateur | **-1.83 ± 0.30** | -3.49 ± 0.33 | -1.94 ± 0.45 | -3.85 ± 0.90 | -1.90 ± 0.56 | +0.13 ± 0.19 |
| Learned | +0.75 ± 0.32 | +1.13 ± 0.28 | +1.02 ± 0.52 | -0.23 ± 0.66 | +0.24 ± 0.48 | +0.26 ± 0.20 |
| **fcpa6 wins more** (from 43) | -0.9 ± 1.0 | +0.2 ± 0.8 | -0.3 ± 0.4 | | | |
| **wide-T wins more** (from 327) | **-21 ± 7** | **-39 ± 9** | **-31 ± 5** | | | |

**The rule, point by point:**

| | `wide` | `two` |
| --- | --- | --- |
| 1. Among strangers ahead by 2.5 errors | No | No |
| 2. At `third` ahead by 2 errors | No | No |
| 3. At `lean` not far behind (gap less 2 errors above -0.75) | No (-1.02) | No (-1.41) |
| 4a. Weak tables: not behind by 2 errors on average, nor by 3 at any kind | No (amateur, 6 errors) | No |
| 4b. The exam's floor at every weak kind (gap less 2 errors above -2) | No (amateur, -2.43) | No |
| 5. The attackers don't win more | Yes | Yes |

**The four pairs agree.** Among strangers `wide` had -0.16, -0.51, -0.39, -0.53 and `two` -0.92, -1.27, -1.16, -1.07 (cards only: ± 0.22 and ± 0.17).

## What we learn

- **Knowing a size pays against the one who bets it, not against foreign sizes in general.** `between` has the outside bot's open and re-raise. There it is 0.78 ahead, at the two others 1.1 behind. `third` also bets foreign sizes, but others, and there the second file makes it worse.
  One exception: against `lean` with its bets resized at random, `two` at 40 + 40 is 0.83 ± 0.25 ahead. Its bets lie anywhere between 0.4 and 2.3 times ours, so more known sizes help there.
- **So "the nearer file answers" isn't a good rule for unknown sizes.** Among five of `third` the second file answers 4 of 10 times. At `third` `two` is 1.11 ± 0.22 behind, even with twice the training.
- **A second file is no cheap way.** In equal time both files are half trained, and that costs about what today's tree loses with half the time.
- **More sizes do make the file harder to attack.** wide-T wins 6 to 12% less from every new form. That is the one clear gain here, and it is outside the rule.
- **`nearest`:** the same file, so only the cards count as its error: +0.07 ± 0.03 at the strong tables, +0.32 ± 0.05 at `third` and -0.11 ± 0.05 at the outside bot (this error was worked out after the reading). It costs nothing, but no attacker was played against it, and a fixed reading is easier to attack than a drawn one. I don't propose it.

## What the manager expected, held against the figures

Written down at 17:04 UTC, from `../outside_bot/FOREIGN_AT_WEAK_TABLES.md`. The first pair stood on this page before, so pairs 2 to 4 are read on their own here.

| Expected | Found, pairs 2 to 4 | |
| --- | --- | --- |
| `wide` doesn't lose at weak tables, because it has no second open | -0.39 ± 0.20 on average, level at folk and formula, **amateur -1.68 ± 0.37** | **Not at the amateurs.** Something else costs there |
| `two` loses something at weak kinds | 40 + 40 minutes: -0.65 ± 0.32. 20 + 20: -2.03 ± 0.19, of which today's tree loses 1.38 ± 0.28 with half the time | Yes |
| Most of it at formula | 40 + 40 minutes: formula -0.88 ± 0.52, **amateur -1.90 ± 0.51**, learned **+0.94 ± 0.61** | **No.** Most at the amateurs, and it gains at the learned ones |
| So the open to 3.5 is the likely reason | `wide` has no such open and loses just as much at the amateurs | **Not shown.** Both new files have the re-raise of 4.3 times, more flop sizes and 42 card groups instead of 60. This test can't tell which of them it is |

## What stays open

**1. Does `wide` catch up at full size?** Among strangers the gap shrank by 0.43 ± 0.17 in one doubling of the training. Full size gives each card group 12 to 18 times as many rounds as this lab, about four doublings more.

| If the gap goes on | At full size `wide` is |
| --- | --- |
| Halving with each doubling, as it did here | Level, never ahead |
| Shrinking by the same 0.43 each time | About 1.3 ahead |

Both are my extrapolations from two points, not measurements. The first is more usual, because gains from training get smaller. **Nothing here shows that the $6 would buy strength.**

**2. Is it the sizes or the card groups?** At equal memory `wide` had 42 card groups against 60. A full-size `wide` with all 200 groups wouldn't pay that price, but it needs a machine with 256 GB (`PLAN.md`).

**The cheapest next look, $0, not started:** on free machines, today's tree with 42 card groups for 40 minutes (answers point 2), and today's tree and `wide` for 160 minutes each (two more doublings, answers most of point 1). About 8 hours a machine (estimated), at least two machines.
**My advice was:** don't buy the full-size training now, and do this look only if no better use for free machines is waiting. **The manager decided so** (above).

## Limits

- **A lab.** 40 minutes on 4 cores, 42 to 60 card groups. The strangers are the outside bot's file in its small form and two small files of ours.
- **Equal time means equal clock time.** `wide` made 0.70 to 0.79 of today's rounds in it, `between` 0.72 to 0.92. On machine 3 both were slower than elsewhere, probably a busy neighbour. Its figures don't stand out.
- **Rounds are part of the price:** the bigger tree is slower at full size too.
- **The third way isn't tested:** solving foreign sizes at the table (search).

## What was built, and is it sound?

- **The agent `nearer:FIRST|SECOND`** and the reading `+nearest`, both off unless asked for by name. No named tree and no stored file changes.
- **New trees need no code:** `trees.txt` holds them as text, and the full-size kit takes the same text.
- **The whole engine's tests passed** on this branch at 17:18 UTC: 1,375 passed, 0 failed, 51 slow ones are for the nightly run. Since then main is merged in twice (#403 was the last). The pull request's own checks run them again.
- No illegal move in any strong table of the four machines, and the card tables were the same everywhere.
- Raw lines: `lines/1` to `lines/4`. Reading: `results/reading.txt`, each pair alone in `results/each-pair.txt`. Again with `read.py read OUT1 OUT2 OUT3 OUT4`.

## Full size, as the rented job measured it (13:58 UTC)

- **Foreign sizes cost `big-tree` 3.14 ± 0.12 among five of the outside bot:** 2.24 ± 0.08 before the flop, 0.71 ± 0.03 on the flop, 0.12 ± 0.01 later. That is an upper limit. The second way of measuring says 1.19 ± 0.23.
- **No reading rule can repair the part before the flop.** The outside bot's sizes there lie beyond our smallest and largest, so the file always takes the end size, and it has no other answer stored.
- **The repair without training that is known to work there** lets the outside bot's file answer after a foreign size. It loses 2.14 ± 0.16 at the weak tables.
- **This test agrees with that picture:** the cost is real against that one bot, and what repairs it costs elsewhere.
