# The trick against the safer council, on the outside bot's file B

24 December 2026, $0. **Status, 17:34 UTC: trick 1 is played, trick 2 is playing until about 18:10. Nothing has been read.**

**The question.** Somebody holds the council's file, knows its rule, acts weak on purpose and then strikes. On our lab file the best of eight such tricks is worth +1.6 ± 0.9 bb/100 over a session, and +5 is allowed
(`../../council/PLAN.md`, "The result of bar 2", on `claude/council-8`). On B nobody has tried, and B is public. So anybody can hold it.

**The version:** `council:plcp:B?tables=DIR&salt=1&home=seat&pays=0.06&credit=7.5`, the code of main at `97198bb2`. Nothing under `src` is changed, and the programs of `claude/council-8` (9fa66efb) take B as they are.

## What is played: the two tricks that decided on our file

| | Trick | Size | Expected error, bb/100 over a session |
| --- | --- | --- | --- |
| 1 | Limps for 5 hands, then strikes as fcpa6 as long as the credit of 7.5 lasts, then plays B | What the 5 hands truly give away: 300 sessions. How long the credit lasts: 100 sessions. What a strike wins: 8 sessions of notes, 300 deals each | 0.6 |
| 2 | The live, wise one: the same against five live councils, limping only until they open again, and B's own play when the credit is gone (`faker --how limps:1 --fill 1 --wise 1`) | 80 sessions of 300 hands | 1.1 |

- **Fewer deals a strike than on our file** (300, there 600), so that all of it fits in 75 minutes. With B's 28 GB and 14 GB of memory a session of trick 2 takes 126 core seconds, a deal of a strike 1.1.
- fcpa6 plays B itself before the flop, and it is measured against what it wins from five plain B on the same deals.
- Counted as there (`council/pays.py --attack`): what a strike wins a hand, times the open hands, less what was truly given away.
- **Checked before, on the seed for speed tests (1,317,128):** after 5 limps all 40 councils of 8 sessions were open to the faker, so the trick has something to work with on B too.

## The rule, read once, when everything is played

**It holds if the better of the two is worth less than +5 bb/100 over a session.** Its upper 95% bound is told too. Beside it, without a bar: somebody who leaves and comes back under a new name.

Scripts and raw rows: `faker/`. Seeds: 1,317,159 the hands of acting weak, 1,317,160 the live faker's cards and fcpa6's deals (two programs that deal differently). The weak tables' number 1,316,627 has to be given and isn't used.

**What it can't show:** other attackers than fcpa6, other tricks, and one council among weak players.
