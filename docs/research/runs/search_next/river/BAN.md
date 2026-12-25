# What would have to be shown for the ban not to cover river search in big pots

24 December 2026, asked for by the manager. Half a page, no change to any rule. `tools/multiway_guard.py` stays as it is until its own pull request.

**The version:** `streets=river&multi=average&miters=6976/33984/32768&mmin=4096&mkeys=bucket`, without the focus on its own hand. It searches the river only, in big pots as well.

## What the ban is about

The setting judged on 13 December learned every hand by itself, so the hand it really held was learned about 3 times in a solve, and what it played was noise. It lost 24 ± 7 bb/100 among its
copies. The ban covers every multiway search without **both** repairs: the focus on the own hand, and the others' hands in card groups. This version has only the second. In place of the first it puts all hands, its own too, into
card groups, and it plays 8 times as many rounds. It leaves the flop and the turn alone.

## What is shown already, on lab files with 10 card groups

- **In chips:** 12,000 sessions on six files. Searching big pots too costs nothing among strangers (+0.11 ± 0.05 over pots of two alone), nor at any of the weaker tables. At stations it wins +19.7 ± 1.4.
- **On paper:** on 60 rivers of three at stations it gives up 0.27 big blinds a spot, the version with the focus 0.24, the file 1.10.
- **For attackers:** they can ask it everything. The version with the focus can't be tested that way.

## What isn't, and why it matters

**R4 has 200 card groups, not 10.** The same number of rounds is spread over 20 times as many groups. A group that is learned some 3,000 times at the lab's first decision is learned some 160 times on R4 (estimated), and less often
deeper in the hand. That is the old fault's own weak spot. So the lab doesn't answer for R4.

| To show | How | Bar | Cost |
| --- | --- | --- | --- |
| 1. The rows are learned | `search quality --checks c` on **R4 itself**, 100 decisions in big pots or more | under 10% of rows learned fewer than 50 times (bar C) | minutes, any machine with the file |
| 2. It plays the river of three better than the file | `--checks a --kinds river3`, R4 itself, 60 spots at stations and 60 among copies | bar A: it gives up less than the file by 2 errors, and at most 5% of the pot | under an hour (estimated) |
| 3. The old fault's own table | Lab file, five copies, big pots too minus pots of two | not behind by more than 2 bb/100, 2 errors counted. The old fault was 24 | an hour on a free machine |
| 4. Attackers win no more from it | Lab file, `fcpa6` and `wide-t`, this version against pots of two alone | not worse by more than 3.5 bb/100, as in the match's plan | an hour or two |

**If 1 fails on R4, more rounds is the first thing to try**, 131,072 for example. Each is again a setting of its own and has to pass 1 and 2.

## Where the gain at stations comes from (added at 20:40 UTC, a small look, it decides nothing)

200 sessions of 300 hands at the table of stations, big pots too against pots of two alone, on the same cards (lab file of 51.2 million, pilot seed 1,316,660, stream 9):

| Players at the river's start | Hands of 60,000 | Big pots too, minus pots of two, bb/100 |
| --- | --- | --- |
| 3 | 18,706 | +4.0 ± 1.7 |
| 4 | 8,925 | +6.6 ± 1.9 |
| 5 | 1,691 | +3.4 ± 2.0 |
| 6 | 38 | +1.3 ± 0.5 |
| **All** | | **+15.3 ± 3.3** (the match said +19.7 ± 1.4) |

**About three quarters of it (+11.3 ± 2.8) comes from rivers of four players or more. Point 2 above looks at rivers of three only.** So whoever takes this up should look at rivers of four as well.
`search quality` has no such spots yet. Again: `engine/crates/exam/examples/by_players.rs`.

## The pull request then

The guard lets exactly this through: `streets=river`, `mkeys=bucket`, at least 32,768 rounds on the river. A test shows that it still refuses the old setting, the old setting on the river only, fewer rounds, and any
search of big pots on the flop or the turn without the focus. It says nothing about whether big pots are worth it at a table: among strong files they are worth 0.1.
