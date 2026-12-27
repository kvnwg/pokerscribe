# Full search on our best file: two jobs, and what they cost, rented or free

**26 December 2026, 03:55 UTC, $0. Both jobs are written for the setting that is being tested tonight. Nothing is launched by this page.**

**Afterwards, 26 December, 12:00 UTC: nobody has to play or rent either job.** The free test was opened at 09:00 UTC and answered both questions (`../../search_road/README.md`), and the exam for a bot that thinks now asks them again with all its rules (`../../exam/thinker/`).

- **Does search win more than its file? Yes:** +2.25 ± 0.47 among five of the outside bot.
- **Does it stay hard to beat? So far yes:** he wins 45.3 ± 3.9 less from it at `fcpa6`, and 291 ± 52 less at `wide-T` (only 200 hands).
- **The times below were guessed too low.** They are now measured on `big-tree` itself, on three free machines, worked out for small pots looked at less often as in section 2:

| Table | Hands | Core seconds a hand, guessed | Measured |
| --- | --- | --- | --- |
| Strangers | 20,000 | 0.72 | 0.96 ± 0.02 |
| `formula`, `amateur`, `learned` | 9,000 to 10,000 each | 0.57, 0.54, 0.85 | 0.90 ± 0.03, 0.88 ± 0.04, 1.10 ± 0.04 |
| `fcpa6` | 10,000 | 1.5 | 2.23 ± 0.09 |
| `wide-T` | 200 | 13 | 17 ± 3 |

- **So don't launch either plan as it stands:** at these times `attackers.json` would take about 195 minutes, and a job may take 180.
- **The search itself is being made 5 to 6 times faster** with the same answers (a first reading on 8 practice hands, `../../search_speed/README.md`). With it both jobs would be far smaller than below. Whoever needs one sizes it anew.

Everything below stands as it was written before the test was opened.

**Like you're five.** Our best file plays from a book. Full search closes the book after the flop and works each move out by itself. That takes seconds instead of microseconds. Does it win more, and does it stay hard to beat? Two jobs answer that. This page says how sure we are after each, and how long it takes.

**The short answer:**

- **Nobody has to rent anything.** Both jobs together take ten free machines about 6 hours, for $0. With the first job played twice, as an adoption asks, it's about 9: one night.
- **Rented, both cost about $6.75,** and take 4 and a half hours one after the other, or 2 and a half side by side.
- **The attacker `wide-T` is half of all that.** He makes the bot think in 27 of 100 hands, strangers in about 5.

± is one standard error, figures are bb/100 (big blinds per 100 hands). "Clear" means 2.5 errors. "Free machine": 4 cores, like this one.

## 1. The two jobs

The bot is `big-tree` with full search: the flop, the turn and the river in pots of two, the file plays the rest. It has the setting `full` of `../../search_road/PLAN.md`. It is held against `big-tree`'s plain file, by the way of `../../exam/thinker/README.md`: only the moves where it leaves its file are counted.

### `plan.json`: does search win more than its file?

| | Hands | Error | Clear from | Core hours, here |
| --- | --- | --- | --- | --- |
| Among strangers, each of three | 81,920 | 0.36 | 0.9 | 16 |
| **The three strangers together** | 245,760 | **0.21** | **0.5** | 49 |
| `formula` | 81,920 | 0.83 | 2.1 | 13 |
| `amateur` | 122,880 | 0.86 | 2.1 | 19 |
| `learned` | 40,960 | 0.50 | 1.3 | 10 |
| **The three weak kinds together** | 245,760 | **0.43** | **1.1** | 41 |
| One stranger among five of it | 40,960 | 0.71 | 1.8 | 7 |

### `attackers.json`: does it stay hard to beat?

An attacker sits alone against five bots that search. The exam lets a bot through if he wins at most 10 (`fcpa6`) or 20 (`wide-T`) more than from the fixed file, errors included. From `big-tree`'s plain file he wins -1.21 ± 2.88 and +1.20 ± 4.19 more (25 December). The job measures what search adds to that.

| | Hands | Error | So much may search lose to him, and it still passes half the time | It passes if search changes nothing for him | Core hours, here |
| --- | --- | --- | --- | --- | --- |
| `fcpa6` | 40,960 | 2.1 | 3.9 | 97 of 100 | 17 |
| `wide-T` | 32,768 | 5.9 | 3.9 | **75 of 100** | 118 |
| `wide-T`, twice as long | 65,536 | 4.1 | 6.7 | 95 of 100 | 237 |

