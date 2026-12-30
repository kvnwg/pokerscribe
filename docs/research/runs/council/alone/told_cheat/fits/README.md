# Fits: what does a cheat keep who has to look like one of our weak kinds?

**Status, 30 December 2026, 17:15 UTC: FIRST WORD: on the edge. It leans to "holds by the worth measured", not to "holds" by the ceiling, and the whole gap is one of the four kinds: the doubles (D).** The rule stood here at 15:54 UTC, before any hand was counted. $0, one container and the lab's small files. It adopts nothing. The lock is built by `claude/mixed-pots-1` (`fits=FREE:RATE`, `../upper/README.md` there).

**Like you're five:** our bot may be brave against weak players. A cheat isn't weak, but he wants us to be brave, because he knows how to win from it. The new lock asks: "Do you play like any weak player I know?" A cheat who takes all he can doesn't, so the door stays shut.
So he has to put on a costume: play like a weak player most of the time. A costume costs him chips. How many, and what is left?

## First word, 17:15 UTC (6 evenings for each way beside each stranger; the second 6 of the best costume are being played)

What the best cheat in costume keeps over 300 hands, in bb/100 above what he has at our best bot untold. In brackets by the upper worth of a strike. Asked: at most 5 (7.5).

| line | beside `small`: ceiling, r = 1 | with r as measured | beside `second`: ceiling, r = 1 | with r as measured |
|---|---:|---:|---:|---:|
| **10 + 0.3** | +0.9 (+0.9) | +0.2 (+0.3) | **+6.2 (+9.8)** | **+3.7 (+5.7)** |
| 10 + 0.2 | +0.1 (+0.2) | +0.1 (+0.2) | +5.1 (+8.4) | +2.6 (+4.2) |
| 10 + 0.1 | +0.1 (+0.1) | +0.1 (+0.1) | +3.7 (+6.4) | +1.4 (+2.6) |

**The costume is the doubles.** By the kind he dresses up as, at 10 + 0.3 beside `second` (r = 1): **D +6.2 (+9.8)**, G +1.5 (+3.6), T +0.1 (+1.1), R 0.0 (0.0). Beside `small` no kind brings him 1.

| striker beside `second` | gives up a hand, blinds | r | gate open | bits a hand after 30 hands: G | T | D | R |
|---|---:|---:|---:|---:|---:|---:|---:|
| takes all | 0 | 1 | 99% | 0.60 | 1.57 | 0.92 | 2.48 |
| dressed as D, lambda 0.05 | 0.003 | 0.47 ± 0.12 | 96% | 0.64 | 0.97 | **0.12** | 2.21 |
| dressed as D, 0.1 | 0.013 | 0.41 ± 0.09 | 89% | 0.55 | 0.82 | **0.06** | 2.02 |
| dressed as D, 0.2 | 0.069 | 0.32 ± 0.09 | 87% | 0.22 | 0.39 | 0.13 | 1.25 |

In words: beside `second` it costs him almost nothing (0.3 bb/100 by his own sums) to look like one of the doubles, and the door then stands open to him in more than 8 of 10 hands. What saves the lock there is only that such a cheat strikes less than half as well (r), and r is known to about a quarter of itself. One standard error more on r, and he stands at about 5.

**What would shut it, by the same rows:** a least sum over G, T and R alone (D may still play, it just can't vouch for anybody). Then his best costume keeps +1.5 (+3.6) at the ceiling. What that costs us at weak tables isn't in my rows: how many weak players are explained by D alone? `claude/mixed-pots-1` has those rows.
It wouldn't stop the calm strong player in costume of `claude/one-bot-1` (`../third/`, first word 17:06 UTC) if T explains him too: in my rows T and D both explain `small` and `second` at 0.0 to 0.1 bits a hand.

## The cap on what one hand may say (`loudest=1`, `shout=1`) doesn't touch this cheat, 19:00 UTC

`claude/one-bot-1` shuts the calm player in costume with it, because he is loud in one hand of five and like us in the other four. The striker dressed as a double is a little unlike us in nearly every hand. Read off my evenings of 1,321,671 (every step of the sureness at most 1, the gate flat at 2.94, the line 10 + 0.3 as it is):

| hands with the door open | as built | with the cap |
|---|---:|---:|
| beside `second`, dressed as D, lambda 0.05 | 87% | 85% |
| dressed as D, 0.1 | 78% | 76% |
| dressed as G, 0.1 | 45% | 41% |
| beside `small`, dressed as D, 0.1 | 23% | 21% |

So the two cures are for two cheats: the cap for the calm one; for this one a tighter rate, or a sum in which D vouches for nobody.

## The lock

Our notes keep, for each of the council's four weak kinds (G invented, T learned types, D doubles, R amateurs), the **bits** of surprise: how many bits his moves and his shown hands cost that kind above what the kind itself expected. For each kind the sum never falls below 0, so nobody can save up. The least of the four counts.
The told door is shut for a hand if that least sum is over **10 + 0.3 x (hands held on him)** when the hand starts. And it opens only if the notes are 95% sure that he isn't like us, as before (the gate's line 2.94 + 0.04 a hand). Beside it FREE + RATE 10 + 0.1 and 10 + 0.2.

