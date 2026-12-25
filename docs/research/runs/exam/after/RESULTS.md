# The rented job after the third exam: what it found (25 December 2026)

Read once each, by the programs and the bars that were written before the launch (`PLAN.md`). Nothing here adopts or drops a version.

## 1. At tables of single real people (read at 12:21 UTC)

**Our best bot and the old rule engine B0 can't be told apart there.** Our bot wins 41.8 ± 2.2 bb/100, B0 45.7 ± 2.2. On the same cards the difference is **-3.8 ± 2.3**, so with 95% certainty it lies between -8.4 and +0.7. At the exam's three weak kinds our bot is 6 to 13 ahead of B0.

**Our best bot wins clearly more there than the outside bot's file with the same council: +7.7 ± 2.4** (95%: +2.9 to +12.4). That is the planned reading over all 1,000 tables, finished at 19:07 UTC, once the outside bot's last 400 tables (#403) lay beside ours. The first reading had only 600 of them: +5.6 ± 3.0, not told apart.

1,000 tables of 300 hands, no rake. Each weak player is made of one real person from recorded hands without names, and doesn't adapt. Same seat, cards and people for everybody:

| bb/100, ± one error | Tables | All |
| --- | --- | --- |
| **Our best bot: `big-tree` with today's safer council** | 1,000 | **+41.8 ± 2.2** |
| `big-tree` alone | 1,000 | +24.2 ± 2.0 |
| `big-tree` with the average at 0.24 (not chosen, not safe-tested on this file) | 1,000 | +50.1 ± 2.3 |
| R4 alone | 1,000 | +16.6 ± 2.1 |
| B0, the old rule engine | 1,000 | +45.7 ± 2.2 |
| The outside bot's file with today's council | 1,000 | +34.1 ± 2.1 |
| The outside bot's file alone | 1,000 | +18.1 ± 2.1 |

| Table by table, on the same cards | Tables | Difference |
| --- | --- | --- |
| **Our best bot minus B0** (main question 1) | 1,000 | **-3.8 ± 2.3** |
| **Our best bot minus the outside bot's file with the council** (main question 2) | 1,000 | **+7.7 ± 2.4** |
| What today's council adds to `big-tree` | 1,000 | +17.6 ± 1.2 |
| What it adds to the outside bot's file | 1,000 | +16.0 ± 1.1 |
| The average at 0.24 minus today's council, on `big-tree` | 1,000 | +8.3 ± 1.9 |
| `big-tree` alone minus R4 alone | 1,000 | +7.6 ± 1.8 |
| `big-tree` alone minus the outside bot's file alone | 1,000 | +6.1 ± 2.3 |

`results/page-all-1000.txt` has the same tables in blocks of 200, `results/page.txt` the first reading, as the machine printed it.

**What it means**

- **What was said beforehand came true in half:** "B0 stays ahead" was expected. It is ahead in the figures, but not clearly any more. On a lab file and on the outside bot's file it was 13 and 8 ahead.
- **The bigger tree itself wins more from people like these:** 7.6 ± 1.8 more than R4, where the exam's three weak kinds saw 2.4 ± 0.1.
- **The council earns its place:** +17.6 ± 1.2, more than the +12.8 ± 0.5 at the exam's weak kinds.
- **There is more to win.** The council that lets its kinds vote by their average wins 8.3 ± 1.9 more on the same cards. It isn't chosen and hasn't passed a safety test on this file. The next version is being made from it (`../../council/next_version/`).
- **Our bot isn't the best at every weak table yet,** and a rule engine written by hand is level with it. That is the case for the next council.

**The checks held:** both known readings (two simple bots, and the outside bot's file at 20 of the tables) came out the same to the last digit, on another kind of processor. So the figures may stand beside B0's and the outside bot's tables. The step took 9 minutes.

## 2. BR6 against `big-tree` in its own tree (read at 12:48 UTC)

**No hole.** BR6, the attacker that learns, wins 1.66 ± 0.44 bb/100 from `big-tree` in its own tree, and 1.18 ± 0.46 from R+ in R+'s. **That is 0.48 more, and 5 were allowed.** The bar was written before the exam (`PLAN.md`).

This was the one check that the third exam had missed. It is made now, so our best bot stays: `big-tree` with today's safer council.

| BR6 in the seat | Wins from `big-tree`, bb/100 |
| --- | --- |
| Small blind | -23.4 ± 1.2 |
| Big blind | -46.2 ± 1.3 |
| First to act | +12.8 ± 0.8 |
| Second | +16.5 ± 0.9 |
| Third | +21.5 ± 1.1 |
| Button | +28.8 ± 1.3 |
| **All, 6 million hands** | **+1.66 ± 0.44** |

- 5,049,849,407 rounds in 34 minutes on 64 cores, 78 GB of memory at most. Seed 1,316,715, as the exam would have done it.
- **What it doesn't show:** BR6 plays the same tree and the same card groups as the file, and it is trained for as long as in every exam, not to the end. It says that no easy hole is there, not that a perfect attacker would win only this.
- BR6 plays against the file alone. An attacker against the file with the council is another question (`../../council/room_safety/`).

## 3. The job itself

- **$1.22 of the $5 cap,** 12 minutes to come up, 9 for the tables, 35 for BR6. No Spot stop, no step failed. The machine and its disk deleted themselves; `leftovers` found neither.
- `results/page.txt` is the reader's page as the machine printed it, `results/raw.tar.xz` holds all 14 result files with the rows of the 1,000 tables (sha256 `8c5d8932...`). Printed again from them: every figure of our own bots is the same.
