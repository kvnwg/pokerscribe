# What does somebody win who knows the rule by which our books choose?

**Written 1 January 2027, 08:45 UTC (the manager), before the first counted hand.** $0. It is point 4 of [EQUALS.md](EQUALS.md), and the item `how-open-is-our-flop` of the review. The new rule lets five books choose among the moves that our own thinking mixes. To the thinking those moves are worth the same, so against the play that it expects the choice costs nothing. But whoever knows the rule (and our five books) knows which of our hands bet, and that is worth something to him. Here is how much, round by round, before any exam.

## The ruler

**The river** has been asked like this before ([BRAKE.md](BRAKE.md), [FREE.md](FREE.md)): real rivers, all our hands at once, and somebody who knows our move with every one of them and plays his best against all of them. New is that the books' leads are worked out over every hand that he can hold instead of by a thousand play-outs each (`adviser-exact=on`; the same move as the play-outs in 32 of 33 cases tried, the rest within the noise). Without that it would take days.

**The flop and the turn** had no such ruler, because the searcher looks no further than the round's end. Now there is one (`engine/crates/search/src/quality/open.rs`, the program `known`): the round is solved once as ever, and then once more for each way of playing it, **with our moves held as that way plays them with every hand** and everything else free, his moves and how both go on from the round's end. What he wins more than against another way is what knowing it is worth to him **on this round alone**. Its test: where we play as the solve says he gains nothing by knowing it, whoever gives up loses him at least the pot, whoever shoves everything pays.

**What it can't say:** one round at a time, with the rest of the hand played by the searcher's own tables; nobody learns here how long he would have to watch us before he knew; and it is the best that anybody could do, so nobody wins all of it.

## What is asked

Real hands up to the round, our file in our seat and five of a stranger in the others (the outside bot, `second`, `small`), rounds of two players. The ways:

| | The river | The turn | The flop |
| --- | --- | --- | --- |
| today's thinking | yes | yes | yes |
| f, half the trust with the brake (the refused exam's form) | yes | yes | (it doesn't lean there) |
| half the trust without the brake | yes | yes | yes, and he goes on from the end as our file does |
| three quarters without the brake | read in FREE.md | yes | |
| **that, and the books choose among its moves from 1 in 100 on (`equals`)** | yes | yes | yes |
| the same from 1 in 10 on | yes | yes | yes |
| f, and the books choose among its moves from 1 in 100 on | yes | | |
| the files' own move from half a blind on ([FLOP.md](FLOP.md)) | | | yes |

D is what he wins more from a way than from today's thinking, in bb/100 over all hands, the three tables alike.

**Changed at 09:40 UTC, before a counted hand:** the choice is now made inside the solve ([EQUALS.md](EQUALS.md#the-second-form-the-choice-inside-the-solve)), so the rows that choose are `lean-pick=` and no longer the play-outs' way: from 1 in 100 on and from 1 in 10 on; on the flop he goes on from the round's end as the book does that he is (half the trust alone too), because that is how the arm `equals-inside` plays it, and once as our file does; on the turn once as the book does that he is; on the river also over three quarters of the trust. On the river the exact sums of the play-outs' way stand beside them. With play-outs a single flop would take an hour of a core and more. `equals` in the rule below is then the form that goes on. The row for f with the choice on top is left out: f keeps its brake, and the choice needs a plan without one.

## The rule

1. **No more open than today:** D of `equals` on the three rounds added up, less 2 errors, isn't over 0. Then nothing stands in its way here.
2. **If it is more open** (over 0 by 2 errors): on the round that adds the most, the bar of 1 in 10 takes the place of 1 in 100 if that brings the sum down by 2 errors, and the evenings are asked about that form. Whatever is left goes to the owner beside the exam's result, in plain words: how safe is safe enough is his to say.
3. **A hole** (the sum is over +5 by 2 errors, the limit of the exam's attackers): `equals` doesn't go into an exam with that round.
4. If `equals` is dead by its evenings, the same lines are read for the form that goes on instead.

**Added at 09:58 UTC, before a counted hand.** Seven rivers of practice say that my guess for the river, just below, is far off: from the choice he won 46.6 bb/100 more than from today's thinking, from the choice with a bar of 1 in 10 17.6 more (100 hands, so the first is good to ± 23). If that holds, line 3 settles everything, and it would be a waste to wait for it until the evenings are through. So:

- **The river is asked first, here and now:** 2,000 hands at each of the three tables, the first of the 20,000 of BRAKE.md (10:17 UTC, still before a counted hand: the first 500 of each of its first four thousands, so that four cores have something to do). If D of the river alone, less 2 errors, is over +5, line 3 holds for the river, whatever the other rounds say: a pure choice of that kind doesn't go into an exam there. If D isn't that clear, the other 18,000 hands follow and all are read together.
- **The flop and the turn next, in the same way,** each alone against the same line, because what is out on one round may be harmless on another.
- It can only say no early, never yes: for lines 1 and 2 all hands are needed.
- **More practice** (10:17 UTC, the same seven rivers, all ways of SET=equal; what he wins more than from today's thinking): f -0.8 ± 1.1, half the trust without the brake -8.5 ± 4.6, that with the choice from 1 in 100 on inside the solve +60.9 ± 29.0 and by the adviser's sums +46.6 ± 22.9, from 1 in 10 on +21.3 ± 10.5, three quarters of the trust with the choice from 1 in 100 on +73.8 ± 33.7. On every one of the seven rivers each of the four choices gives him more.
- **What takes its place is known:** more trust without the brake wins as much from the three strangers on the river (0.75: +3.81 ± 0.25 over today's thinking; half the trust with the choice on top about +3.8) and is safer than today's thinking (he wins 6.17 ± 0.41 less). That is what such a solve is made for: of all ways to win a given amount from the books it gives away the least.

**Added at 10:18 UTC, before a counted hand of the flop or the turn: whose moves are asked about there.** The form that the machines play first is now that of [MORE_TRUST.md](MORE_TRUST.md), so the ways of `known.sh` are, each beside today's thinking:

- **Flop:** half the trust without the brake ([FLOP.md](FLOP.md)'s form b); three quarters (MORE_TRUST.md's form); three quarters with the choice from 1 in 100 on, and from 1 in 10; EQUALS.md's second form.
- **Turn:** f, the form of the refused exam; half the trust without the brake; three quarters; three quarters with both choices; EQUALS.md's second form.

**How they are read:**

- **A choice is out on a round** as soon as its D on that round alone, less 2 errors, is over +5, and that holds for every choice from 1 in 100 on. If it isn't out on the flop or on the turn, it may be asked there in whole evenings, on top of more trust on the other rounds, by a plan of its own, and lines 1 to 3 then hold for the sum of that form.
- **MORE_TRUST.md's form:** its D on the flop and on the turn added to the river's -6.17 ± 0.41 (FREE.md). Lines 1 to 3, with this form in the place of `equals`.

**What I expect:** on the river `equals` about 8 less than today's thinking (half the trust without the brake is 15.6 less, and the choice gives half of that back). On the turn and on the flop I don't know; I guess between 0 and 3 more on each, so the sum under 0.