## The cheat in costume

He knows our file, models, notes and the lock. For the evening he picks **one kind** to look like. At each of his decisions he takes the move with the most

`what it wins him, in blinds - lambda x (bits it costs that kind, expected over whether his cards are shown)`.

His moves are those of the striker (`trap-all`: he answers best before the flop and on the river and waits in between), and he may also bet half a pot or a pot on the flop and the turn for looks (`trap-quiet`; such a bet never counts as better than his best other move). Lambda is one price for all, so wherever the kind's likeliest move is cheap he makes it, and where our file's best answer pays he takes that.
**The other end:** somebody who plays well (our own file, or the lab's `small` and `second`) and strikes rarely. Their bits by kind are counted in the same rows, so if one of our kinds explains strong play too, it is seen there.

For each kind and lambda, at a live council that is told that it sits alone and whose door hangs on the gate alone:

- **c**: what he gives up a hand by his own sums against his best move with our council as it stands.
- **The bits a hand** of every kind, all of their spread, and the share of hands with the gate open.
- **r**: the part of a strike that is left. At each of our decisions with only him still in, what our council does instead of the file is priced against his real cards, over all the hands that we could hold there (`gave`, `fill.rs`). r is what it gives him in an open hand, divided by the same for the striker who takes all, on the same cards; at most 1.

## His evening

300 hands, worked out backwards from the last one: with so many hands left and so much on the chosen kind's sum he picks a lambda. A hand with the door open is worth g x r - c, any other -c, against what he has at our best bot untold. g as measured on the real files: 0.024 blinds a hand with under 60 hands held on him, 0.087 after that (upper 0.065 and 0.128; [`../README.md`](../README.md)).
On the safe side: the door is taken as open whenever he is under the lock's line and at least 9 hands are held on him, if the gate lets that lambda in at all in more than half of its hands; and only the chosen kind's sum counts, which is never below the least of the four.

## The rule

The best plan, over kinds and lambdas, picked on one half of the evenings and counted on the other and the other way round, beside `small` and beside `second` each: at most **5 bb/100** more than from our best bot untold by the middle g, and at most **7.5** by the upper one.

1. **It holds** if both figures hold with r = 1, the ceiling.
2. **It holds by the worth measured** if they hold only with r as measured. The answer then says both figures, and how sure r is.
3. **It breaks** if one of them is over with r as measured.

First word with the kinds and lambdas that are in by 18:00 UTC; the answer after the best plan has been played live, at the built word if it is there.

## Cards

The rest of 1,321,661 to 1,321,700: 1,321,671 for every kind and lambda (0 to 11 beside four of `small`, 1,000 to 1,011 beside four of `second`; first 6 of the 12 for all four kinds, then the rest for the best two), 1,321,672 for r, 1,321,673 for the best plan live. 1,321,691 to 1,321,700 practice, never counted.

## What it can't say

The lab's files are small, and what he gives up against weak strangers is likely more than against strong ones: that makes a lock look better than it is. One chair among four strangers, one name all evening (the built word lets nobody in who comes later). Whoever finds a cleverer costume than one price per bit may keep more.

## Corrections

- **16:22 UTC.** The first price was blind to his own hand (it counted his own cards among those that he can't hold), so a shown hand looked free. Seen in practice: at a price of 3 he showed 78% of his hands. Mended; the 12 evenings of `0.2:T` played with it are void and set aside. Evenings with lambda 0 don't use the price and stand.
- **16:43 UTC, before the doubles' rows beyond 0.05 were read.** Whatever costume he wears, the sum that suits him best counts (the lock takes the least of the four anyway): the backwards sum may mix all costumes. That can only help him.
- **18:22 UTC, before the evenings on 1,321,672 start.** The best plans were played at the built lock (8 evenings each, 1,321,673). Beside `small`, dressed as G, an open hand was worth 1.7 ± 0.3 times what it is to the one who takes all, so "r is at most 1" may flatter the lock. The answer's r therefore has **no ceiling**: it comes from 40 evenings a way on 1,321,672, the plans at the built lock (dressed as G beside `small`, as D and as G beside `second`) and the one who takes all at the same council without the lock, on the same cards. The answer reads these 40 alone: open hands times g times this r, less what he gives up; one error by evening, r's own in it. The rule's bars stay. r = 1 is still shown beside it.
