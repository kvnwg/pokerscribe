# Our full-size files against the outside bot: both are behind (24 December 2026, $1.09)

**Answer: our best plain file is behind the outside bot's plain file, by 1.41 ± 0.15 bb/100.** The rule was written beforehand, and both
tests and both seatings say the same. The gap is small, but it's real. Search was off on both sides.

| From our side, bb/100 | R4 (4,096M rounds) | R+ (1,024M rounds) |
| --- | --- | --- |
| Test 1, one of ours among five of theirs | -1.64 ± 0.31 | -2.74 ± 0.31 |
| Test 1, one of theirs among five of ours | -1.05 ± 0.31 | -1.74 ± 0.31 |
| Test 2, one of ours among five of theirs | -1.49 ± 0.31 | -2.26 ± 0.31 |
| Test 2, one of theirs among five of ours | -1.45 ± 0.31 | -1.91 ± 0.31 |
| **All four together** | **-1.41 ± 0.15** | **-2.16 ± 0.16** |
| 95% range | -1.71 to -1.11 | -2.46 to -1.85 |
| Luck-corrected (AIVAT), beside it | -1.43 ± 0.11 | -2.20 ± 0.11 |
| **The word** | **Behind** | **Behind** |

- 8 matches of 1,000,000 deals, 48 million hands in all. The outside bot answered 226 million questions: none refused, no bad
  answer, no illegal move, and it had a stored answer every time. (24 December, later: the last part isn't shown,
  `../AS_BASE.md`. No score changes.)
- **R4 minus R+ on the same deals: +0.75 ± 0.12.** So four times the training is worth something against a stranger too, not only among
  relatives.

## Where the chips go

How much more ours wins than theirs in the same match, R4, both seatings together:

| Position | bb/100 | | The player's last decision | bb/100 |
| --- | --- | --- | --- | --- |
| First to act | -1.55 ± 0.32 | | Before the flop | **+1.30 ± 0.04** |
| Second | -1.09 ± 0.36 | | On the flop | -0.18 ± 0.05 |
| Cutoff | -0.75 ± 0.35 | | On the turn | -0.96 ± 0.10 |
| Button | -1.14 ± 0.45 | | On the river | **-1.85 ± 0.15** |
| Small blind | **-3.05 ± 0.49** | | | |
| Big blind | **-2.54 ± 0.45** | | | |

- **We lose it after the flop, mostly in hands that reach the river.** Both sides get there about equally often (9 to 10% of hands). Ours
  then wins 0.27 to 0.41 big blinds a hand, theirs 0.44 to 0.60.
- **The two blinds are more than half of the gap.** They play the most hands without the last word.
- **Four times the training repaired much of the river:** R+ loses 2.90 there, R4 1.85.
- **Read with care.** This shows where a hand ended, not where the mistake was made. A loose call before the flop loses its
  money on the river. A direct test would let our file borrow the outside bot's play on one street at a time.

## Why, as far as anybody can tell

Not tested. The two files differ in three things at once:

| | R4 | The outside bot's file B |
| --- | --- | --- |
| Training rounds, each program's own way of counting | 4.1 billion | 20 billion |
| Computing | about 205 core-hours | about 600 core-hours, by its author's page |
| Situations in the tree | 1.39 billion | 2.38 billion |
| Can call before the flop from every seat | No | Yes |
| Card groups after the flop | 200, our recipe | 200, its author's recipe |

- **Training alone would be a long way.** Four times the training brought 0.75. If that pace held, and it usually slows down, making up
  1.41 would take about 14 times R4's training (worked out here).
- **Our tree with limps is probably closer.** L4096 read 0.55 better than R4 among strong files in the exam's trial. So a fair guess
  is about 0.9 behind. The first real exam seats this same outside bot and measures it.

## What follows

- **Nothing is adopted or refused on it.** It was a reading.
- **The exam's first full-size stranger is a strong one.** It's stronger than every file of ours that met it.
- **Part 2 of `../PLAN_FULL_SIZE.md`, its author's biggest file, isn't bought.** It was meant only if this part came out level or better.
- **A new choice for the owner, later:** the outside bot's code and files are openly licensed (Apache-2.0, for the files by the label on their download page). Building on its
  file, instead of only measuring against it, is possible. It would cost work, not training money: our search and council
  read only our own format. Nothing is started. It goes to the owner with L4096's figure from the first real exam.

## The run

| | Time | Cost |
| --- | --- | --- |
| First start, 02:27 UTC: stopped before a hand was played, `rustc` wasn't found (`LAUNCH.md`) | 5 minutes | $0.16 |
| Second start: machine from 03:19 to 03:56 UTC, no restart | 37 minutes | $0.93 |
| **Together**, of the $5 allowed | | **$1.09** |

- The plan expected $2.30. The 64 cores were about twice as fast as 16 times the 4 cores it was worked out from.
- **The best arrangement was 16 servers with 8 askers each**, 2,695 deals a second with five of theirs at the table. One server
  with 64 askers made 1,862 (`results/speed.json`). The exam takes its setting from this.
- The lock held: nothing of ours, and no address outside, could be reached from the outside bot.
- Seeds 1,316,913 to 1,316,917 are used up.

`results/`: `reading.txt` (the reader's own print), `reading.json`, `speed.json`, and `raw.tar.xz` with every part. The reading comes out the same
from the packed parts:

```bash
mkdir -p /tmp/outside && tar -xJf docs/research/runs/outside_bot/full_size/results/raw.tar.xz -C /tmp/outside && python3 docs/research/runs/outside_bot/full_size/prepare.py result /tmp/outside/results
```
