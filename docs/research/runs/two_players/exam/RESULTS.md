# What the two-player exam says: it didn't pass

## Like you're five

Two bots sat in the same chair at a table for two: our best bot as it is, and the same bot with a second book that is only about two players. Against strong players the second book is far better. Somebody who knows the old bot by heart takes everything from it, and from the new one hardly anything. But against weak players
the old bot, which never gives up a hand at the start, earns just as much: weak people seldom make it pay for that. The rule said that the new bot may be behind nobody, not even by bad luck. At the weak tables luck was much too loud to show that. So it didn't pass.

**Read once, 1 January 2027, 16:51 UTC, when all 212 pieces were there and pushed unread. The rule ([`PLAN.md`](PLAN.md), section 4) says: NOT PASSED, neither form. Nothing is put into the bot and, by the rule, nothing is proposed.** $0, offline. All figures are measured, bb/100, with one standard error.

## The figures

300 hands an evening; both bots in the same chair with the same cards and the same people. Evenings in each of the two tests, the new forms' and today's. A difference counts only the evenings that both played.

| Against | Evenings | Today's bot wins | `whole` | `careful` | `whole` less today's | `careful` less today's | `whole` less `careful` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `stranger` | 40; 10 | -81.76 ± 17.11 | -7.61 ± 7.77 | -7.61 ± 7.76 | **+50.83 ± 20.40** | +50.69 ± 20.43 | 0.00 ± 0.07 |
| `small` (our own kin) | 40; 10 | -39.38 ± 16.98 | +25.86 ± 8.38 | +26.22 ± 8.29 | **+76.22 ± 20.31** | +76.22 ± 20.31 | -0.36 ± 0.52 |
| `b0` | 32; 10 | -4.05 ± 14.26 | +27.57 ± 8.53 | +24.88 ± 7.11 | +27.73 ± 18.11 | +20.17 ± 17.23 | +2.69 ± 6.90 |
| `formula` | 40; 32 | +88.71 ± 13.03 | +79.87 ± 5.04 | +59.69 ± 3.52 | -12.65 ± 12.09 | -29.38 ± 12.37 | +20.18 ± 4.63 |
| `amateur` | 40; 32 | +50.46 ± 8.64 | +62.18 ± 6.18 | +36.07 ± 5.36 | +6.78 ± 8.37 | -21.14 ± 9.52 | +26.12 ± 5.21 |
| `learned` | 40; 32 | +105.10 ± 12.17 | +93.25 ± 7.96 | +64.28 ± 5.52 | -7.37 ± 12.44 | -38.92 ± 12.22 | +28.97 ± 6.14 |

## By the rule

| | `whole` | `careful` |
| --- | --- | --- |
| 1. A clear win over today's bot, strong ones together, in both tests | **yes:** +47.75 ± 13.05 (3.7 errors), +55.44 ± 18.54 (3.0) | **yes:** +46.07 ± 13.48 (3.4), +51.98 ± 17.86 (2.9) |
| ... or the weak ones together | no: -10.18 ± 10.16, +1.36 ± 7.85 | no: -37.85 ± 10.29, -21.77 ± 8.30 |
| 2. At none of the six more than 2 behind, error included | **no:** `formula`, `amateur`, `learned`, `b0` | **no:** the same four |
| 3. The attacker takes no more from it | **yes:** he takes 30.88 ± 6.87, and **839.77 ± 89.30 from today's bot** | yes, the same bot to him |
| **Passes** | **no** | **no** |

**The council's own question:** at the weak tables it wins +25.18 ± 4.75 and +25.00 ± 3.97, clear twice. Among the strong ones it is at +0.78 ± 2.31, and with its error that may be 3.7 behind where 2 are allowed. So by the rule it stays silent at two chairs.

**Without our own kin** (`stranger` and `b0` alone): `whole` is +39.28 ± 13.64 ahead of today's bot, `careful` +35.43 ± 13.36. Both tests together; no clear win in each was asked of it.

## What can be believed, and what can't

- **Among strong players the book is far better: about +52 ± 11.** And today's bot at a table for two is an open till for anybody who knows it: 840 bb/100 is more than eight blinds a hand. That is what "calls everything before the flop" costs.
- **At weak tables `whole` and today's bot are level, as far as this exam can see:** -4.4 ± 6.4 over the three kinds. Today's bot calls too much at the start, but weak people seldom punish it, and afterwards it thinks on the flop, the turn and the river. The book's form thinks on the river alone, because its tree is too wide for more.
- **The limit was too strict for the size of this exam, and that is my plan's mistake.** An error of 8 to 12 a weak table and 18 at B0 means: only a form that is some 15 to 35 better can show that it isn't 2 behind. The plan called this its narrow place; it was narrower than I wrote. `b0` shows it best: 28 ahead, and it counts as
  "may be behind". To show it for a form that is exactly level, the error would have to be 1, which is some hundred times as many evenings. The rule stands all the same, and its answer is no.
- **`careful` is really behind at the weak tables** (-29.8 ± 6.6 over the three). If the book ever sits in the bot, then with the council.
- **The first figure in the table isn't "the book loses to the stranger".** -7.61 ± 7.77 is level within its error, against a file with other bets and other card groups.

## For the owner's decision

By the rule nothing is proposed. What there is to decide, when the time comes:

1. **Leave it.** Our bot is made for tables of six, and two players are rare there. Today's bot is then weak at a table for two against strong players, and we know how much.
2. **Ask again with a better form and a rule that can be passed.** The better form: the book where the other one plays well or isn't known, and today's way where the council knows that he is weak; or the book with thinking on the turn too, in a smaller tree. A rule that can be passed: the three weak kinds together, and a limit as wide as
   what such an exam can see (with as many evenings as here about 13 behind). Neither is built, and nobody has tried it.

## Decision speed

Core seconds for a dealt hand (the whole table, the other player with it; other work ran beside some of the pieces, so these are upper figures). No guard time, so no fallbacks.

| | Weak tables | `stranger`, `small` | `b0` |
| --- | ---: | ---: | ---: |
| Today's bot | 2.6 | 3.7 to 3.9 | 2.5 |
| Both new forms together | 0.5 to 0.6 | 0.2 | 0.9 |

The book with the thinking on the river, one decision, on a quiet machine: median 0.004 ms, p95 166 ms, p99 355 ms, longest 710 ms ([`../README.md`](../README.md), section 9).

## What else to know

- No bot made an illegal move: 139,200 dealt hands with the new forms, 75,600 with today's bot.
- **Leaning on our other files doesn't work on a shelf yet.** The next bot leans on five files. In the engine a shelf refuses that, and so the book and the next bot can't be one bot before somebody builds it.
- What the plan's section 6 says stays open: somebody who plays weak and then strikes, other stacks, real people.
- The container was restarted once in the night of the exam. The same line went on; only the pieces that were being played began anew.

Rows: `results/rows.tar.xz`. Again: `FILES=... OUT=... python3 docs/research/runs/two_players/exam/duel.py read`.
