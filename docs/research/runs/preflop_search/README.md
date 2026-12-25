# Does a search before the flop close the hole at foreign bet sizes? ($0)

**Status: the census is being made.** Work in progress since 25 December 2026. Nothing here adopts a version, and nothing paid is started from here. ± is one standard error.

**For a five-year-old:** our robot has learned answers to a few raises. If somebody raises by another amount, it takes the answer to the nearest one it knows, and that is often wrong. Can it work out a better answer while it sits there?

**The question.** The outside bot's whole lead over our best file (1.23 ± 0.10 bb/100) comes from bet sizes that ours never learned, nearly all of it before the flop (`../exam/after2/RESULTS.md`, part `where`). A search for this case is built since 2 December: `pfsearch:FILE`, `engine/crates/search/src/table_preflop.rs`. Does it close the hole, how much of it, and at what cost?

**Where this lies.** The manager asked for the branch `claude/preflop-search-1`. My session may push only to `claude/trainer-average-1`, so it is there.

## What was known before

| | Measured | Where |
| --- | --- | --- |
| The search against an attacker with many sizes (LBR6-wide-T), a lab file with 10 card groups on the older tree `six-lean` | It wins **93.6 ± 6.1 less** (302 before) | `../s1b/preflop/results/README.md`, 4 December |
| The same at the old tables of weak bots | +0.4 ± 0.3, level | the same |
| Of all decisions after a foreign size there, the search reached | 41%. The rest were in pots of three and more | the same |
| What the outside bot's foreign sizes before the flop cost a lab file | 2.03 ± 0.16: its first raises 0.73, its re-raises **1.37 ± 0.11** | `../outside_bot/WHERE.md` |

So it was judged once, against an attacker and at weak tables, and passed. **It never played among strangers who bet foreign sizes.** That is the gap.

**When the search starts.** Before the flop, once another seat has done something more than one big blind away from every size of our menu there, and only when two players are still in. The outside bot's usual first raise (to 2, ours is to 2.5) is half a big blind away, so it never starts the search. Its usual re-raise (about 4.3 times, ours is 3 times) always does.

## The files

| | |
| --- | --- |
| **Ours** | `mwi-1`: today's tree (`six-mwi`, the tree of our best bot), 60 card groups, 40 minutes, 29.4 million rounds. Made for the account lab, seed and tables there |
| **The stranger F** | The same tree after the flop, but before it the outside bot's usual sizes: opens to 2, re-raises to 4.3 times, a third raise to 3 times. Its own card tables (seed 1,319,001), 14 million rounds (seed 1,319,002). `lab.sh` |

The outside bot's own file isn't on this machine, so F stands for it.

## Part 1. The census: where does the loss sit?

**How.** Our file plays. An arm called **knows** plays the same file, but once somebody else has raised by a foreign size, F answers for it, before the flop only. After the flop our file plays on. So `knows` is about the best that any search before the flop could do here, because F has learned these sizes against these very players.

Every decision where the two differ is priced: both moves are played out many times on the same cards (`engine/crates/exam/src/forks.rs`). These prices add up to exactly what `knows` wins more, so they can be cut into piles without a rest (`engine/crates/exam/examples/preflop_forks.rs`):

| Cut | |
| --- | --- |
| Which raise we face | The first, the second, a third or later one |
| How far the size is from ours | More than one big blind (there the search starts), or nearer |
| How many are still in | Two (there the search can work), three, more |

Both seatings: ours alone among five of F, and one F alone among five of ours.

## Seeds

Block 1,319,001 to 1,319,040, "preflop-search", in `docs/research/seeds.json`, registered before the first counted hand.

| Seeds | Use |
| --- | --- |
| 1,319,001 and 1,319,002 | F's card tables and training |
| 1,319,003 and 1,319,004 | a second stranger, if there is time |
| 1,319,005 and 1,319,006 | the leaf tables, and which of them are needed |
| 1,319,011 and 1,319,012 | the census |
| 1,319,021 to 1,319,028 | the match: among strangers, among copies, at weak tables, the attackers |
| 1,319,031 to 1,319,040 | practice and speed, never counted |
| the rest | held |
