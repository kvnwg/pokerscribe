# Does the gain hold where the others really play differently?

**Read once on 24 December 2026, 18:23 UTC: the gain holds.** 2,400 sessions, no illegal move.

| Among five of the outside bot | bb/100 | By the rule |
| --- | --- | --- |
| **River search minus the file** (decides for today's exam) | **+2.19 ± 0.54**, 4.0 errors | **the gain holds** |
| Big pots too, minus the file (this page's own figure) | +2.38 ± 0.55, 4.3 errors | the gain holds |
| Big pots too, minus pots of two | +0.19 ± 0.08 | |

- **It is as large as among our own strangers** (+1.8 ± 0.3). So "the others play differently" isn't by itself what makes river search lose.
- **The lab file still loses to the outside bot, only less:** -9.4 ± 1.0 without search, -7.2 ± 1.0 with it.
- **What it doesn't say: that R4 gains.** This lab file sorts hands into 10 groups and trained briefly, so its river has a lot to repair. The outside bot's file, with 200 groups and far more training, had little, and lost with
  the same search. R4 has 200 groups. The look at R4's own river (`FOR_THE_EXAM.md`, last section) says how much there is to repair, for free.

Raw lines: `lines/among-b.jsonl`. Again: `python3 among_b.py lines/among-b.jsonl`.

Written on 24 December 2026, 17:15 UTC, after the river match was read (`RESULTS.md`) and before a hand of this. $0, one free machine, a lab file. It adopts nothing.

## Why

The river match passed among strangers of our own making: other card groups, but the same tree, bet sizes and trainer. On the outside bot's file B the same search lost
among players that aren't its copies. R4's exam has B at one of its strong tables. So the lab's searcher should meet five of B before R4's does, for money.

## What is played

One seat of six, the same cards, 300 hands a session, seed 1,316,669 (a tuning seed of the exam, unused before), stream 1.

- **The seat:** the plain file, river search, and river search with big pots too, as in the match. The file is base 1's snapshot at 51.2 million iterations (training 1,317,333), of the same
  kind as the six bases.
- **The five others:** B, the outside bot's file, played by our own reader.
- **Sizes:** 2,400 sessions. The swing of a session should be 20 to 30, so the error 0.4 to 0.6.

## The rule, read once

The figure is the version that passed for the exam, big pots too, minus the file.

- **At least 2 errors above 0: the gain holds** among players who aren't relatives.
- **At least 2 errors below 0: it doesn't.** Then R4 with this search shouldn't sit the paid exam as it is, and this page says so to the manager and the owner.
- **Between:** not shown. The page gives the figure and what it could have missed.

It changes nothing about the match's own answer.

**Added at 17:50 UTC, with 1,200 sessions played and nothing read:** for today's paid exam the line for **pots of two** decides (`river` minus the file), by the same rule. The exam's kit can't seat the version
with big pots: its setting is under a ban since 13 December (`tools/multiway_guard.py`), and the manager doesn't lift a ban on the evening of a paid run. The big-pots line stays this page's own figure.
