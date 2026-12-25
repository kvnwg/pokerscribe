# Going on from the outside bot's file B: what it would need (an estimate, $0)

25 December 2026. No code was written for it. "Measured" and "counted" say so; everything else is an estimate.

**First: the lab test failed its bar (25 December, 05:57 UTC, `README.md`), so nothing here is a reason to buy.** A training from the strategy alone gets 80% of the best possible gain in strength, but fcpa6 wins 6.07 ± 0.79 more from it than from the file it started
from. Whether more rounds take that away isn't clear: from 1.5 to 4.5 million it fell by 1.77 ± 0.99. At 3 million further rounds, 5% of X's own as 1 billion would be for B, it was still +2.9 ± 1.1 (one training). A way that passes comes first.

**In short.** It can be built, and most of the parts exist. Our trainer already knows B's game exactly. It needs a machine with 512 GB, about 1 billion new rounds, and **about $7 on Spot, cap $10, for a gain of perhaps 0.2 to 0.75 bb/100 over B**. (Estimated. It was $9 before the trainer's repair
passed its speed test on 64 cores this morning, `../../many_cores/RESULTS.md`.) **But not before a way passes in the lab, and not before the result of our own bigger tree**, whose training was started today.

**B's 20 billion rounds aren't worth 20 billion.** Our new trainer learns far more from a round. In the lab an old round saves a new training between a twenty-fifth and a quarter of a round. So B's file is worth 1 to 5 billion new rounds: a real present, but
one with an end. Past that, starting from B and starting from nothing come to the same.

## Its game in our trainer: no new code (counted)

B's game is this menu text:

`spec:limp=all open_sb=~ pre_hu=0.4,0.6,1,2,a/0.75,1.25,a/1,a/a/-`, the same for `pre_mw`, and `0.5,1,a/1,a/1,a/-` for each street after the flop, for two players and for more.

- **The same moves in the same order at all 142,332,480 decision points.** A throwaway program walked the whole tree and compared our `abstract_game` with the reader's own function (`outside/src/plcp/walk.rs`). The rounding is the same too: B computes in shorter
  numbers, but 0.4 and 0.6 of a whole number of chips never fall on a half.
- `open_sb=~` matters. Without it the small blind opens as in our own tree, and 16 decisions differ, with everything behind them. My first count had this fault.
- **The size: 28.4 billion situations, 60.7 billion moves.** Our older page says 26.6 billion and 114 GB (`../../outside_bot/WHY_AND_WHAT_NOW.md`), a count with this same fault, it seems. In our file format it is 121 GB. B stores 2.38 billion situations, 8.4%.

## Its card groups: a small converter

Three tables with a group for each hand, 200 a street, in the same numbering of hands as ours (1,286,792 on the flop, 13,960,050 on the turn, 123,156,254 on the river; the reader uses our own indexer). A converter writes them as our `.abs` files. Its 169 starting
hands are numbered in another order, which is a fixed list.

## The memory: 200 to 300 GB, so a 512 GB machine

- **On paper it is 728 GB** (12 bytes a move). A part of the tree takes memory only once something is written there.
- **How much that is:** a lab file with 200 groups that stores 5.1% of its situations touches 26% (measured). From the visits of an old-way training at six players, 8.4% stored should mean 27 to 38% touched. So 200 to 280 GB, plus a little for what the new rounds
  find, plus B's file, 28 GB. **Whoever has B's file can count it exactly, for $0.**
- **Huge pages must be off.** With them every part touched takes 2 MB at once, and it would go towards 728 GB.
- The 128 GB machine of our plan can't do it. c4a-highmem-64 has 512 GB. The largest single request is 275 GB, so Linux grants it.

## How many rounds for a gain worth buying

**What the lab says.** Three players, 200 groups, edge among strangers, 100,000 deals (± 0.11), measured. X here is the old way after 45 and 90 minutes, stored as B is:

| New rounds | From nothing | From X, 31M old rounds (5.8 a situation) | From X, 61M old rounds (11.4 a situation) |
| --- | --- | --- | --- |
| 0 | | -3.44 | -0.71 |
| 2.7M (from nothing: 3M) | -0.97 | +1.93 | **+2.30** |
| 5.4M (from nothing: 7.4M) | +1.73 | +2.50 | +2.64 |
| 8.1M | | +2.80 | +2.90 |
| 15.3M | +2.66 | | |
| 22.7M, 29.6M | +2.82, +3.07 | | |

- **Everything ends near the same height, wherever it starts.** What X gives is time: about 6 to 10 million new rounds here, 15 to 25% of X's own. At six players with 20 groups it was roughly 4% (read between two points).
- B stands between the two X: 8.4 rounds for each situation it stores.
- **An X from the new trainer gains nothing this way:** after 15.3M rounds +0.01, +0.20 and +0.32, after 29.6M rounds -0.32, -0.26 and -0.18. So this is for B, not for our own next files. Those have their real numbers anyway.

