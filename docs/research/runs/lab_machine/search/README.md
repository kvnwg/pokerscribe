# Full search on the big machine: what an hour buys

**26 December 2026, $0. The job is ready and tried in miniature. Nothing is launched by this page: the free test comes first (section 3).**

**Like you're five.** Our best file plays from a book. Full search closes the book after the flop and works each move out by itself. That takes seconds instead of microseconds. Does it win more? To find out we can rent a computer with 64 cores by the hour. This page says how sure we are after one hour, and after three.

"Full search" here: the flop, the turn and the river, in pots of two. The file plays the rest. ± is one standard error, figures are bb/100 (big blinds per 100 hands). "Clear" means 2.5 errors.

## 1. What the money buys

**One hour ($1.50) shows a gain of half a big blind per 100 hands among strangers with the quick setting, and of 0.8 to 1.0 with a finer one.** By chips alone the same answer would take about 70 times as many hands.

"Search minus file", the error of each answer. The right column is what $5 can buy: three hours is the most that a job may take, and they cost $4.53.

| | **One hour, $1.49** (39 minutes of play) | **Under three hours, about $4.20** (150 minutes of play) |
| --- | --- | --- |
| Among strangers, each of three | 0.36 | 0.23 |
| **The three strangers together** | **0.21: clear from 0.5** | **0.13: clear from 0.3** |
| `formula`, `amateur`, `learned` | 0.96, 1.05, 0.50 | 0.59, 0.61, 0.29 |
| **The three weak kinds together** | **0.50: clear from 1.3** | **0.30: clear from 0.7** |
| One stranger among five of it | 1.00 | 0.50 |
| Attacker `fcpa6` | 1.47 | 1.04 |
| Attacker `wide-T` | left out | 4.69 |

**These are the figures of the quick setting. A finer one is dearer** (added 01:30 UTC). The reviewer found that the turn's shortcut (`live-turn=48/16/...`) gives away much of what search repairs there, and advises solving the turn to its end (`REVIEW_1.md` on `claude/weak-seats-1`). On the same 160 hands here that took 3.7 times as long. The errors for the same money are then 1.9 times as large:

| With the turn solved to its end | One hour, $1.49 | Under three hours, about $4.20 |
| --- | --- | --- |
| **The three strangers together** | **0.40: clear from 1.0** | **0.25: clear from 0.6** |
| **The three weak kinds together** | **0.96: clear from 2.4** | **0.58: clear from 1.4** |
| Attacker `fcpa6` | 2.83 | 2.00 |
| Attacker `wide-T` | left out | 9.02, too much to pass its limit |

So what the quick setting shows in one hour takes this one about 160 minutes, $4.05. A finer stop costs a little more on top and wasn't timed here.

**The final plan's setting lies between the two** (`98/16/s60`, on the turn `48/400/s200`, a stop at 0.4%; 01:42 UTC). On the search page's practice hands it takes 1.76 core seconds where the turn solved to its end takes 2.49, on other hands. So it is about 2.6 times the quick setting's time, and its errors are about 1.6 times as large: in one hour 0.34 among strangers, 0.81 over the weak kinds, 2.4 at `fcpa6`. That is a rough figure until its own rows give the time. The sizes in `plan.json` are set anew then.

**Clear twice, on fresh hands** (the quick setting)**:** split the three hours in halves. A gain that is truly 0.7 among strangers, or 1.6 over the weak kinds, then comes out clear in both halves four times in five.

**Beside the exam's own rules for a bot that searches** (`tools/exam/read.py`; the counting by forks isn't one of its rules yet):

- An error of at most 1.25 counts as full size there, at each table. One hour is under that at every honest table.
- `fcpa6` may win 10 more than from the fixed file, error included. With what we know of `big-tree`, search could lose up to 4.5 to it and still pass, after one hour already.
- `wide-T` is the dear one. Search thinks in 27 of 100 hands there, among strangers in 5 of 100. Its answer is worth something only under an error of about 8, and that takes 17 minutes alone. So it is in the three hours only: there search could lose up to 5.8 and still pass the limit of 20.

**How fast it goes:**

| Table | Core seconds a hand, here | Hands a minute, there | Decisions a second | Forks priced a second |
| --- | --- | --- | --- | --- |
| Strangers | 0.24 | 15,500 | 46 | 34 |
| One stranger among five of it | 0.20 | 18,300 | 62 | 37 |
| `formula` | 0.19 | 19,800 | 53 | 38 |
| `amateur` | 0.18 | 20,700 | 52 | 36 |
| `learned` | 0.28 | 13,200 | 39 | 32 |
| `fcpa6` | 0.42 | 8,900 | 36 | 22 |
| `wide-T` | 3.72 | 1,000 | 17 | 16 |

A decision is one that search works out. It takes 1.2 to 1.7 core seconds, at `wide-T` 3.6. A fork is a decision where it doesn't do as the file does.

**How far to trust this:**

| What could differ | What it does to the errors |
| --- | --- |
| **The core.** A rented core is taken as 1.15 of ours. The old search ran at 0.95, the council at 1.6 | 10% larger to 15% smaller |
| **The spread between hands**, measured on 480 to 3,600 hands a table | About 25% either way, at `formula` and with one stranger among five 30% larger to 45% smaller |
| **The leaf setting.** Measured with the search page's example, `live=98/8/s60`. Finer settings took 3.1 to 3.7 times as long | 1.8 to 1.9 times as large for the same money |
| **The file.** A lab file sat here, stretched to 200 card groups. The search page has timed `big-tree` itself: 1.3 s a decision as well, and 3.4 GB | Time: none seen. Spread: not known |

