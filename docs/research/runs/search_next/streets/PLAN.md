# The match: which street brings search's gain?

Written on 24 December 2026, before the match. $0, free machines, lab files only. Nothing here adopts a version.

**Ready, not started** (the manager's word, 24 December, 12:34 UTC). Its answer would come from files with 10 card groups and would probably land in the
middle. The flop can be measured at full size later.

## The question

An outside file (B) is the front runner for the next base. It is 1.41 ± 0.15 bb/100 ahead of R4 among strong strangers. But B can be searched only
from the turn on: a searched flop needs leaf tables, and B's tree is too big for them. R4 can be searched on all three streets. So the flop's
part of search's gain decides:

- **Under about 1.4 bb/100: B with search from the turn on is the better base.**
- **Over it: R4 with full search is.**

## The players

One seat of six, the same cards, the same five others. They differ only after the flop and in pots of two. Pots of three or more are the plain
file's, for all of them.

| Name | Flop | Turn | River |
| --- | --- | --- | --- |
| `file` | file | file | file |
| `river` | file | file | search |
| `flop` | search | file | file |
| `flop+river` | search | file | search |

- **No searched turn in it, on purpose.** A pilot with a searched turn cost 1,041 core seconds for 300 hands, and the same without it 199. Nearly
  all the time goes into turn solves, and they add the same luck to both sides. With them an error of 0.7 would take ten machines 17 hours.
- **What that assumes:** a searched flop is worth about the same whether the turn after it is searched or not. On paper the streets add up
  exactly (`PAPER.md`). The flop's search itself expects the plain file's play later: that is what its leaf tables hold.
- So the match gives the flop's part and the river's part. The turn's part comes from the paper estimate alone.
- `streets=river` or `streets=flop+river` in the searcher's name say which streets it searches. Without the flop it needs no leaf tables.
- All searchers have 20% blind guess, the kept repair (`../README.md`).
- **Where a street was played by the file, the ranges that the next solve starts from are exactly the file's**, for every seat. Where search
  played it, its own range comes from its solves, which hold a play for every hand it could have had. The others are always read by the file.

## The files

- **Base:** today's tree and today's trainer, as R4, with 10 card groups and 51.2 million iterations. That visits each spot as often as
  R+'s 1,024 million do with 200 groups. Two of them: even machines train one, odd machines the other.
- **Strangers:** the same, on other card tables.
- Leaf tables of the base, as for R+.

## The tables

`strangers` first and with most of the hands, because that is the question. Then `stations`, `formula`, `amateur` and `learned`, the weaker ones of `../MATCH.md`.

## The rule

- The unit is a session of 300 hands. All-in equity counts. It is read once, when every machine is done.
- **The figure that decides: `flop+river` minus `river` among strangers**, what a searched flop adds. Clearly under 1.4 (by 2 errors): search from the turn on is enough. Clearly over:
  it gives up too much. In between: not settled, and the figure is the best guess there is.
- The other parts, the weaker tables and the average over all five are shown beside it and decide nothing.
- An illegal move stops the reading until it is explained.

## Size, price, and what it can see

From a pilot of 80 short sessions among strangers and 24 at each other table (seed 1,316,660, read for spread and time only). A session is 300 hands:

| Table | Core seconds a session, all four players | Spread of the flop's part, bb/100 |
| --- | --- | --- |
| `strangers` | 199 | 32 |
| `stations` | 129 | 20 |
| `formula` | 234 | 37 |
| `amateur` | 205 | 25 |
| `learned` | 180 | 34 |

- A round is 32 sessions among strangers and 4 at each weaker table, about 40 minutes on 4 cores. So the strangers get two thirds of the time.
- **Each machine: about 1.5 hours to make its files, then 8 hours of play**, about 12 rounds.

| Machines | Sessions among strangers | Error of the flop's part there | At one weaker table | Over all four weaker ones |
| --- | --- | --- | --- | --- |
| 1 | 380 | 1.6 | 3 to 5 | 2.2 |
| 4 | 1,500 | 0.8 | 1.5 to 2.7 | 1.1 |
| **10** | **3,800** | **0.5** | 1.0 to 1.7 | 0.7 |

- **Ten machines settle it if the flop's part is under 0.4 or over 2.4.** In between they give a best guess with an error of 0.5.

## How to run it

On each free machine, with M from 0 to 9:

```bash
M=0 W=/some/folder RES=docs/research/runs/search_next/streets/lines BRANCH=a-branch-of-its-own bash docs/research/runs/search_next/streets/run.sh
```

- It builds the programs, makes its own files, plays for 8 hours (`HOURS`) and pushes its lines after every round. The same command goes on after a stop.
  The 8 hours count from when the files are ready, and start again after a stop.
- Machine M plays sessions M x 100,000 and up, so no two play the same hands. The reader refuses a session counted twice.
- Then: `python3 docs/research/runs/search_next/streets/read.py docs/research/runs/search_next/streets/lines/lines-*.jsonl`
- Seeds: the match on the exam's tuning seed 1,316,663. Card tables 1,317,283 and 284, bases 1,317,337 and 338, strangers 1,317,339 and 340, leaf tables
  1,317,287 and 288.

## What it can't show

- The base has 10 card groups. A file with 200 plays every street better by itself, so all gains shrink, and not necessarily by the same part.
  With so few groups the flop may well be the street that suffers most.
- B isn't in it. It says what the flop is worth on a file of ours, not on B.