- **For `wide-T` one rented job of three hours is a bit short,** if search changes nothing for him. On two lab files he won far *less* from a bot that searches (172 ± 27 and 308 ± 48, `../../exam/thinker/PLAN.md`), and then even 20,000 hands are plenty. The first figures on `big-tree` will say which it is.
- **On free machines take 65,536** (`"wide-t-2"` in the plan: `play wide-t:16384`). It costs ten machines 3 hours more and no money.
- **It speaks for the bot with the council too.** About somebody without notes the council says nothing, and the searcher plays every hand (`claude/one-bot-1`, "Safety"). What an attacker wins who has fooled the council first is another question, and that page plays it.

## 2. What they cost

| | `plan.json` | `attackers.json` | Both |
| --- | --- | --- | --- |
| **Free machines** | 98 core hours | 135 core hours | 233 core hours |
| One machine | 26 hours | 36 hours | 62 hours |
| **Ten machines** | **2.6 hours** | **3.6 hours** | **6.2 hours, $0** |
| Ten, `plan.json` twice on fresh cards | 5.2 hours | 3.6 hours | **8.8 hours, $0** |
| **Rented,** 64 cores by the hour | 116 minutes, $2.93, cap $3.75 | 151 minutes, $3.81, cap $4.53 | $6.74 |

**The whole adoption exam** (council with search against the council, `../../exam/thinker/PLAN.md`) is a little larger than these two: about 500 core hours by its own page, 13 hours on ten free machines. It has its own programs for that, in `kit/` there. One thing from here for its sizes: it plans 20,000 hands of `wide-T`, and those pass only 56 of 100 times if search changes nothing for him. 40,000 pass 83 of 100 times, for 2 hours more on ten machines.

### On free machines

Each machine plays other pieces, and together they are the plan's rows, once each. The same command goes on after a stop, which costs a quarter of an hour at most.

```text
SHARE=3/10 bash docs/research/runs/lab_machine/search/free.sh                      machine 3 of 10, attackers.json
SHARE=3/10 PLAN=plan.json bash docs/research/runs/lab_machine/search/free.sh       the other job
```

- `attackers.json` needs `big-tree`'s small file and nothing else, so it can start on any machine that has it.
- `plan.json` needs the two strangers' files and the outside bot's too (`free.sh` says how to name them). They're large: 5.9 GB for one stranger, 28 GB for the outside bot, or 50 minutes of work for its small form.
- The rows are packed unread into `rows/`.

### On the big machine

`../lab.py` launches either plan: `python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/lab_machine/search/attackers.json price`, and so on (`../README.md`). Its files are known there with their sha256.

| Step | Minutes | What |
| --- | --- | --- |
| Up, `build`, `read`, down | 17 | The same in both |
| `strangers` | 40 | `plan.json`: two strangers, and one of them among five of it |
| `weak` | 42 | `plan.json`: a new table every ten hands |
| `outside` | 17 | `plan.json`: among five of the outside bot |
| `fcpa6` | 18 | `attackers.json` |
| `wide-t`, `wide-t-2` | 58 each | `attackers.json`. If the money ends early, the first half is there |

**Memory:** about 5 to 8 GB. Measured 2.04 GB with one thread and 0.04 more for each further one, 1 to 2 GB more for a stranger's file, and some for the solves that it keeps. No leaf tables: those for `big-tree` would be 304 GB.

**What saves time:** a hand whose pot at the flop is under 20 big blinds is looked at with the chance pot / 20, and then counts that much more. The mean stays the same. For the same error it takes about 40% of the time among strangers, at `learned` and at `fcpa6`, 60% at `formula`, 70% at `amateur` and 90% at `wide-T`.

## 3. What is still missing before a start

1. **The free test first.** Tonight it plays the same bot at `../../search_road/`, and its rows are opened together by 09:00 UTC. If it says no, neither job is played.
2. **The counting program's own trial** (`../../exam/thinker/README.md`): a small lean must still be ruled out.
3. **For a rented one the owner's yes, with its cap.** For the free ones a word on which machines.

**What the jobs can't say, even then:**

- **They adopt nothing.** Their seeds are practice seeds, and the exam has no rule yet for this way of counting. The exam page proposes one.
- **`plan.json` has no council in it.** Our best bot is `big-tree` with the council. "Does search add something on top of the council" is the exam page's question.
- **Pots of three and more** stay with the file, and count as zero gain.
- **`off6` and `trap6`** aren't asked. An attacker who bets sizes that no tree knows is `wide-T` alone.

