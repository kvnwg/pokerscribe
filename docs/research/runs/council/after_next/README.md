# The council's version after the next one: what came out

**THE ANSWER, X1: no. Single real people as a fifth kind of model do not go into the next council.** Read once, 25 December 2026, 18:01 UTC, on 680 fresh sessions of 300 hands: X1 is ahead of V1b by **+1.8 ± 1.2 bb/100** in the figure that chooses. That is 1.5 errors, and the rule asked for 2.5. It is behind V1b by 2.5 errors nowhere.
**This isn't for want of hands.** A true lead of +5 would have shown with a chance of about 0.95. The 95% range is -0.5 to +4.2, and a part of the +1.8 probably comes from X1's lower price, 0.16 against 0.18.

**X2, the same with models fitted to each player, plays now** (at 18:05 UTC on 25 December). Its answer is due at about 19:50 UTC.

The plan, its rule and its seeds were written first: `PLAN.md`. $0, offline. Nothing here adopts anything.

## Step 2: X1 against V1b at the weak tables

Priced (every changed move played out 60 times against the very players), and below it in chips really won. bb/100, the error by session (`readings/chips-first.txt`). The kinds of model related to the players sit out, as in `PLAN.md`.

| | Folk, 200 sessions | Formula, 120 | Amateur, 120 | Learned, 120 | `gut`, 120 | **Half the folk, half the four others** |
| --- | --- | --- | --- | --- | --- | --- |
| V1b at 0.18, over the plain file | +32.6 ± 2.8 | +25.2 ± 2.9 | +8.9 ± 2.6 | +3.6 ± 1.1 | +51.3 ± 5.6 | +27.4 ± 1.7 |
| X1 at 0.16, over the plain file | +36.1 ± 2.8 | +21.7 ± 2.8 | +9.3 ± 2.8 | +4.1 ± 1.3 | +54.6 ± 5.4 | +29.2 ± 1.6 |
| **X1 less V1b, priced** | +3.5 ± 1.9 | -3.5 ± 2.4 | +0.4 ± 2.0 | +0.5 ± 0.5 | +3.3 ± 4.7 | **+1.8 ± 1.2 (1.5 errors)** |
| X1 less V1b, in chips | +4.3 ± 3.0 | -5.2 ± 2.3 | +3.2 ± 2.7 | +0.8 ± 1.1 | -0.5 ± 6.3 | +1.9 ± 1.7 |

- **Where it leads, the ground is kind to it.** The folk's tuning people come from the same sort of network as P's people, taught on other sites. That figure is a ceiling, and it is +3.5 ± 1.9.
- **At the invented players it rather costs:** -3.5 ± 2.4 priced, -5.2 ± 2.3 in chips. The rule's bar for a loss isn't reached (1.5 errors of 2.5), but nothing is won there either.
- **The +7.5 ± 2.1 of `../people/` at the four other places didn't come back.** Here the mean of those four is about +0.2 ± 1.4. There P was held against the average of four at one price (0.06), here against V1b, each at its own price. A good figure that was not asked for beforehand often shrinks on fresh cards. That is why it was asked again.
- **At the learned players X1 is V1b with a lower price,** because P sits out there. So its +0.5 ± 0.5 there comes from two cents of price alone. At the folk two cents are worth more, roughly 1 to 2 (`../people/`).
- **Point 3 of the rule (V1 and V0) can't change this answer any more.** X1 falls at point 2. Those tables still play, for X2 and for V1b's own sake, but after X2's.

**What I would put forward: V1b without single people,** with the account and the price that the planner's test chooses. P stays in the code, off unless its letter is asked for.

## Which V1b this is

Written at 17:11 UTC, before any table was read. **V1b, X1 and X2 here weigh an agreed bluff the first way.** Such a bluff is played only if every kind of model sees a gain, and is then weighed against the other moves by the **average** of the kinds. Since 13:12 UTC the main code weighs it by **the kind that sees the least** (commit 5903579d0), and that is the V1b that would be bought. This branch took V1b in at 12:39 UTC and never got the change. Another session found it (`../next_version/JOINED.md` on `claude/exam-four-1`).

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
