# The rented job after the third exam: what it found (25 December 2026)

Read once each, by the programs and the bars that were written before the launch (`PLAN.md`). Nothing here adopts or drops a version.

## 1. At tables of single real people (read at 12:21 UTC)

**Our best bot and the old rule engine B0 can't be told apart there.** Our bot wins 41.8 ± 2.2 bb/100, B0 45.7 ± 2.2. On the same cards the difference is **-3.8 ± 2.3**, so with 95% certainty it lies between -8.4 and +0.7. At the exam's three weak kinds our bot is 6 to 13 ahead of B0.

**Our best bot and the outside bot's file with the same council can't be told apart either:** +5.6 ± 3.0 for ours over the 600 tables that both have played (between -0.4 and +11.5). These tables speak for neither.

1,000 tables of 300 hands, no rake. Each weak player is made of one real person from recorded hands without names, and doesn't adapt. Same seat, cards and people for everybody:

| bb/100, ± one error | Tables | All |
| --- | --- | --- |
| **Our best bot: `big-tree` with today's safer council** | 1,000 | **+41.8 ± 2.2** |
| `big-tree` alone | 1,000 | +24.2 ± 2.0 |
| `big-tree` with the average at 0.24 (not chosen, not safe-tested on this file) | 1,000 | +50.1 ± 2.3 |
| R4 alone | 1,000 | +16.6 ± 2.1 |
| B0, the old rule engine | 1,000 | +45.7 ± 2.2 |
| The outside bot's file with today's council | 600 | +37.1 ± 2.7 |
| The outside bot's file alone | 600 | +20.3 ± 2.7 |

| Table by table, on the same cards | Tables | Difference |
| --- | --- | --- |
| **Our best bot minus B0** (main question 1) | 1,000 | **-3.8 ± 2.3** |
| **Our best bot minus the outside bot's file with the council** (main question 2) | 600 | **+5.6 ± 3.0** |
| What today's council adds to `big-tree` | 1,000 | +17.6 ± 1.2 |
| What it adds to the outside bot's file | 600 | +16.8 ± 1.4 |
| The average at 0.24 minus today's council, on `big-tree` | 1,000 | +8.3 ± 1.9 |
| `big-tree` alone minus R4 alone | 1,000 | +7.6 ± 1.8 |
| `big-tree` alone minus the outside bot's file alone | 600 | +4.5 ± 2.9 |

`results/page.txt` has the same tables in blocks of 200.

**What it means**

- **What was said beforehand came true in half:** "B0 stays ahead" was expected. It is ahead in the figures, but not clearly any more. On a lab file and on the outside bot's file it was 13 and 8 ahead.
- **The bigger tree itself wins more from people like these:** 7.6 ± 1.8 more than R4, where the exam's three weak kinds saw 2.4 ± 0.1.
- **The council earns its place:** +17.6 ± 1.2, more than the +12.8 ± 0.5 at the exam's weak kinds.
- **There is more to win.** The council that lets its kinds vote by their average wins 8.3 ± 1.9 more on the same cards. It isn't chosen and hasn't passed a safety test on this file. The next version is being made from it (`../../council/next_version/`).
- **Our bot isn't the best at every weak table yet,** and a rule engine written by hand is level with it. That is the case for the next council.

**The checks held:** both known readings (two simple bots, and the outside bot's file at 20 of the tables) came out the same to the last digit, on another kind of processor. So the figures may stand beside B0's and the outside bot's tables. The step took 9 minutes.

## 2. BR6 against `big-tree` in its own tree

Playing since 12:12 UTC, expected at about 13:00 UTC. The bar stands in `PLAN.md`: up to +6.18 bb/100 there is no hole.