## 4. How sure the times are

| What | How it was measured | What could differ |
| --- | --- | --- |
| **Time a hand, honest tables** | 5,000 hands of tonight's test, `big-tree` among five of the outside bot: 0.49 decisions a hand, 5.2 core seconds each. With small pots looked at less often that is **0.72 core seconds a hand**, 0.66 to 0.77 by thousands. Only the times were read, no win | The weak tables' own times aren't known yet. They are taken as 3.0 times the quick setting's, as among strangers |
| **Time a hand, attackers** | Only with a quicker setting: 0.42 and 3.72 core seconds, on a lab file. Taken as 3.5 times that now, 1.5 and 13 | **A guess between 3.0 and 4.0.** The test's own rows `fcpa6` and `wide-t` will say it, or a try on this machine after 09:00 UTC. `wide-T` has 11 to 15 in it |
| **Spread of a hand** | 480 to 3,600 hands a table with the quicker setting, on a lab file | About 25% either way, at `formula` and with one stranger among five 30% larger to 45% smaller. The error goes with it |
| **The rented core** | Taken as 1.15 of ours. The old search ran at 0.95, the council at 1.6 | 20% longer to 30% shorter. `plan.json`'s cap leaves room for that. `attackers.json` has nothing to spare: if the core and `wide-T` are both slow, his second half falls out |
| **How busy 64 cores are** | 0.85. Played through with the measured times: 0.88 at the honest tables with pieces of 4,096 numbers, 0.87 at `fcpa6`, 0.85 at `wide-T` with pieces of half an hour | `wide-T` has hands of six minutes. In short pieces the last ones leave cores idle: 0.56 with pieces of ten minutes. A free machine keeps 0.93 to 0.97 of its four cores busy |

`python3 buys.py` makes every table of section 1 from `measured/` and the two plans, and prints this first:

| Table | Hands here | Spread of a hand, by forks | By chips | Decisions a hand | Core seconds a hand, quick setting | The setting that is tested |
| --- | --- | --- | --- | --- | --- | --- |
| Strangers | 3,600 | 104 (79 to 122) | 858 | 0.18 | 0.24 | 0.72 |
| One stranger among five of it | 720 | 144 (82 to 185) | 1,240 | 0.20 | 0.20 | 0.61 |
| `formula` | 3,600 | 238 (131 to 308) | 621 | 0.16 | 0.19 | 0.57 |
| `amateur` | 3,600 | 301 (221 to 366) | 1,259 | 0.15 | 0.18 | 0.54 |
| `learned` | 3,600 | 101 (88 to 113) | 1,149 | 0.18 | 0.28 | 0.85 |
| `fcpa6` | 960 | 421 (323 to 488) | 1,651 | 0.24 | 0.42 | 1.5 |
| `wide-T` | 480 | 1,062 (904 to 1,179) | 2,907 | 1.03 | 3.72 | 13 |

- **The quick setting** was `live=98/8/s60&live-turn=48/16/s60&iters=300/1000` on all four cores, on 25 and 26 December. The reviewer found that its shortcut on the turn gives away much of what search repairs there. The setting that is tested takes 3.0 times as long a hand, so its errors are 1.7 times as large for the same work.
- **The file** was our lab file of 20 card groups, written again with 200 (`engine/crates/blueprint/examples/stretch.rs`), so that it has as many places as `big-tree`. It is a coarse player, so **what search won there says nothing about `big-tree`, and isn't used here,** apart from the hint about `wide-T` in section 1.
- **The rows** are in `measured/`, a line a table number, as the counting program wrote them. The error comes from the spread between table numbers.
- **The try in miniature** (lab files, 40 hands a table, the final setting): all steps in order in 4 minutes 25, every table but the outside bot's. The same command a second time played nothing again and ended after 3 seconds. The searcher never contradicted itself (`odd` was 0). `free.sh` was tried with a made-up counting program only (`tools/exam/tests/test_lab_machine.py`): three machines, one of them started twice, played every number once.
- **Seeds** 1,319,281 to 1,319,320, "lab-search" in `../../../seeds.json`, for the jobs and their next try: a table each, so the two plans share no cards. The rows in `measured/` and the first try used 1,319,001 to 1,319,009 and 1,319,040 to 1,319,053, which belong to two other studies. That was seen only when the branches came together. They measured time and spread, never strength, on other files, so nothing read elsewhere is touched. No judging or held-out seed.
