# Our bot at other stack sizes: how big is the hole? (from 29 December 2026, $0)

## Like you're five

Our bot learned poker at a table where everybody always has exactly 100 chips. At a real table one player has 20, one has 60, one has 300. We want to know how much our bot loses there because it never practised it. So we make a second bot that did practise with 50 chips, and a third with 200. We put each of them in the same chair as our bot, with the same cards. What they win more is the hole. Then we let our bot think before it moves, as the real one does, and look how much of the hole is left.

**Status (29 December, 21:30 UTC): the lab files are training. Nothing has been counted yet.**

## The plan, written before any counted hand

**The files.** One recipe, that of `../council/planner/weak.sh train` (tree `six-mwi` with merged limps, 128 hands a deal), with two changes that hold for every file alike:

- **30 card groups, not 60.** The tree at 200 blinds has 2.5 times as many places as at 100. With 60 groups it doesn't fit into 15 GB.
- **20 million rounds each, not 40 minutes each.** Other work runs beside the training, so the clock would give each file another amount of practice.

| File | Blinds | Card groups | Seed | Who |
| --- | ---: | --- | ---: | --- |
| `o100` | 100 | `k30` | 1,320,741 | Our bot today |
| `o100b` | 100 | `k30` | 1,320,742 | The same recipe again: the luck of training |
| `o50`, `o200` | 50, 200 | `k30` | 743, 744 | Our bot if it had practised there |
| `s100`, `s50`, `s200` | 100, 50, 200 | `k30s`, their own | 745, 746, 747 | The strangers |

**Another way than the brief's: the strangers get card groups of their own** (seed 1,320,748), not only another training seed. A file wins more among players who sort cards as it does (audit, 23 December), and here that would flatter the D-file.

**The figure.** Everybody at the table has D blinds. The D-file and the 100-file sit in the same chair, on the same cards, against the same five. **The price of the wrong depth is what the D-file wins more**, in bb/100, chips with all-in equity (`exam play --stacks D`, new here and off without the word). Two kinds of table:

- **strong:** five of the stranger that was trained at D;
- **weak:** the exam's three kinds, tuning players 1,316,672 (`formula`), 673 (`amateur`), 674 (`learned`); the figure is the mean of the three.

Every file reads bets as our best bot does: `read=never-all-in+near-all-in+tiny-first`.

**With the thinking on.** The search of our best bot (`over:...`, word for word as in `../exam/thinker/FROZEN_FIVE.md`) over each of the two files. What the thinking adds to a file is counted at its forks (`../exam/thinker/README.md`; `forks --stacks D`), because in plain chips it would take weeks. So:

```text
price with thinking = price without + (what thinking adds to the D-file) - (what thinking adds to the 100-file)
```

**The bars.**

1. **The check first.** `o100b` against `o100` at 100 blinds. Their difference is only the luck of training. A price counts as clear when it is above 2.5 of its own errors **and** above twice that difference.
2. **The stop rule of the brief:** if with the thinking on the price plus two errors is under 1 bb/100 at 50 and at 200 blinds, among strangers and at the weak tables, no mend is needed.
3. **A mend is tried** if the price with the thinking on is 1 bb/100 or more at any of them.
4. Every count is read once, when it is complete. No count is made longer because of what it says.

**What may hide something**

- **Small files.** 30 card groups play worse than 200, and the thinking helps a coarse file more than a fine one. So the share that the thinking mends is probably too high here, and the price without it is the safer figure.
- **`o200` has 2.5 times as many places and the same practice.** It is a weaker 200-file than `o100` is a 100-file, so the price at 200 is too low rather than too high.
- **One training a file.** The luck of one training is about what the check shows, and it is in every price.
- **The tree is `six-mwi`, not `five`'s.** `five` knows two more flop sizes and more re-raises before the flop. The reading of an all-in, which is what stack sizes change most, is the same code.
- **The council isn't in the counts.** It is in step 1 (does it play at all, does it stop?).
- **At the weak tables the players were made for about 100 blinds** (`learned` from people with 50 to 250). Nobody knows whether real people play like them with 50 or 200.
- **All five others have D, and they are right for D.** At a real table the others are wrong for their depth too, and that takes something back.
