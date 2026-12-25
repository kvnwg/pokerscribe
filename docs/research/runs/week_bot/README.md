# Is our bot better than one somebody whips up in a week?

**Status: the week bot is sealed (25 December 2026, 23:55 UTC). The matches come next.** $0, offline.

## Part 1: how the week bot is made

Started at 22:02 UTC by an AI assistant that had read, of ours, only the door (`engine/crates/outside` without `src/plcp`, the
protocol part of `docs/research/runs/outside_bot/README.md`) and the rules (`engine/crates/nlhe`).

**The choice, and why.** A small self-play training plus an exact solver for the river between two players. Rules with equity
simulation are quicker to write, but good players take them apart; statistics on opponents are impossible here, because the door
doesn't say who is who and shows no hands. Self-play is what a keen programmer with a home computer and a free night would do.
How it works: `bot/README.md`.

**What it was tried against before the seal**: its own simple players (always calls, folds too much, wild, random, tight) and
earlier versions of itself. Nothing of ours. One setting was chosen from such matches: moves the training plays less than 20%
of the time are dropped (0, 10, 20, 30 and 45% were tried, 360,000 hands each; 20 to 45% were all alike within their errors).

**The final training**: 90 minutes on 4 cores, seed 7, 795.7 million rounds, 373,131 situations, 74.3 million hand-and-situation
cells. Building everything, training included, took just under two hours.

| the sealed bot, one seat, against five who | bb/100 | hands |
|---|---:|---:|
| always call | +1101.6 ± 75.2 | 7,200 |
| fold too much | +101.3 ± 5.6 | 7,200 |
| raise wildly | +1124.1 ± 101.4 | 7,200 |
| play at random | +835.4 ± 82.8 | 7,200 |
| play tight and simple | +52.5 ± 13.4 | 7,200 |

Its river solver takes 25 to 30 ms on an idle core; every other answer less than 0.1 ms.

**The seal.** The sha256 of every file is in `SEAL.sha256` (`cd bot && sha256sum -c ../SEAL.sha256`, once `weekbot.bin` and
`groups.bin` are unpacked and built). The three that matter most:

- `weekbot.bin.xz` (the trained play): `41f3ebd9d257256bf255824af2dfc3fffbbdacfeb8f5e192ce1382f516839ef8`
- `weekbot.bin`, unpacked: `c9f611e514ed819862ef6ca208357668fb1b09dec7fef705359fc7194234aeaf`
- `groups.bin` (the card groups): `7f6da186f6424c4d25b7d0e55f5224ad97d21414bf56c5f2aac4ca9e2f0de0a4`

**Repairs after the seal** (only crashes and illegal moves are allowed): none so far.
