# Two files: a practised strategy for hands against players who are surely unlike us ($0, 25 December 2026)

**No. The best of four candidates wins a little at weak tables, but far too little to win an exam.**

- It is today's bot with a second file that practised with weak players (T with `gr10`). At tables whose players it never practised with, it wins **3.4 ± 1.2 bb/100 more** than today's bot, and it is as safe.
- At the exam's three kinds of weak player it is about level (+2.6 ± 2.3, +1.6 ± 2.7, -1.0 ± 1.6), and among strong strangers it loses 0.5 ± 0.2. **Its chance to pass the exam is one in ten.** One half was asked.
- The other three fail earlier. On top of the next council a second file wins nothing at all.

The rule, the prices and the four candidates were written down before anybody saw a figure ([`PLAN.md`](PLAN.md)). Six machines played, the rows were read once ([`reading.txt`](reading.txt)). Nothing is adopted. The switch stays in the code, off by default.

**Like you're five.** We gave our player a second brain that is good at beating bad players. It does beat them. But a clever player can pretend to be bad to wake it up. So everybody has to pay more before we play boldly, and then our first brain gets to play boldly less often. In the end we win about the same as before.

## What it is

Our council plays one careful strategy file and changes single moves. Here it gets a second file that practised with weak players in one seat of ten (`gr10`) or one of five (`td20`). At our first decision of a hand, if everybody still in is surely unlike us and has already given enough away, the whole hand is played from that file. Such a hand costs those players' accounts a small price c, and a hand with the council open costs P.

| | Its words | Price P | c with `gr10` | c with `td20` |
| --- | --- | --- | --- | --- |
| Today's bot | `credit=7.5` | 0.06 | | |
| **T,** today's council and the switch | `credit=7.5` | 0.11 | 0.05 | 0.04 |
| The next council alone | `agree=off&bluffs=agree&credit=5` | 0.16 | | |
| **V,** the next council and the switch | the same | 0.20 | 0.06 | 0.04 |

`gr10` practised with invented players and amateurs, `td20` with learned types and doubles of real people. **A table is honest for a file if it never practised with the makers of its players.** Figures in brackets are from related tables, and nothing there is called strength.

## What it wins at weak tables

bb/100 more than today's bot. Every changed move and every hand of the second file was played out 60 times against the very players. 180 sessions of 300 hands at an honest kind, 60 at a related one.

| | formula | amateur | learned | folk | gut | **Honest kinds together** |
| --- | --- | --- | --- | --- | --- | --- |
| **T, `gr10`** | (+0.8 ± 2.3) | (+6.5 ± 3.7) | -1.9 ± 0.9 | +3.8 ± 1.8 | +8.1 ± 2.9 | **+3.4 ± 1.2** |
| **T, `td20`** | -1.0 ± 1.6 | +0.7 ± 1.9 | (-2.3 ± 1.8) | (+0.9 ± 3.3) | +4.6 ± 2.8 | **+1.4 ± 1.2** |
| **V, `gr10`** | (+2.9 ± 4.1) | (-5.7 ± 4.5) | -3.5 ± 1.2 | +7.6 ± 2.8 | +28.4 ± 4.0 | **+10.8 ± 1.7** |
| **V, `td20`** | +3.0 ± 2.5 | -10.4 ± 2.1 | (-4.2 ± 2.4) | (+3.7 ± 4.3) | +24.3 ± 4.3 | **+5.7 ± 1.8** |
| The next council alone | +4.7 ± 2.3 | -7.0 ± 2.2 | -2.4 ± 1.0 | +5.2 ± 2.7 | +26.1 ± 2.9 | |

**V's big figures are the next council's and not the second file's.** Against the next council alone V wins +1.1 ± 1.5 with `gr10` and -2.5 ± 1.4 with `td20`.

## Why so little arrives: the gate and the price

