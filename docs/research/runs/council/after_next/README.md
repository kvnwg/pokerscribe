# The council's version after the next one: what came out

**THE ANSWER, X1: not in yet.** Its tables play since 16:50 UTC on 25 December 2026. Against V1b it is read at about 18:20 UTC, against V1 and V0 at about 19:45 UTC. **Its price is in: 0.16.**

The plan, its rule and its seeds were written first: `PLAN.md`. $0, offline. Nothing here adopts anything.

## Which V1b this is

Written at 17:15 UTC, before any table was read. **V1b, X1 and X2 here weigh an agreed bluff the first way.** Such a bluff is played only if every kind of model sees a gain, and is then weighed against the other moves by the **average** of the kinds. Since 13:12 UTC the main code weighs it by **the kind that sees the least** (commit 5903579d0), and that is the V1b that would be bought. This branch took V1b in at 12:39 UTC and never got the change. Another session found it (`../next_version/JOINED.md` on `claude/exam-four-1`).

| | Weighing here | Touched? |
| --- | --- | --- |
| V0, today's council | | No, the same hands in both codes |
| V1, no extra bluffs | | No, it makes no such bluff |
| V1b, X1 and X2 | the first | Yes. V1b played otherwise in 3 of 20 sessions with the second one |

- **The question of this page is still asked fairly:** X1 and V1b differ only by the single people and by their prices. The manager decided that the tables go on.
- **The strikes and the prices of step 1 belong to the first weighing.** X1's 0.16 is not carried over to a version that would be bought. That one needs strikes of its own on the joined code.
- **What could differ:** with five kinds the one that sees the least sees a little less than with four. So under the second weighing X1 may bluff a little less often against V1b than here. How much that is worth isn't measured.

## Step 1: what five open councils lose, and the prices

Read once, 16:50 UTC, when all 16 sessions of both had played (300 deals a session from all six seats, seed 1,318,463, the lab file of `PLAN.md`; `readings/prices-first.txt`). Big blinds a hand more than from five plain files, the error by session:

| | `fcpa6` | `trap6` | Price by the old rule | Lowest price that holds against who plans a session: as it is | The account may go below 0 | Credit of 5 | Both |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **X1**, with single people | +0.392 ± 0.064 | **+0.612 ± 0.086** | **0.16** | about 0.20 | about 0.17 | about 0.19 | about 0.16 |
| V1b | +0.383 ± 0.063 | +0.677 ± 0.094 | 0.18 | about 0.22 | about 0.19 | about 0.21 | about 0.18 |
| *V1b on the planner's own lab file* | | *+0.623 ± 0.077* | *0.16* | *0.20* | *0.17* | *0.19* | *0.16* |

- **The old rule's price** is the worse loss and two errors, divided by five, rounded up. The tables here play at it, as planned.
- **The other four** come from the planner (`../planner/ACCOUNT.md`): somebody who plans a whole session around the council's account may win at most +5 bb/100 more than from five plain files, by the upper 95% bound. The rows behind it aren't in the repo, so `bound.py` works it out from its printed table (`readings/bound.txt`). It gives the planner's own four prices back for the planner's strike. Good to a cent.
- **X1 costs no more than V1b.** On the same deals `trap6` wins 0.065 ± 0.032 a hand less from it, `fcpa6` 0.009 ± 0.033 more. That is two errors at one attacker of two, so it isn't shown that single people make the council safer. It is shown well enough that they don't make it much worse.
- **V1b's 0.18 here and 0.16 on the planner's file are the same finding:** +0.677 ± 0.094 and +0.623 ± 0.077. The price has an error of about 0.02.
- **So a part of any lead of X1 at the tables below comes from its lower price.** In `../people/` 0.01 cost about 0.8 bb/100 at the folk, so the two cents here are worth roughly 1 to 2.