**Carried over to B, roughly.** Near B's strength 2.4 to 4 times the old rounds were worth 0.38 to 0.75 (their figure and ours). The new trainer needs 1 to 2 billion rounds from nothing to be as good as B in B's own game (an old round taken as a tenth to a twentieth of
a new one: 2.9 times the time a round, and 3.5 to 7 times the learning for the same time). Then:

| New rounds | Over B, starting from B | Over B, starting from nothing in the same tree |
| --- | --- | --- |
| 0.5 billion | +0.1 to +0.7 | -0.7 to -0.3 |
| **1 billion** | **+0.2 to +0.75**, middle +0.5 | -0.3 to 0 |
| 2 billion | +0.3 to +0.9 | 0 to +0.3 |
| 4 billion | +0.5 to +1.05 | +0.3 to +0.7 |

The exam's error among strong files is 0.13 to 0.15, so a gain over B shows clearly from about 0.35. One billion is the least I'd buy.

## The price on the same kind of machine

c4a-highmem-64 costs about $2.36 an hour on Spot with its disk and $3.88 on demand. (Spot from the project's own price for the 128 GB machine, times the ratio of the on-demand prices found on the web. To be looked up again before any purchase.) One hour goes to
copying, filling in, writing the file and the reserve at the end.

| New rounds | At 150,000 a second |
| --- | --- |
| 0.5 billion | 1.9 h, $4.60 |
| **1 billion** | **2.9 h, $6.70 (on demand $11)** |
| 2 billion | 4.7 h, $11 |
| 4 billion | 8.4 h, $20 |

The speed is the repaired trainer's in our bigger tree, 224,610 rounds a second on 62 threads (measured), times 0.67, because a round in B's tree meets 1.5 times as many decisions (counted, 280 against 188). Two things aren't measured: the speed in a tree this large, and without huge pages.
Our own training writes all its memory first, which B's tree can't (728 GB). Without that the repaired trainer did 236,735 from nothing, so it should cost little.

**B's own checkpoint would change little.** It isn't on their pages. With it the guessing falls away, and the numbers would only need the factor of about 14. In the lab that is worth the last fifth of the gain. Machine, rounds and price stay. **Against the attacker it was worse, not better:** from X's real numbers fcpa6 won 18.0 ± 1.2 more after 1.5 million rounds and 9.6 ± 1.2 after 4.5 million; from the file alone 4.4 and 2.6 ± 1.1.

## What's missing in the code

| Part | State |
| --- | --- |
| The menu | **There** (a text) |
| Reading B's answers by situation, many at once | **There** (`outside::plcp`) |
| Editing a run's numbers | **There** (`Mccfr::edit_dense_sets`) |
| The card group converter | Missing, small |
| The hold and the filling-in | There as lab programs, partly in Python with whole arrays on disk. Must move into the engine, on 64 threads, reading B's file by key |
| A switch for no huge pages | Missing, small |
| Writing the result in B's own format | Missing. Then the exam, the council and the attackers read it as they read B today. Our own format would be 121 GB, nine tenths of it empty |
| Checkpoints | Today's writes all 728 GB, more than the disk may hold (500 GB). One that leaves out untouched parts is 200 to 300 GB and 10 to 20 minutes. Or none, on demand, for $4 to $5 more |
| The kit | The new machine, its price and its memory limits |

It is about as much work as this job was: a few hours of one session, most of it builds and tests, then a dry run with B's real file on a free machine (a million rounds fit in 15 GB), the independent review if the caps go over $10, and the owner's cap.

## What could go wrong

- **The attacker.** It is what the lab test failed on. The exam lets fcpa6 win at most 10 bb/100 more from a new file than from R+, error included, so a few bb/100 can decide.
- **The speed.** A tree this size without huge pages may run slower than 150,000 a second. A dry run of a few minutes on the real machine would show it.
- **The lab's X is not B.** Same way of training, but another program with its own details (early rounds and bad moves are treated a little differently, and its average after the flop comes from about 53 snapshots). The table of regrets was learned on our numbers. How B's real ones look nobody knows.
- **Weaker players.** Going on makes B stronger among strong files. The lab doesn't say it helps against weaker players, where B is 0.68 ± 0.32 behind R4.
- **The exam.** The new file would be a relative of B, so B can no longer be its stranger. Our own files, which sort cards differently, would be. BR6 can't run in a tree of this size.
- **The licence** is Apache 2.0, resting on one line of the download page. Using it asks for nothing. Passing the file on asks for the licence text and a notice of the change.

## My recommendation

1. The repair and the speed test on 64 cores: done, passed.
2. Our own bigger tree from nothing: started today, by the project's pages. If the sums above hold, its 1.6 billion rounds alone should come near B (a guess). In the lab a training from nothing paid the attacker little (+1.22 ± 0.62).
3. **Nothing is bought for B on this result.** If B's bigger menu still leads after that, first a $0 test for a way that also holds against the attacker (more of X's play in the average, more rounds), with a new bar and fresh trainings. Then the 1 billion rounds can be asked for.
