# The real file at 50 and at 200 blinds: what 18 free machines can tell ($0)

**Like you're five:** the lab told us that our bot loses a lot when everybody has 50 chips, and that a friend who practised with 50 can whisper the first moves to it. But that was with small practice bots. Here the real bot sits down, on 18 computers, and we look whether the whisper helps it too.

**Status (30 December 2026, 04:10 UTC): ready to start; no counted hand is played.** This page and the sizes in `real.py` were written before the first one.

**Tried on this machine with tiny sizes and practice cards,** with the lab's file in the place of `five`: machine 1 (50 blinds) and machine 2 (200) from the start line to the last push, against a repository of our own; the engine's build by the kit's own lines; a stop in the middle with all rows lost, after which the same start line fetched them from the branch and played the rest; and the reader on made-up rows whose right answers were known. **Not tried: `five` itself,** which isn't here. The kit checks its sha256 before it starts.

## What the real file can't answer

**How large is the price at 50 and at 200 blinds for `five`? That can't be said without a file of `five`'s size that practised there.** The price is what such a file wins more in the same chair. The lab says about 3.6 bb/100 among strangers at 50 blinds with the thinking on (`../README.md`), for two small files alike in everything but the depth.

**What can be said is a lower bound.** Each machine trains a small file at its depth and seats it, whole, in the chair of `five`. It is a far weaker player than a real one of that depth would be. Whatever it still wins more than `five`, a real one wins at least about that. If it loses, that says nothing about the hole.

## What is counted

Everybody at the table has 50 blinds (machines 1, 3, 5 ...) or 200 (machines 2, 4, 6 ...). All bots think after the flop in pots of two as our best bot does, with the fault of "check or call" mended.

| Bot | What it is | The question |
| --- | --- | --- |
| `today` | `five` as it is | The measure of all others |
| **`free`** | `five`, the thinking without `known=0.01` | Does the word hold it down at other depths? |
| **`loan`** | Before the flop the lab's lender of this depth, from the flop on `five` | Does a lender for $0 bring anything to the real file? |
| **`both`** | The two together | |
| `lab` | The lender alone, the whole hand | The lower bound of the price |

- **The tables:** five strangers trained at this depth, with card groups of their own; and the exam's three weak kinds (tuning players 1,316,672 to 674).
- **Every machine trains its own two files,** the lender and the strangers, from seeds of its own. So the luck of a training is in the error here, which it isn't in the lab's figures.
- **The way of counting is the lab's:** plain play without the thinking (`exam play`, 9,000 sessions of 300 hands among strangers and 4,000 at each weak kind, on every machine) plus what the thinking adds at the forks (10,000 hands among strangers and 5,000 at each weak kind, for each bot, on every machine).
- **The sizes give,** with nine machines a depth and the lab's noise: `free` minus `today` to about ± 0.25 among strangers; `loan`, `both` and `lab` minus `today` to about ± 0.35 at 50 blinds and ± 0.45 at 200. At the weak tables about ± 0.3 and ± 0.4.
- **Read once,** when every machine's rows are there: `python3 docs/research/runs/stack_sizes/real/real.py read`. A bot helps if it is ahead of `today` by 2.5 errors at a table; it costs if it is behind by 2.

**What may hide something.** The council isn't in it; at the weak tables the whole bot has it. The mend for very big raises is left out, because it is silent at any stack but 100. The strangers are lab files, weaker than `five`. The lender at 200 blinds has half the practice of the one at 50, because the memory of a free machine ends there. The two other strangers and the outside bot aren't seated: they know 100 blinds only, and would hide the hole.

## One command a machine

It needs `five` (the small form is enough) and its 200 card groups, 4 cores, 15 GB of memory, 20 GB of free disk. NUMBER is 1 to 18; the kit is the one of commit `bcbfd7418cdca2958172afab2dcc7c43befb1403`.

```text
echo 1 > /proc/sys/vm/overcommit_memory      # the even machines only, as root: the tree at 200 blinds reserves more memory than it touches
C=bcbfd7418cdca2958172afab2dcc7c43befb1403; git fetch -q origin $C && git checkout -q --detach $C && COMMIT=$C MACHINE=NUMBER/18 BRANCH=YOUR-OWN-BRANCH FIVE=/path/to/five.bps CARDS=/path/to/its/card-groups bash docs/research/runs/stack_sizes/real/free.sh
```

**How long:** about 3 to 4 hours on a machine with 50 blinds, 6 to 7 on one with 200, an estimate from the lab's runs with four threads. Of it the building takes a quarter of an hour, the two trainings one and a half to two hours; the thinking is the rest.

It comes back at once and goes on by itself; the same line goes on after any stop. `free.sh look` says what it is doing. It pushes its rows unread to its own branch every 20 minutes, into `rows/`, and ends with the headline `STACK SIZES ON THE REAL FILE, MACHINE n OF 18: ALL ITS ROWS ARE THERE`. Nobody opens a row before all are there. If a container is lost, the same line on a new one fetches the pushed rows from the branch and plays only what is missing. It trains its two files again from the same seeds; with four threads they don't come out quite the same, so that machine's rows then stand on two pairs of files. A machine keeps a background wait open so that its container stays awake, and nothing else runs on it.