**The same for nothing.** One rented hour is 10 hours of a free machine with 4 cores, and three are 39. Four free machines play the one-hour job in under three hours, and `big-tree` itself may sit on them now. So money buys time here, not a better answer. It pays when the free test says yes and the exam-size answer is wanted the same day.

## 2. What the job needs

`plan.json` is the one-hour job, `search.sh` its steps, run by `../lab.py`. It seats the player that the search page's own test seats (`../../search_road/programs/match.sh`), counts with the exam page's program and reads with its reader. **It doesn't replace the search page's lab test.**

| Step | Minutes | What |
| --- | --- | --- |
| Up | 10 | |
| `build` | 3 | The counting program |
| `strangers` | 13 | 81,920 hands among each of our two strangers, 20,480 with one stranger among five of it |
| `weak` | 12 | 61,440 `formula`, 81,920 `amateur`, 40,960 `learned` |
| `outside` | 7 | 81,920 hands among five of the outside bot |
| `attackers` | 10 | 81,920 deals of `fcpa6` |
| `read`, down | 4 | |
| **In all** | **59** | **$1.49, cap $2.25** |

For three hours only the numbers, minutes and limits of the steps change (`THREE_HOURS` in `buys.py`), and `wide-T` comes in. That makes 167 minutes and $4.20, with a cap of $4.53.

**Files:** `big-tree`'s small form (0.99 GB), our two strangers, the outside bot (28 GB). All four are known to `lab.py`, with their sha256. **No leaf tables:** those for `big-tree` would be 304 GB, and the machine has 134 GB of memory.

**Memory:** about 5 to 8 GB of its own. Measured 2.04 GB with one thread and 0.04 more for each further one, 1 to 2 GB more for a stranger's file, and some for the solves that it keeps. The files are read from the disk's cache and all fit beside it.

**What saves time:** a hand whose pot at the flop is under 20 big blinds is looked at with the chance pot / 20, and then counts that much more. The mean stays the same. For the same error it takes about 40% of the time among strangers, at `learned` and at `fcpa6`, 60% at `formula`, 70% at `amateur` and 90% at `wide-T`.

**The try here** (lab files, 40 hands a table, practice seeds): all steps in order in 4 minutes 25, every table but the outside bot's, whose 28 GB aren't here; `wide-T` in a go before that. The same command a second time played nothing again and ended after 3 seconds. The searcher never contradicted itself (`odd` was 0).

## 3. What is still missing before a launch

**In the way:**

1. **The free test first.** The search page plays `big-tree` with full search against strangers, the outside bot and the weak kinds tonight, $0. If it loses clearly, this job isn't launched. On the river alone the outside bot's fine file gained nothing (`../../search_road/README.md`, section 2), so a yes isn't sure.
2. **The leaf setting** that page chooses. It goes into `SEARCH` in `plan.json`. If it is dearer than the example, the errors above grow as the table says.
3. **Three things on main:** leaf values on the spot, the counting program with its reader, and this folder. **They are there since the pull request that brought this page.**
4. **The counting program's own trial**, read by its own rules. It is playing. Its first row agrees with the chips (a bad searcher among copies: +37.65 ± 0.28 by forks, +37.41 ± 0.84 in chips).
5. **The owner's yes to this very job, with its cap.**

**What it can't say, even then:**

- **It adopts nothing.** Its seeds are practice seeds, and the exam has no rule yet for counting by forks. The exam page proposes one. A judging run needs that rule, judging seeds, and both halves written down before.
- **Our best bot is `big-tree` with the safer council.** Here search sits on the file alone. The counting program can seat both together since tonight. Nobody has read that yet.
- **Pots of three and more** stay with the file, and count as zero gain.
- **`off6` and `trap6`** can't sit in the counting program yet. An attacker who bets sizes that no tree knows is `wide-T` alone.
- **The rented core's speed for this code** is known after the first step only. If it is slower than thought, the cap cuts the last steps, and the page says so.

## How it was measured

On 4 cores, one table number a core, all four busy, 25 and 26 December.

- **The file.** Our lab file of 20 card groups, written again with 200 (`engine/crates/blueprint/examples/stretch.rs`): it plays as before and has as many places as `big-tree`, 8.25 billion (600 MB in the small form). It is a coarse player, so **what search won here says nothing about `big-tree`, and isn't reported.**
- **The rows** are in `measured/`, a line a table number, as the counting program wrote them. `python3 buys.py` makes every table above from them. 20 hands a number among strangers and at the weak kinds, 10 at the others.
- **The error** comes from the spread between table numbers, as the reader takes it.
- **How busy 64 cores are:** 0.85 is assumed. Played through with the measured times, pieces of 2 to 10 minutes gave 0.85 to 0.98 at the honest tables, 0.89 to 0.94 at `fcpa6` from 5 minutes on, and 0.72 to 0.84 at `wide-T`.
- **The program needs 16 to 24 seconds before it plays**, so each table is one piece. A Spot stop costs one piece, ten minutes at most.
- **Leaf values cost the same** with 200 groups in the small form as with 20 in the ordinary one (2.1 s a flop with 49 cards, 6.7 to 7.0 with 100, 15.7 to 16.0 with 245, one core).
- **Seeds** 1,319,281 to 1,319,320, "lab-search" in `../../../seeds.json`, for the job and its next try. The rows in `measured/` and the first try used 1,319,001 to 1,319,009 and 1,319,040 to 1,319,053, which belong to two other studies. That was seen only when the branches came together. They measured time and spread, never strength, on other files, so nothing read elsewhere is touched. No judging or held-out seed.
