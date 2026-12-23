# The free check (22 Dec 2026, $0; safeguard 2)

The paid run's job, reader and arms in miniature, on a lab file with Mark 3's menu (six-lean, k10, trained
64M iterations; `../lab.sh free-check`), against the seven tuning tables, copies of the file's own R+, and
LBR6 with bets off the menu. No held-out table. bb/100, ± one standard error. Read once.

**Which plan it served.** It was run for the plan on R+. The arms and the job are the same in the plan on Mark 3's
4,096M file, S as judged is no longer one of them, and in both plans the lab file stands in for the base. "R+" below
is that lab file.

**In short.** Every part works: 237 of 237 shards, no failure, no fallback, no illegal action, no hand the
engine couldn't replay. No arm lost clearly and nothing looked systematic. The sizes are far too small to
choose a searcher, and nothing here is evidence about Mark 3. It gave the plan its spreads and speeds.

## Readings

| Reading | S_off | S_fix | S as judged |
| --- | --- | --- | --- |
| The seven tuning tables, minus R+ (560 decks) | +7.5 ± 6.7 | +17.8 ± 9.0 | +11.8 ± 9.7 |
| One seat among five R+, minus R+ (500 deals) | +5.0 ± 11.5 | +7.3 ± 13.1 | not played |
| S_fix minus S_off: tables, among R+ | | +10.3 ± 6.7, +2.3 ± 5.4 | |
| De, LBR6-wide-T, bets off the menu (120 deals) | **-235 ± 68** | not played | not played |
| De, LBR6-fcpa6 (200 deals) | -10 ± 31 | not played | not played |

De is what LBR6 wins from the arm minus what it wins from R+: wide-T won +383 ± 60 from this lab R+ and
+148 ± 75 from S_off. A lab blueprint of 10 buckets is easy to exploit with odd bet sizes, so the gap on
Mark 3 may be much smaller. No table was a clear loss for any arm (`summary.txt`).

- **Off the abstract tree.** At the tables R+ could not follow 24 of 4,584 decisions (0.5%; preflop 0.1%,
  flop 1.2%, turn 1.8%, river 2.2%); it then checks or calls. In the arena and under LBR6 none was lost:
  it reads a size off the menu as one on it (its read rules).
- **Search happened in every condition.**

| Condition | Searched | In pots of three or more |
| --- | --- | --- |
| Arena, S_off and S_fix (500 deals each) | 1,098 and 1,202 decisions | 0 by design, and **116** (39 per 1,000 hands) |
| wide-T against S_off (120 deals) | 576 decisions | 0 by design |
| fcpa6 against S_off (200 deals) | 2,309 decisions | 0 by design |
| Tables (3,360 hands an arm; the tool saves no counts) | S_off's result differs from R+'s in 197 hands | S_fix's differs from S_off's in **122** |
| Speed run | 184 timed decisions an arm | none by chance; 120 timed apart (below) |

  S_fix and S_off play alike until a pot of three or more is searched, so it happened in at least those 122
  hands. 114 of the arena's 116 had 50 or more regret updates on the played row; the defect was a median
  of 3.
- **The rule** reads "S_off: no gain shown", both exploiters "not read": their standard errors (68 and 31)
  are above their limits, as they must be at this size.

## What it gave the plan

| | Measured here | Was assumed |
| --- | --- | --- |
| SD a deck at the tables: S_off, S_fix, S minus R+ | 158, 213, 230 | 126, 207, 230 (S: the judged run) |
| SD a deck: S_fix minus S_off (Dt); S_off minus S | 159; 178 | estimates |
| SD a deal among R+: S_off, S_fix minus R+; S_fix minus S_off | 257, 293; 121 | 301, 356; 214 (kept: from six times the deals) |
| SD a deal of De: wide-T, fcpa6 | 741, 444 | 783, 470 (kept) |
| CPU seconds a hand at the tables: S_off, S_fix, S | 1.97, 2.46, 2.82 | 0.83 and 0.90 of S; measured 0.70 and 0.87 |
| CPU seconds a deal among R+: S_off, S_fix | 8.2, 8.5 | 9.0, 9.8 |
| CPU seconds a deal of LBR6 on S_off: wide-T, fcpa6 | 43, 35 | 32, 19 |
| Peak private memory a shard: S_off, S_fix, S | 1.3, 1.5, 2.1 GB | S_fix no more than S |

**Decision speed** (reported, never a bar; one thread, 60 s limit, no fallback and no violation):

| Pots | Arm | Decisions | p50 | p95 | p99 | Worst |
| --- | --- | --- | --- | --- | --- | --- |
| two players | S_off | 184 | 0.41 s | 18.8 s | 50.8 s | 50.9 s |
| two players | S_fix | 184 | 0.37 s | 19.7 s | 53.2 s | 53.7 s |
| three or more | S_fix | 120 | 2.0 s | 3.2 s | 3.9 s | 4.5 s |

The slow ones are turn solves of two-player pots, the same in both arms. The 60 deals happened to hold no
pot of three or more, so those were timed apart: 1,500 deals of R+ against itself (seed 1,316,473 on) held 215
such decisions in 39 hands, and the first 120 were timed (`speed_multiway_S_fix.json`). The paid run times
600 deals instead of 300 for this reason.

## A stop and a restart

After 25 shards the job was sent SIGTERM, as a Spot stop sends. It stopped in 2 seconds (exit 75), left no
failed record and no process, and on the next start kept the 25 done shards and played the other 212.

## The merges of 22 and 23 Dec

`main` changed the engine twice after this check started: an LBR6 diagnostic (22 Dec), then the limp review's
LBR6 options, off by default, and one diagnostic method in the blueprint's play (PR #303, 23 Dec; the rest is
formatting). After each merge the same six LBR6 shards were played again: two against R+ (60 wide-T and 100
fcpa6 deals) and four against S_off (20 and 40). After the second, three arena shards too: R+ (500 deals), S_off
and S_fix (25 each). **Every row is the same**, so the readings above stand for the engine the paid run pins.
The table hands were not replayed after a merge; on 22 Dec today's code and the judged run's gave the same 294 hands
(`../dry_run/README.md`).

## What it can't show

- **S_fix as Mark 3 would play it.** This file has 10 buckets and Mark 3 has 200, which matters to S_fix
  and only to S_fix: `../bucket_probe/README.md`.
- Strength of any kind on Mark 3, or the play of a file with leaf tables from 16,000,000 deals (20,000 here).

Files: `summary.txt` (from `measure.py`), `read.json` (the reader's output; the rule was changed after this
read, on the independent review, and the figures are the same to the bit; relabelled for the 4,096M file on
23 Dec, with the same figures), `results.tar.xz` (every shard).
Seeds 1,316,461 to 1,316,473.
