# The full search, faster, with the same answers

**SAME ANSWERS: 0 of 1,161 decisions differ, 26 December 2026, 12:34 UTC.** 460 hands of the full search, old engine against new, both files, every answer compared byte by byte. On 8 practice hands it is 5 to 6 times faster; the clock over 240 other hands is running.

| Alone on the machine, one core, the repository's own release build | Old engine | New engine | Times faster |
|---|---:|---:|---:|
| Lab file, 20 card groups: 5 hands, 12 decisions | 120.4 s | 19.4 s | 6.2 |
| Outside bot's small file, 200 groups like big-tree: 3 hands, 7 decisions | 70.7 s | 14.3 s | 4.9 |

**Is it the same bot?** Old and new engine asked the same questions, every answer compared byte by byte:

| What | Hands | Decisions | That differ |
|---|---:|---:|---:|
| The river alone (`streets=river&blind=0.2&known=0.01`), lab file | 400 | 983, of them 182 river solves | **0** |
| The river alone, outside bot's file | 400 | 1,037, of them 195 river solves | **0** |
| New engine with its wide path switched off against itself, lab file | 100 | 252 | **0** |
| The same, outside bot's file | 60 | 154 | **0** |
| **Old against new, full search, lab file** | 400 | 1,007 | **0** |
| **Old against new, full search, outside bot's file** | 60 | 154 | **0** |

The river has its own solver, which this work didn't touch: today's bot that thinks on the river alone gets no faster and doesn't change.

$0, one free machine. Seeds 1,319,781 to 1,319,790 (block "search-speed"). The plan and the first profile below were written at 10:13 UTC, before any change of code.

The bot: `over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@FILE`. Its exam would take 16 hours on 15 machines. **Goal: half the time, with the same answers.** Anything above
1.3 times is worth merging.

## What changed

All of it is in `engine/crates/search/src/live.rs` (the values at the ends of a street) and `flop.rs` (the rounds). The bot's name, its options and its random numbers are untouched.

1. **Every sum once.** Two hands of the same card groups play alike, so what such a pair is worth is worked out when it first comes up and then looked up. The pairs are drawn and added in the old order.
2. **Nobody there, no work.** Ends a hand's groups never get to are left out: their terms are 0.
3. **Eight numbers at a time** where the processor can (AVX2, asked when the program runs). Any other processor takes the plain path, with the same bits. Nothing is multiplied and added in one step, because that rounds differently.
4. **The rounds.** Both players read the tables along their rows (each table is kept a second time, turned round), the hands go through it group by group, and only the strategy that changed is worked out again.

**The price is memory:** about 45 MB more a solve at 200 groups, for the tables turned round. On a machine with 30 solves side by side that is 1.4 GB.

**Tried and left out:** registers of 16 numbers (AVX-512) brought nothing; the large tables come from memory, not from the arithmetic.

**The trade-off list (safeguard 1) stays empty:** same answers, so no cost to play.

## Where the time went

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

**But two hands of the same card groups play alike.** On one board only 12 to 121 different hands are left for the file, and the same sum is worked out again and again:

| One end, one drawn card | Pairs of hands | Different sums among them |
|---|---:|---:|
| Turn, lab file | 197,000 to 423,000 | 379 to 843 |
| Turn, 200 groups | 269,000 to 416,000 | 809 to 4,231 |
| Flop, lab file | 15,400 to 15,900 | 145 to 689 |
| Flop, 200 groups | 6,600 to 15,800 | 1,840 to 3,079 |

And at 14% to 85% of the ends a player never gets there with its groups, so the term is 0.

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
