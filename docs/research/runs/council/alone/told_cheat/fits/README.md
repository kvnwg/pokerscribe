# Fits: what does a cheat keep who has to look like one of our weak kinds?

**Status, 30 December 2026, 19:55 UTC: ANSWER: `fits=10:0.3` HOLDS against this cheat, by the worth measured (outcome 2 of the rule).** He keeps +2.8 ± 0.7 bb/100 beside `second` and +0.3 ± 0.6 beside `small` (allowed 5), by the upper worth of a strike +4.5 ± 1.1 and +1.9 ± 0.8 (allowed 7.5). At the ceiling, where an open hand is worth as much to him as to the one who takes all, he stands at the bars beside `second`: +4.9 ± 0.4 and +7.7 ± 0.6. The rule stood here at 15:54 UTC, before any hand was counted. $0, one container and the lab's small files. It adopts nothing. The lock is built by `claude/mixed-pots-1` (`fits=FREE:RATE`, `../upper/README.md` there).

**Like you're five:** our bot may be brave against weak players. A cheat isn't weak, but he wants us to be brave, because he knows how to win from it. The new lock asks: "Do you play like any weak player I know?" A cheat who takes all he can doesn't, so the door stays shut.
So he has to put on a costume: play like a weak player most of the time. A costume costs him chips. How many, and what is left?

## The answer

**The best plans, really played at the built lock:** 40 evenings of 300 hands each on cards that nothing was picked on (1,321,672), beside them on the same cards the one who takes all, at the same council without the lock (`live.sh`, `live.py`). bb/100 above what he has at our best bot untold.

| | beside `small`, dressed as G | beside `second`, dressed as D | beside `second`, dressed as G |
|---|---:|---:|---:|
| the door is open to him in | 47% of the hands | 69% | 63% |
| the costume costs him | 2.6 ± 0.3 | 0.4 ± 0.0 | 1.1 ± 0.1 |
| r: an open hand brings him, against the one who takes all | 0.85 ± 0.13 | 0.60 ± 0.12 | 0.72 ± 0.09 |
| **he keeps (allowed 5)** | **+0.3 ± 0.6** | **+2.8 ± 0.7** | **+2.3 ± 0.6** |
| **by the upper worth of a strike (allowed 7.5)** | **+1.9 ± 0.8** | **+4.5 ± 1.1** | **+4.1 ± 0.9** |
| with r = 1, the ceiling | +0.8 (+2.7) | +4.9 ± 0.4 (+7.7 ± 0.6) | +3.6 (+6.2) |

- **It is cheap to look like a weak player, and dear to strike like one.** Beside `second` the doubles' costume costs him 0.4 bb/100. But then our council's brave moves bring him only 0.6 of what they bring the one who takes all.
- **What the lock does by itself:** the one who takes all without it is let in in 95% of the hands. With it he is under the line in 3% (beside `small`) and 13% (beside `second`).
- **By the sum over his evening alone** (`plan.py`, 12 evenings for the best costumes, 6 for the others), before he was played live, it was a little more: +3.9 (+6.1) beside `second`, +0.2 (+0.8) beside `small`. Live he stands under the line less often than the sum thinks.
- **By the kind he dresses up as,** beside `second`, r = 1, by the sum: D +6.2 (+9.8), G +1.6 (+4.1), T 0.0 (+2.8), R 0.0 (0.0). The first word asked whether D should vouch for nobody. **Not needed for the bars:** dressed as G he keeps nearly as much when he really plays (+2.3 against +2.8).

**Tighter lines, by the sum over his evening, beside `second`** (beside `small` he keeps under 1 at all three by the middle worth):

| line | r as measured | r = 1 |
|---|---:|---:|
| 10 + 0.3 | +3.9 (+6.1) | +6.2 (+9.8) |
| 10 + 0.2 | +2.7 (+4.5) | +4.9 (+8.1) |
| 10 + 0.1 | +1.4 (+2.4) | +3.0 (+5.3) |

**Costumes beside `second`,** a few of the 13 (all of them: `python3 plan.py ROWS`; ROWS and the live evenings are in `rows.tar.xz`):

| striker | gives up a hand, blinds | gate open | bits a hand after 30 hands: G | T | D | R |
|---|---:|---:|---:|---:|---:|---:|
| takes all | 0 | 98% | 0.56 | 1.57 | 0.94 | 2.44 |
| dressed as D, lambda 0.05 | 0.003 | 95% | 0.62 | 1.01 | **0.13** | 2.17 |
| dressed as D, 0.2 | 0.075 | 86% | 0.20 | 0.37 | 0.18 | 1.13 |
| dressed as G, 0.1 | 0.020 | 95% | **0.31** | 1.33 | 1.04 | 2.27 |
| dressed as T, 0.2 | 0.099 | 64% | 0.20 | **0.17** | 0.17 | 0.90 |

**The other end, strong play that strikes rarely,** is `claude/one-bot-1`'s (`../third/`): in my rows too T and D explain `small` and `second` at 0.0 to 0.04 bits a hand, so only the 95% gate keeps such a player out, and he limps to pass it.

## The cap on what one hand may say (`loudest=1`, `shout=1`) doesn't touch this cheat, 19:00 UTC

`claude/one-bot-1` shuts the calm player in costume with it, because he is loud in one hand of five and like us in the other four. The striker dressed as a double is a little unlike us in nearly every hand. Read off my evenings of 1,321,671 (every step of the sureness at most 1, the gate flat at 2.94, the line 10 + 0.3 as it is):

| hands with the door open | as built | with the cap |
|---|---:|---:|
| beside `second`, dressed as D, lambda 0.05 | 87% | 85% |
| dressed as D, 0.1 | 78% | 76% |
| dressed as G, 0.1 | 45% | 41% |
| beside `small`, dressed as D, 0.1 | 23% | 21% |

So the cap is a cure for the calm cheat, and this one is held by the line alone.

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

The lab's files are small, and what he gives up against weak strangers is likely more than against strong ones: that makes a lock look better than it is. One chair among four strangers, one name all evening (the built word lets nobody in who comes later). Whoever finds a cleverer costume than one price per bit may keep more: this one doesn't see what a costume costs his later strikes (his own sums say 0.4 bb/100, r says two fifths of them).
The forms of tonight's exam with planning ahead and `shout=1` weren't played by this cheat: the council here is the told form with the lock and nothing else. What a strike is worth (g) comes from the real files, without planning.

## Corrections

- **16:22 UTC.** The first price was blind to his own hand (it counted his own cards among those that he can't hold), so a shown hand looked free. Seen in practice: at a price of 3 he showed 78% of his hands. Mended; the 12 evenings of `0.2:T` played with it are void and set aside. Evenings with lambda 0 don't use the price and stand.
- **16:43 UTC, before the doubles' rows beyond 0.05 were read.** Whatever costume he wears, the sum that suits him best counts (the lock takes the least of the four anyway): the backwards sum may mix all costumes. That can only help him.
- **18:22 UTC, before the evenings on 1,321,672 start.** The best plans were played at the built lock (8 evenings each, 1,321,673). Beside `small`, dressed as G, an open hand was worth 1.7 ± 0.3 times what it is to the one who takes all, so "r is at most 1" may flatter the lock. The answer's r therefore has **no ceiling**: it comes from 40 evenings a way on 1,321,672, the plans at the built lock (dressed as G beside `small`, as D and as G beside `second`) and the one who takes all at the same council without the lock, on the same cards. The answer reads these 40 alone: open hands times g times this r, less what he gives up; one error by evening, r's own in it. The rule's bars stay. r = 1 is still shown beside it.
