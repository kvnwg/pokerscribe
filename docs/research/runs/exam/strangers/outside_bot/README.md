# Stranger 1: the outside bot at the exam's table

Poker Sharingan's file B (28.3 GB, open licence, search off) sits in the pool of every version's exam. Prepared on
24 December 2026, $0. Nothing was launched.

**It fits, in both seatings.** It reaches the planned error for about $0.27 more an exam, or $0.53 if the rented
machine is only half as fast. The brief allowed $1.

## What a table costs

Measured on this container (4 cores), five of theirs against one of ours, two small lab files as the two arms:

| One server, sessions of 300 hands | Hands a second | Core time a hand |
| --- | --- | --- |
| First run after the start, 40 sessions (it still reads its file from disk) | 532 | 3.7 ms |
| 4 at a time, 100 sessions | 919 | 2.6 ms |
| **8 at a time, 100 sessions** | **1,236** | **2.4 ms** |
| The same file twice, 40 sessions, every question really asked | 399 | 4.8 ms |

- 1.3 million decisions of theirs: no refused question, no bad answer, no illegal move.
- 4 or 8 at a time give the same result to the last digit. The same file twice reads exactly 0.
- Our own files need about 0.25 ms a hand at a table without it. So it is about ten times as slow.

**Half of its work is saved.** Both versions sit in the same seat with the same cards. Until one of them plays
another move, the outside bot is asked word for word the same question. So its answer is kept for the length of one
session, and asked once: 51% of the questions remain. A test shows that nothing else changes. The row of the same
file twice (`twin`) keeps nothing: there the bot is really asked each time, or the row would prove nothing.

## On the rented machine

`c4a-highcpu-64`, Spot, about $1.52 an hour, beside the other tables:

| | Sessions a test | Core-hours | Minutes of the whole machine | Price |
| --- | --- | --- | --- | --- |
| The version against today's best | 9,000 | 7.1 | 6.6 | $0.17 |
| `twin` | 300 | 0.5 | 0.5 | $0.01 |
| **Together** | | **7.6** | **about 7** | **about $0.18** |
| At half this speed | | 15 | 14 | $0.36 |

- **Set-up costs little.** Download (28.3 GB), checks and build took 172 seconds here. They run beside the other
  tables, not before them.
