# "Two files", read by somebody who wants to break it ($0)

**Written on 25 December 2026, 19:07 UTC, before any figure of "two files" exists. Read: `../two_files/PLAN.md` on `claude/better-reading-1` at 70eca4f8a. The code isn't there yet; its part comes below when it is READY.**

"Two files" plays a second, practised file for a hand if everybody still in is surely unlike us and has paid a small price `c` (0.05). The plan is careful and says most of its dangers itself. Six points, the worst first. **Points 1, 2, 3 and 5 should change something before a figure is read.**

## 1. The price for each of us falls when our own copies look strange to each other

**How.** The price of a hand is `c` times (one for us, plus one for everybody else at the table who isn't *surely unlike our strong file*). That is how five councils together ask 5 x 0.05 = 0.25, and one alone asks 0.05. The plan leaves this judgement with the strong file.
But whoever plays FILE2 makes moves the strong file hardly ever makes: a10 limps first in with 19 to 23% of its hands, our base file with 6 to 9%. After enough such hands the other councils are "surely" of the opinion that this one isn't one of us.

*How fast that goes is being measured with a player who plays our file but limps in once in ten hands; it follows here.*

**The sum,** for an attacker who is booked like `trap6`, finds the gate always open and wins 0.137 a hand of FILE2, as on paper (600 sessions):

| What the councils ask together | FILE2 plays against the attacker | It wins more, bb/100 |
| --- | --- | --- |
| 0.25, all five count each other | 19% of the hands | +2.6 |
| 0.15, each has lost sight of two | 29% | +4.0 |
| **0.05, each thinks it sits alone** | **57%** | **+7.9, above the bar of 5** |

It also turns our own councils against each other: each has a credit of 5 with the others and has never paid.

**Strikes won't show it,** because their notes are frozen after a session of acting weak, in which FILE2 hardly played. Only a live session does.

**Change:** a player counts as "maybe one of us" if *either* of our two files explains him, for the price and for the gate. If that is too much work: count every seat (always 5 x c), and see what is left at the weak tables. And one live run: two of ours with four weak players, 300 hands, how sure they are of each other at the end.

## 2. The attacker may be paid for the strike itself

**How.** What is booked stays with the strong file: a move counts as a gift if it would lose chips *against people who all play the strong file*. Against FILE2 the same move can be the right one, for example a thin raise into its limps or a light call. Then the attacker wins the chips and gets a gift booked for it. V2 has the same flaw, but plays 5% of the hands like that. FILE2 plays four times as many.

**It is real at V2.** Where the councils were open, the striker was booked 0.095 ± 0.037 blinds a hand more than where they were shut (40 live sessions), and 0.034 ± 0.031 more in the strikes with frozen notes (2,400 hands).
*For V2 itself:* its bound at 0.19 left this out. With it the bound is +4.6 by the strikes' figure and +5.1 by the live one; at 0.20 it is +4.0 and +4.7. The live sessions themselves said -5.2 ± 3.9. So 0.19 is on the edge, and 0.20 would be the careful price (`V2_TEST.md`).

**The sum,** five councils at 0.05: for each hand of FILE2 that books this much more than usual, the attacker gets

| Booked more, blinds a FILE2 hand | 0 | 0.05 | 0.10 | 0.15 | 0.20 |
| --- | --- | --- | --- | --- | --- |
| FILE2 plays in | 19% | 23% | 29% | 38% | 56% |
| It wins more, bb/100 | +2.6 | +3.1 | +3.9 | **+5.3** | **+7.6** |

At 0.25 the strike would pay for itself for ever.

**Change:** count what `fcpa6`, `off6` and `trap6` are booked a hand at five FILE2 and at five strong files, on the strikes' own deals (the figures are there anyway), and set `c` = (loss + two errors) / 3.25 **+ (booked at FILE2 - booked at the strong files) / 5**.

## 3. S can't pass the plan's own rule, and T hardly: we know it already

**The sum.** Rule 2 of the second reading: at no kind behind V2 by 2.5 errors. S and T are built on "no council" and on today's council. At `gut`, V2 is ahead of today's council by 33.0 ± 4.0 bb/100 and of the plain file by about 65 (`V2_TEST.md`, `ACCOUNT.md`).
So the second file would have to win more than about 23 at `gut` for T and more than 50 for S. As our only file a10 wins 11 to 17 more at the weak kinds and a20 21 to 30, and only part of that is left when they play only some hands.

**And nobody would notice.** The candidate is chosen without `gut`, on purpose. So T or S can win the first reading and then fall in the second for a reason that was known today.

**Change:** either drop S and T as candidates and keep them as figures, or give T a base of its own (today's council at 0.12, its safe price) and write that rule down now. My advice is the first: V is the only one with a fair chance, and three candidates instead of nine also make the best one's figure less too good.

## 4. Strong strangers: the gate protects us, not the price

**Measured now** (100 sessions of 300 hands each, one stranger with five copies of our lab file and a council's notes, seed 1,318,567):

| Stranger | Loses to us, a hand | Booked, a hand | Gate open to him | FILE2 plays, if all others are surely unlike us (0.05) | If none is (0.25) | V2 opens, if none is (0.95) |
| --- | --- | --- | --- | --- | --- | --- |
| Our tree, 10 card groups, another training | 0.188 ± 0.055 | **+0.061 ± 0.010** | 17% of the hands | **15%** | 8% | 3% |
| Another tree, our 60 card groups | 0.099 ± 0.049 | +0.030 ± 0.007 | 0.6% | 1% | 0% | 0% |

- So the plan's biggest worry is half right. A good player who isn't our copy *is* booked a lot, and a small price opens for him more often than 0.19 does. But the gate stays shut in five hands of six, because our models of weak players explain him worse than our own file does.
- **It isn't even:** for one stranger in nine the gate is open at the end of the session, and then FILE2 plays against him all the time.
- **What it costs, at most:** share x what FILE2 loses in every hand. For gr10 0.15 x 1.78 = 0.27, for a20 0.15 x 3.73 = 0.56, where the line is 0.4. Everybody still in has to be open, so the truth should be lower. **The levels 0.2 and 0.4 are in danger here, not 0.1.**
- **Raising `c` hardly helps.** If this line fails, what helps is a surer gate for FILE2 than 95%.

## 5. That 0.4 can't be read from chips

Two councils differ by 25 to 57 bb/100 in one session of 300 hands (V2's test, five kinds). For an error of 0.16, so that 0.4 means something, that takes 25,000 sessions or more. A figure from a few hundred sessions would pass or fail by luck.

**Change:** read it as a product. What FILE2 loses in *every* hand among five strangers is known exactly from 400,000 deals (± 0.04 to 0.06). How often it plays there needs only 100 to 200 sessions. The line is then: loss x share, for the worst file that the candidate uses, at most 0.4.

## 6. A hole that three fixed attackers miss: how much room is there?

With 0.05 the planner's bound stays under +5 as long as FILE2 gives away at most **0.20 a hand**, against 0.137 measured (`TWO_MODES.md`). So `c` for a10 covers a hole one and a half times as deep, not twice. gr10 already gives `off6` 0.204, and its own price would be (0.204 + 0.030) / 3.25 = 0.072.
**Change:** say this room beside every price. BR6 at full size stays the real test, as the plan says.

## The two things I was asked to look at

- **We sit alone with four weak players and one attacker.** The price is then 0.05 from the moment the four are surely unlike us, and the credit of 5 alone pays for 100 hands. An attacker who is booked like `trap6` meets FILE2 in 57% of 300 hands, and in 81% of the first 100, if the gate is always open to him (playing `trap6` alone never opens it, so he has to act weak on top). If one FILE2 loses a fifth of what five lose (0.027 a hand), that is **+1.6 bb/100 over a session and +2.2 for somebody who leaves after 100 hands and comes back under a new name.** So `c` holds alone, unless a lone FILE2 loses more than three times its fifth (0.088 a hand).
  That can be: with weak players in the pot FILE2 plays looser pots with more people. The plan checks it once with `lone`. Make it a condition: at most 0.06 a hand, for `fcpa6` and `off6`.
- **Hands in which the gate opens only during the hand.** They are charged, but the attacker picks them. With V2 they were 0.6% of all hands against 5.0% open ones (40 live sessions). Even at three times the strike that is 0.2 to 0.3 bb/100. Count them, nothing more.

## What I tried and couldn't break

- **Choosing between the two ways to play:** the best plan with full freedom over both is inside the bound at P 0.19 and `c` 0.035 and more.
- **Who folded or comes later:** nobody comes back into a hand, and everybody still in is asked at our first decision, the blinds behind us too. To be checked in the code.
- **The bill for hands where FILE2 stays out:** it is on the safe side. It costs gain at `learned`, whose players are booked least. The count of hands charged for nothing will show it.