**The gate.** The second file plays only when everybody still in is surely unlike us. That is 27 to 44% of the hands for T and 14 to 33% for V, but only 3 to 5% against learned players, who play too much like us (11 to 22% in the exam's seating, where models that know their makers sit too). Among strong strangers it is 0.1 to 0.5%.

**The price.** On top of the second file an open hand is worth more to an attacker. So everybody has to pay more before our council may act, 0.11 blinds a hand instead of 0.06 for T, and it acts less often. The second file's own hands win 5 to 8 bb/100, and the dearer council loses 4 to 8. Plain mean of the honest kinds:

| | The second file's hands win | The dearer council loses | Left |
| --- | --- | --- | --- |
| T, `gr10` | +7.6 | -4.2 | +3.4 |
| T, `td20` | +7.5 | -6.1 | +1.4 |
| V, `gr10` | +5.5 | -4.4 | +1.1 |
| V, `td20` | +5.2 | -7.7 | -2.5 |

The middle column is the difference of the other two. It holds the higher price and the wider "maybe one of us" (our file, the second file, or a switcher between them).

In the exam's seating the same happens to T with `gr10`: its second file wins +5.4 ± 0.7 at formula, +6.8 ± 0.8 at amateur and +3.0 ± 0.6 at learned, and the dearer council loses 2.7, 5.2 and 4.0.

## The chips really won

The same sessions with all their luck. They decide nothing and say nothing else.

| | formula | amateur | learned | folk | gut | Honest kinds together |
| --- | --- | --- | --- | --- | --- | --- |
| T, `gr10` | (-2.9 ± 4.5) | (+2.4 ± 4.7) | +0.2 ± 1.4 | -1.5 ± 3.8 | +9.1 ± 6.1 | +2.6 ± 2.4 |
| T, `td20` | -1.5 ± 2.4 | -0.9 ± 3.0 | (-1.2 ± 2.8) | (-4.1 ± 6.9) | +5.9 ± 5.2 | +1.2 ± 2.2 |
| V, `gr10` | (+9.1 ± 4.8) | (-6.2 ± 6.2) | +0.5 ± 1.9 | +9.1 ± 4.4 | +30.2 ± 7.7 | +13.2 ± 3.0 |
| V, `td20` | +5.3 ± 2.9 | -10.8 ± 3.3 | (+0.9 ± 3.1) | (+7.7 ± 7.5) | +24.6 ± 6.7 | +6.4 ± 2.7 |
| The next council alone | +5.9 ± 2.7 | -10.2 ± 3.1 | -1.2 ± 1.7 | +7.7 ± 4.4 | +25.3 ± 5.0 | |

## The rule

| | Line | T, `gr10` | V, `gr10` | T, `td20` | V, `td20` |
| --- | --- | --- | --- | --- | --- |
| a | At least +3 over today's bot, 2.5 errors | **yes,** +3.4, 2.9 errors | yes, +10.8 | **no,** +1.4 | yes, +5.7 |
| a | At no kind behind it by 2.5 errors | yes | **no,** learned | yes | **no,** amateur |
| b | At least +3 over the same council without the file | is line a | **no,** +1.1 | is line a | **no,** -2.5 |
| c | As safe as today's bot against somebody who plans | yes | yes | yes | yes |
| d | Among strong strangers the file loses at most 0.4 | yes, 0.02 | yes, 0.01 | yes, 0.01 | yes, 0.01 |
| e | Alone with weak players it loses at most 0.06 a hand more | yes, 0.024 | yes, 0.024 | yes, 0.023 | yes, 0.023 |
| f | The chance to pass the exam is one half or more | **no,** 0.10 | no, 0.13 | no, 0.12 | no, 0.12 |

**Why line f says no to T with `gr10`.** In the exam all four kinds of model sit, also those that know the makers of the players. There T wins +2.6 ± 2.3 at formula, +1.6 ± 2.7 at amateur and -1.0 ± 1.6 at learned, and loses 0.5 ± 0.2 among strong strangers. Those 0.5 come from the council's changed moves and not from the second file's hands (0.0). Asked afterwards, deciding nothing: with no loss at all among strangers the chance would still be only 0.21.

## What somebody could do who fakes weakness on purpose

He acts weak, fills his account on purpose and then strikes, five of ours at the table, over 300 hands. The best plan by each attacker, bb/100, and its upper bound:

| | `trap6` | `off6` |
| --- | --- | --- |
| Today's bot | +8.1 (+14.5) | +5.1 (+23.8) |
| T, `gr10` | +7.2 (+10.3) | +7.1 (+16.2) |
| T, `td20` | +5.6 (+10.2) | +5.2 (+11.7) |
| V, `gr10` | +4.8 (+7.7) | +4.7 (+6.6) |
| V, `td20` | +5.3 (+9.1) | +4.8 (+7.0) |

- So at these prices the switch opens no bigger door than today's bot has. That is what the prices are for, and it is what they cost. Today's bound isn't under +5 either. For that T with `gr10` would need P 0.20 and c 0.10.
- **New names.** Somebody who comes back under a new name every 10 to 25 hands and acts weak first wins up to +19 bb/100 from today's bot, +16 from T, +18 from V and +23 from the next council alone (`../planner/EQUAL_SAFETY.md` on `claude/outside-base-1`). He needs five of ours at one table and has to know our accounts. This hole is old, and the second file doesn't make it bigger.
- **Alone with one of ours among weak players,** one account, 300 hands: +6.7 at today's bot, +6.5 to +8.0 at the four candidates, +9.5 at the next council alone. A sum on paper, from a strike that was measured at V's words only.
- **One strong stranger among five of ours** gains nothing that can be seen (24 sessions, the same branch).

## Thinking time

18 thousandths of a second a move with the second file, 13 to 15 without (four threads, a small file, mean of 4 sessions).

## What it can't tell

- **Small files.** 20 and 60 card groups, not our best file. With a stronger first file both columns can move.
- **The luck of a training.** Two or three trainings of each file stand in the figures. They agree within their errors: T with `gr10` +2.0 ± 1.7, +5.0 ± 2.2 and +3.7 ± 2.3, T with `td20` +1.2, +1.1 and +2.2.
- **The best of four** always looks a little too good. It doesn't matter here, because it failed.
- **Our own attackers** set the prices. A better one would ask for a higher price, and that makes the answer a clearer no.

## When it would be worth asking again

These are sums made afterwards with `chances.py`. They decide nothing. **Two things have to change, and one alone isn't enough:**

| T with `gr10` in the exam | Loses 0.5 among strong strangers, as now | Loses nothing there |
| --- | --- | --- |
| The price eats what it eats now | **0.10** | 0.21 |
| It eats half of that | 0.45 | 0.90 |
| It eats nothing | 0.49 | 0.97 |

1. **A cheaper way to be safe,** so that the second file doesn't make the council dearer. `claude/cheaper-safety-1` is looking for one. Half of it would do.
2. **No loss among strong strangers.** The 0.5 ± 0.2 comes from the council's changed moves, not from the second file's hands (0.0 ± 0.0). It is 2 errors, so it may partly be luck.

Then BR6 at full size would have to set the second file's price, and a full-size second file would cost one more training, about $6. **Neither is asked for by this result.**

## The next council alone

It stood at all the tables as a measure (V's words, no second file, P 0.16). Against today's bot: formula +4.7 ± 2.3, **amateur -7.0 ± 2.2,** learned -2.4 ± 1.0, folk +5.2 ± 2.7, gut +26.1 ± 2.9.

**Could it go to the exam alone, with real people as a fourth kind of table? No.** It is 3.1 errors behind at the amateurs, and the exam lets nobody be behind at a kind.
One caution: at these tables the council had to do without the models that know the players' makers. In the exam all four kinds sit, and it wasn't played alone that way. V with a second file was, and stands at -3.1 ± 2.8 at the amateurs there, with +10.8 ± 3.1 at formula, +7.2 ± 2.0 at learned (both files together) and -0.3 ± 0.3 and -0.4 ± 0.3 among strong strangers. That gives a chance of about 0.1. So the answer is the same, and the hole there is probably smaller than 7.

## Where things are

`two_files.sh` plays everything (`ME=... bash two_files.sh all`), `read.py` reads it, `prices.txt` holds the prices and `known.txt` what earlier studies had measured. `own.txt` is line c. The tables' rows are on the machines' own branches (`PLAN.md`, 23:06 UTC), the strikes in `rows-main.tar.gz`. Seeds 1,318,651 to 1,318,700, weak players 1,316,628 and the folk's open people of 1,317,856.
