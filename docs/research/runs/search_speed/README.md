# The full search, faster, with the same answers

**Plan and first profile, 26 December 2026, 10:16 UTC, before any change of code.** $0, one free machine. Seeds 1,319,781 to 1,319,790 (block "search-speed").

The bot: `over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@FILE`. Its exam would take 16 hours on 15 machines. **Goal: half the time, with the same answers.** Anything above
1.3 times is worth merging.

## Where the time goes

Two files: a lab file (20 card groups a street) and the outside bot's small file (200 groups, like big-tree). Practice hands (seed 1,319,790), clocks around each part, one core, on a machine that was busy with something else: read the shares, not the seconds.

| Part | Lab file, 5 hands | 200 groups, 3 hands |
|---|---:|---:|
| **Values at the ends of the turn's tree** (`live-turn=48/400`) | **49%** | **43%** |
| **Values at the ends of the flop's tree** (`live=98/16`) | **28%** | **26%** |
| Rounds of the flop's solve | 14% | 13% |
| Rounds of the turn's solve | 8% | 16% |
| Drawn cards and their card groups, classes of hands, the file's chances on the way, who wins at showdown | 1% | 2% |
| Betting trees, the river's own solve, the reading of the others' hands | under 1% | under 1% |

A sampling profiler says the same from inside: 69% in one loop (`Rest::table`), 13% in the table ends of a round, 7% in its showdowns, 4% in the rest of a round.

## Why that loop is slow

For each end of the street, each drawn card and each of up to 1,081 hands it draws hands of the other player (16 on the flop, 400 on the turn). For each pair it adds up the whole rest of the hand: every end of the tree after it (5 to 390) times 16 pairs of versions.

**But two hands of the same card groups play alike.** On one board only 12 to 120 different hands are left for the file, and the same sum is worked out again and again:

| One end, one drawn card | Pairs of hands | Different sums among them |
|---|---:|---:|
| Turn, lab file | 197,000 to 423,000 | 379 to 843 |
| Turn, 200 groups | 269,000 to 416,000 | 809 to 4,231 |
| Flop, lab file | 15,400 to 15,900 | 145 to 689 |
| Flop, 200 groups | 6,600 to 15,800 | 1,840 to 3,079 |

And in 25% to 85% of the places one of the two never gets there with these groups, so the term is 0.

## The plan

Each step is measured alone, and must answer the same as the engine before it.

1. **Every sum once.** Draw the pairs as today (same random numbers, same order), work each different sum out once, add it to its cell in today's order. Same to the last bit. Expected: that loop falls to a tenth or less, the whole to about 40%.
2. **The places where a player never gets are left out, the rest in wide registers** (AVX2 where the machine has it, chosen when the program runs; the plain path gives the same bits). Same to the last bit, because the order of adding stays.
3. **The rounds.** Showdowns: one of the two directions adds number by number, 1.3 million a round; turned round, it can go eight at a time in the same order. Table ends: 16 numbers side by side already, so wide registers fit. No new memory every round. Only the strategy that changed is worked
   out again. Same to the last bit.
4. **Only if 1 to 3 give less than half:** fewer checks of how good the solve is, a first strategy from the file. Both change the round at which a solve stops, so the answers move inside the stop. They need the wider test below.

**Not planned:** fewer drawn cards, fewer rounds, fewer classes. That is another bot, not a faster one.

## The tests

- **Same answers.** 400 hands of six copies of the lab file (seed 1,319,781; 1,007 decisions) and 60 of the outside bot's file: the old and the new engine are asked at every decision of the seat, and every hand's chances are compared bit by bit (`think_clock play`, then `compare`). A step that promises the last bit must have
  **0 differences**. Beside it stays the old loop as the reference in the crate's own tests.
- **The clock.** 200 other hands (seed 1,319,782), old and new one after the other on one core, with nothing else running. Reported: core seconds a hand, p50, p95 and p99 of a decision, for both files.
- Where a step may move an answer inside the stop: the same test, with the farthest a hand's play moved, and how much a best reply wins from both.

**Listed trade-off (safeguard 1):** none for steps 1 to 3, the answers are the same. Step 4 would need its own line here first.
