# Does the gain hold where the others really play differently?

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