- **The one guess is the speed of 64 Arm cores.** It was measured on 4 cores of another kind. One server has only 4
  threads for its connections, so 8 servers stand side by side and share one copy of the file in memory. The run of
  the outside match (#330) measures 1, 4, 8 and 16 servers on that machine: take its best number for `servers` in
  `OUTSIDE` in `tools/exam/make_config.py`.
- **A Spot stop loses at most one part** of 1,500 sessions, about a minute. A new machine downloads the bot again.
- **Disk and memory.** 30 GB more disk: the trial's 120 GB is enough for a version's exam, which has fewer files of
  ours. The bot's file is mapped, 28 GB more of the 128, and it is gone before the attackers and BR6 start.

## The other seating: the outside bot alone among five of the version

**It can sit there, at a fair price** (#340 adds this seating). One seat of theirs is asked a fifth as often. But
five of one version and five of another soon play different hands, so no answer can be used twice.

| Measured here, 8 at a time | Hands a second | Core time a hand |
| --- | --- | --- |
| 150 sessions, two lab files | 2,503 | 1.2 ms |
| The same file twice, 30 sessions | 2,227 | 1.1 ms |

- 9,000 sessions a test: 3.6 core-hours with `twin`, about 3.4 minutes of the whole machine, **about $0.09**.
- The same file twice reads exactly 0. None of 179,249 decisions was unusable.
- The spread of a session is the same as in the first seating (38 and 45), so 9,000 sessions give the same error.
- **Both seatings together: about 11 core-hours, 11 minutes, $0.27.**
- The code for it is on branch `claude/strangers-3`: this branch and #340 joined, with all of the exam's tests passing. Whichever of
  the two pull requests is merged second can take the joined files from there. In a config nothing is typed in: every
  strong file of the pool sits in both seatings.

## The error

The spread of one session's difference is about 42 bb/100 (35 to 47 in the four runs here).

| Who is in the pool | Error of question 1, each test |
| --- | --- |
| R+, the small stranger, the outside bot (now) | 0.22 |
| The same and our own second stranger | 0.19 |

9,000 sessions instead of the other tables' 15,000 is enough for the planned 0.22. The full 15,000 would cost about
$0.11 more and give 0.20 and 0.17. The strangers' own mean has an error of 0.28 a test now, and 0.22 with our second
stranger. Both tests together: 0.20 and 0.16.

## Which kind of stranger it is

**It knows limps.** In its code, calling is offered at every decision before the flop, from every seat. So it has an
answer that was trained when one of our files limps. Today's tree reads a limp as a raise.

**It hardly limps itself.** Asked for all 169 starting hands, with everybody before it folded:

| Seat | Folds | Only calls | Raises |
| --- | --- | --- | --- |
| First | 80.9% | 1.2% | 17.9% |
| Second | 76.9% | 0.7% | 22.4% |
| Third | 69.8% | 0.4% | 29.8% |
| Button | 56.0% | 0.1% | 43.9% |
| Small blind | 35.5% | 35.0% | 29.4% |

So it tests how a version's own limps do against somebody who knows them. It says almost nothing about how a version
plays against limpers.

## How it runs

- **Only as `tools/outside_bot/bot.py` runs it**: downloaded by our tools, checksums, built and started inside the
  lock, the lock checked from the inside before anything of theirs starts. Nothing of that is changed, and there is no
  second way to start it. Our exam program joins its network and nothing else. The checks are in `exam-lock.json`.
- **If the lock doesn't hold, the exam ends** (`exam-refused.json`) and doesn't try again.
- **In the config it is one word.** The agent's value is exactly `outside`. An address or an option is refused, and so
  is the bot as a version, as today's best or as the fixed file. `outside` has the servers, threads and the size of
  a part.
- **Its unusable answers are its own** (#330's rule). They don't count as an illegal move of ours. If refused, bad and
  illegal answers together are more than 1 in 100,000 of its decisions, the exam itself is at fault, and no
  version is adopted or refused. The page has a line about it.
- It sits in versions' exams only. The trial, its second look and BR6's longer run don't have it.

## Trade-offs

| Choice | What it may cost, in bb/100 | What catches it |
| --- | --- | --- |
| File B, not its author's biggest | Its author says about 0.7 in the bot's strength. In the exam's answer: unknown | Our second stranger |
| Search off | Unknown: a version could gain only against bots that don't think | Nothing here |
| 9,000 sessions, not 15,000 | Nothing on average. The error is 0.22, not 0.20 | The size is written in the config |
| Answers kept for one session | 0: the same results in the test | The test, and `twin` |
| 100 big blinds, no rake | As the exam everywhere | Nothing here |

## The dry run

A whole small exam ran here on 24 December 2026, $0: the real outside bot, two lab files with 10 card groups, tuning
seeds. It shows that the parts work together. It says nothing about any version.

- **The bot's tables ran beside the others.** It was locked up and answered 72 to 85 seconds after its start (its
  file was already here). The lock's last check: 25 addresses and 13 files tried, nothing reached, read or written.
- **A stop loses one part.** Stopped after the first part, then started again: it played the other seven.
- **`twin` reads exactly 0** against it in both tests, with every question really asked.
- **662,106 of its decisions, none unusable.** No illegal move by anybody.
- **Parts and servers change nothing.** The same 60 sessions in one piece, from two servers instead of one, gave the
  same result as the three parts, to the last digit.
- **What it doesn't show:** our full-size files, the rented machine, and the download inside the exam's job (it was
  tried alone, with the same code). The dry run's exam says "not yet", as it must: it had no known bad versions in it.

One slip: a first try ran the known reading on its real seed, 1,316,495, for about a minute, on the lab files. That
seed belongs to a finished, published reading. It was stopped and nothing was read. The runs above use 1,316,640 to 1,316,643.

## What is still open

- The speed on 64 Arm cores (above).
