# `gives-early`: what was played, and with what

Written on 30 December 2026, 01:11 UTC, brought up to date at 01:58 UTC. Offline, our own bots against each other. $0. Nobody has read a figure.

| Way | Pieces whole | Where |
|---|---|---|
| `safer` | 4 of 4 | `gives-early-safer.tar.xz` |
| `fitted` | 1 of 4, the rest runs since 01:57 UTC | |
| `trim` | 4 of 4 | `gives-early-trim.tar.xz` |
| `safest`, `safestcalls`, `careful` | dropped by the manager, none played | |

- **Programs.** `safer` was played with the programs of bee7f8273. `fitted` and `trim` are played with programs built from 0a850c5ab, which
  know `sizes=agree`. The engine's folder at 500ca98be is the same as at 0a850c5ab, file for file, so I did not build them a third time. The
  list of ways is the one of 500ca98be.
- **Size.** 16 sessions in 4 pieces, 300 deals, seed 1320363. Three attackers for `safer` and `trim`, the two worst for `fitted`.

## Machine number 10

All sums were made on this machine on 30 December 2026.

| File | Here? | sha256 |
|---|---|---|
| `~/bots/five/strategy.bps`, small form | yes | 8853ca44... as wanted |
| `~/bots/five/big.patch` | yes | 53f720e7... as wanted |
| `~/bots/big-tree/strategy.bps` | yes | 05a2ae68... as wanted |
| `~/bots/stranger/strategy.bps` | yes | ae30338d... as wanted |
| the outside bot's `B-small.plcp` with its `buckets-200` | yes, in `~/bots/outside` | 5f436fba... as wanted |
| card tables `k200`, `k200-second`, `k10` | yes | as wanted |
| `~/bots/second/strategy.bps` | **no** | d6ae6db9... is wanted by the last exam's list |

4 cores, 15 GB of memory, 4.1 GB of disk free (measured). The exam's page asks for 15 GB of disk, but that counts files that lie here already.
