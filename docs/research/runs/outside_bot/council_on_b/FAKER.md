# The trick against the safer council, on the outside bot's file B

24 December 2026, $0. **Result: the safer council holds on B too.** The better of the two tricks is worth **+1.3 ± 1.1 bb/100** over a session; +5 is allowed, the upper 95% bound is +3.4. It is
about what it was on our lab file (+1.6 ± 0.9).

**The question.** Somebody holds the council's file, knows its rule, acts weak on purpose and then strikes. On our lab file the best of eight such tricks is worth +1.6 ± 0.9 bb/100 over a session, and +5 is allowed
(`../../council/PLAN.md`, "The result of bar 2", on `claude/council-8`). On B nobody had tried, and B is public. So anybody can hold it.

**The version:** `council:plcp:B?tables=DIR&salt=1&home=seat&pays=0.06&credit=7.5`, the code of main at `97198bb2`. Nothing under `src` is changed, and the programs of `claude/council-8` (9fa66efb) take B as they are.

## The result (24 December 2026, 17:57 UTC)

| Against five councils | On B | On our lab file |
| --- | --- | --- |
| **Live and wise: worth over a session, bb/100** | **+1.3 ± 1.1** (80 sessions) | +1.6 ± 0.9 |
| Limps for 5 hands, then strikes: worth over a session | +0.8 ± 0.5 | +0.6 ± 0.4 |
| What the 5 limping hands truly give away, big blinds | 0.6 ± 0.1 | 1.8 ± 0.4 |
| Open hands the credit pays for | 18 | 22 |
| What a strike wins, big blinds a hand | +0.17 ± 0.08 | +0.17 ± 0.05 |

- **Acting weak is cheaper on B**, and it doesn't matter: only the credit is worth taking, and it is as big as before. A strike books 0.02 big blinds a hand and costs 0.30, so it doesn't pay for itself here either.
- **Without the account the same trick would be worth about +13 ± 6 on B:** then a council that is open stays open to the end. That is what the safety is for. (A sum from the
  same rows, in which nobody has to pay for an open hand. The frozen council itself wasn't played.)
- **Who leaves and comes back under a new name**, per 100 hands and without a bar: **+2.6 ± 1.5 against one council alone** (on our file +1.7 ± 1.0), +10.7 ± 6.0 against five (+7.0 ± 4.4). Against one alone
  the figure is below 5, but its upper 95% bound is +5.4.
- **How the live row is counted**, as on our file: their open hands times what a strike wins in the second row, less what they truly gave away. In chips the live faker is at +1.8 ± 7.2, too noisy to say anything. No illegal move of the councils in the strikes.

**It took 49 minutes**, less than planned.

## What was played: the two tricks that decided on our file

| | Trick | Size | Expected error, bb/100 over a session |
| --- | --- | --- | --- |
| 1 | Limps for 5 hands, then strikes as fcpa6 as long as the credit of 7.5 lasts, then plays B | What the 5 hands truly give away: 300 sessions. How long the credit lasts: 100 sessions. What a strike wins: 8 sessions of notes, 300 deals each | 0.6 |
| 2 | The live, wise one: the same against five live councils, limping only until they open again, and B's own play when the credit is gone (`faker --how limps:1 --fill 1 --wise 1`) | 80 sessions of 300 hands | 1.1 |

- **Fewer deals a strike than on our file** (300, there 600), so that all of it fits in 75 minutes. With B's 28 GB and 14 GB of memory a session of trick 2 takes 126 core seconds, a deal of a strike 1.1.
- fcpa6 plays B itself before the flop, and it is measured against what it wins from five plain B on the same deals.
- Counted as there (`council/pays.py --attack`): what a strike wins a hand, times the open hands, less what was truly given away.
- **Checked before, on the seed for speed tests (1,317,128):** after 5 limps all 40 councils of 8 sessions were open to the faker, so the trick has something to work with on B too.

## The rule, fixed before the first deal and read once at the end

**It holds if the better of the two is worth less than +5 bb/100 over a session.** Its upper 95% bound is told too. Beside it, without a bar: somebody who leaves and comes back under a new name.

Scripts, raw rows and the reading: `faker/`. Seeds: 1,317,159 the hands of acting weak, 1,317,160 the live faker's cards and fcpa6's deals (two programs that deal differently). The weak tables' number 1,316,627 has to be given and isn't used.

**What it can't show:** other attackers than fcpa6, other tricks, and one council among weak players.
