# The quiet striker: what does a cheat keep who knows the new upper line?

**Status, 30 December 2026, 15:55 UTC: CLOSED on the manager's word (15:53 UTC), the lock changes to `fits=` ([`../fits/README.md`](../fits/README.md)).** $0, one container and the lab's small files. It adopts nothing. The rule below was written at 14:52 UTC, before any hand of this page was counted.

**Result in one sentence: by the rule's sum, in which every open hand is worth the full strike to him, no line on sureness holds: with a fourth lambda (0.2, he gives up 0.05 a hand, S grows by 0.1 to 0.2) the best plan keeps +3.1 (upper +6.4) beside small and +4.6 (upper +8.3) beside second under 6 + 0.3, and +5.6 (+9.5) beside second under 6 + 0.4.**

Played live at the built word `upper=6:0.3`, 8 evenings beside each (1,321,665): the door was open in 85% and 93% of the hands and he gave up 0.040 and 0.025 a hand, as the sum says. **But the full strike is likely too much for a quiet man:** beside small our council's moves gave him 12.9 ± 4.2 bb/100, and 29.1 ± 6.4 to the one who takes all, on the same cards. Our council plays less wildly against somebody who looks less wild.
So "no line holds" is the safe side's answer, not a proven break. What a strike is really worth at each lambda is measured for the next lock.

**The first word** (15:20 UTC), from 12 evenings beside each stranger and three lambdas only (0, 0.05, 0.1). He needs very little to look quiet:

| | gives up a hand | S grows a hand after 30 hands: beside small, second |
|---|---:|---:|
| Takes all (lambda 0) | 0 | 0.80, 0.72 |
| Lambda 0.05 | 0.008 | 0.55, 0.44 |
| Lambda 0.1 | 0.027 | 0.33, 0.22 |

What the best plan keeps above our best bot untold, bb/100 (it may keep at most 5, by the upper g at most 7.5; one name all evening, because the built word lets nobody in who comes later):

| Line | beside small, middle (upper) | beside second, middle (upper) | |
|---|---:|---:|---|
| 6 + 0.3 | +2.1 (+4.2) | +4.2 (+7.3) | held by a hair, until the fourth lambda |
| 6 + 0.4 | +4.1 (+7.3) | **+5.5 (+9.2)** | breaks |
| 6 + 0.5 | **+5.4 (+9.1)** | **+6.3 (+10.2)** | breaks |
| 6 + 0.7 | **+6.7 (+10.6)** | **+7.1 (+11.0)** | breaks |

**Like you're five:** our bot is told "you sit alone, be brave", and it plays wild against anybody who looks different from us. A cheat likes that, because he knows how to win from a wild bot. The new idea: a cheat who takes all he can looks *much too* different, more than any real weak player.
So above an upper line the bot calms down again. But the cheat knows the line. He can take a little less and look less strange. How much does he still get?

## The line

Our notes say how sure they are that somebody isn't like us: the logarithm of the odds, **S**. The told door opens above the gate's line, 2.94 + 0.04 a hand. The new lid shuts it for a hand if S is over **6 + RATE x (hands held on him)** when that hand starts. RATE: 0.3, 0.4, 0.5, and 0.7 beside them.
Our best bot's own door (`door=0.02`) stays as it is and is the same for both forms, so it isn't in the sums.

## The quiet striker

He knows our file, our words, our models and our notes on him. At each of his decisions he takes the move with the most

`what it wins him, in blinds - lambda x (S after it)`,

S as our notes would have it after the hand, once with his cards turned up and once without, weighed by how often they are after such a move. Lambda 0 is the striker who takes all (`trap-all`); the larger it is, the more he plays like us. The **mask** plays our file's own moves.

He plays at a live council that is told that it sits alone and whose credit never runs out, so that the door hangs on the notes only. For every lambda:

- **c**: what he gives up a hand by his own sums, against his best move at each decision with our council as it stands (open or not). It holds both what he strikes less and what he wins less from the strangers.
- **the step of S** from hand to hand, all of its spread.

## His evening

300 hands, worked out backwards from the last one. At each hand he knows S, how many hands are held on his name and how many are left, and picks the best: a lambda, the mask, or a new name (nothing held on it, S = 0).
A hand that starts with S between the two lines is worth g - c to him, any other hand -c, where 0 is what he has at our best bot untold. So the plain ways (a strike every second hand, a mask until the door opens, a new name when he is over the line) are all among his plans.

g is what a strike of the clever cheat is worth on the real files ([`../README.md`](../README.md)): **0.024 blinds a hand while fewer than 60 hands are held on him, 0.087 after that** (upper figures 0.065 and 0.128; over an evening 0.076 and 0.115). g is a ceiling: that he strikes less with a larger lambda is in c.

## The rule

1. **A RATE holds** if the best plan, chosen on one half of the evenings and counted on the other and the other way round, takes at most **5 bb/100 an evening** more than from our best bot untold by the middle g, **and at most 7.5** by the upper one. It has to hold beside both strangers.
2. One figure for every RATE, and the largest that holds.
3. If S after a hand hangs on how high it stood or on how many hands are held, the steps are taken apart by that, and the page says so.
4. When `claude/mixed-pots-1` has pushed its word for the lid, the best plan is played against it live for a few evenings, to see that the sum is right: the share of the hands with the door open, and c.

## Cards

The rest of 1,321,661 to 1,321,700: 1,321,663 for the evenings of every lambda (the same cards, 0 to 23 beside four of the lab's small file, 1,000 to 1,023 beside four of its second one), 1,321,664 more of them, 1,321,665 to 1,321,669 the plan at the built word, 1,321,691 to 1,321,700 practice, never counted.

## What it can't say

The lab's files are small and its strangers weak: what he gives up against them (c) is likely more than against strong ones, and that would make the line look better than it is. So c is shown in two parts, moves while our chair is in and after it has folded. One chair among four strangers; nobody else with him.
