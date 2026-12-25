# Is our bot better than one somebody whips up in a week?

**Status: part 1 (the week bot, built blind) under way.** 25 December 2026, $0, offline.

## Part 1: how the week bot is made

Started at 22:02 UTC by an AI assistant that had read, of ours, only the door (`engine/crates/outside` without `src/plcp`, the
protocol part of `docs/research/runs/outside_bot/README.md`) and the rules (`engine/crates/nlhe`).

**The choice, and why.** A small self-play training plus an exact solver for the river between two players. Rules with equity
simulation are quicker to write, but good players take them apart; statistics on opponents are impossible here, because the door
doesn't say who is who and shows no hands. Self-play is what a keen programmer with a home computer and a free night would do.
How it works: `bot/README.md`.

**What it was tried against before the seal**: its own simple players (always calls, folds too much, wild, random, tight) and
earlier versions of itself. Nothing of ours.
