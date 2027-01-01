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

**Added at 11:35 UTC, before a counted hand of the flop or the turn: how many.** 1,600 hands at each of the three tables, every fifth two-player flop and turn of them: about 190 flops and 240 turns. That reads MORE_TRUST.md's form to about 0.3 on the flop and 1 on the turn, and a choice to 4 or so. Practice at `second`, which doesn't count (8 flops and 10 turns; what he wins more than from today's thinking): on the flop half the trust without the brake -3.4 ± 1.3, three quarters -1.4 ± 0.7, the three forms of the choice +38 to +56 (± 15 to 22); on the turn f +4.3 ± 2.4, half -0.5 ± 3.9, three quarters +6.1 ± 4.5, the choices +64 to +116 (± 25 to 45). So the choice looks out on every round, and the turn is where three quarters of the trust has to be looked at.

**What I expect:** on the river `equals` about 8 less than today's thinking (half the trust without the brake is 15.6 less, and the choice gives half of that back). On the turn and on the flop I don't know; I guess between 0 and 3 more on each, so the sum under 0.

## What came out on the river

**Read once on 1 January 2027 at 11:13:27 UTC:** 2,000 hands at each of the three tables, 481 rivers, none that couldn't be worked out. What somebody who knows our play by heart wins more than from today's thinking, bb/100; he wins 25.42 ± 2.75 from that. The last column is what the form itself wins more than today's thinking from the strangers, who know nothing.

| Form | Outside bot | `second` | `small` | The three alike | It wins more itself |
| --- | ---: | ---: | ---: | ---: | ---: |
| f: half the trust, with the brake | -0.32 ± 0.85 | +0.44 ± 0.96 | -0.20 ± 0.98 | -0.03 ± 0.54 | +1.85 ± 0.36 |
| half the trust without it | -13.86 ± 2.05 | -13.62 ± 1.83 | -19.04 ± 3.04 | -15.51 ± 1.37 | +2.49 ± 0.75 |
| half, and the choice from 1 in 100 on | +58.90 ± 7.07 | +65.91 ± 7.07 | +65.19 ± 7.13 | **+63.33 ± 4.10** | +6.05 ± 1.16 |
| half, and the choice from 1 in 10 on | +26.73 ± 3.73 | +32.81 ± 4.10 | +31.42 ± 4.59 | **+30.32 ± 2.40** | +5.37 ± 1.02 |
| three quarters, and the choice from 1 in 100 on | +61.94 ± 7.40 | +71.01 ± 7.59 | +71.34 ± 7.61 | **+68.10 ± 4.35** | +6.70 ± 1.21 |
| half, and the choice by the exact sums of the play-outs' way | +48.39 ± 6.13 | +54.15 ± 6.26 | +54.32 ± 6.36 | **+52.29 ± 3.61** | +5.67 ± 1.07 |

- **The choice is out on the river, in every form** (line: D less 2 errors over +5). `equals` and `equals-inside` go into no exam as they stand, and the evenings of theirs that hadn't begun are off the list.
- **Where my guess went wrong.** The solve is indifferent between the moves that it mixes, so choosing among them costs nothing with one hand, against somebody who doesn't change his play. I took that for all hands together. But the mix is what keeps him from knowing which hands bet: once every hand always does the one thing that the books like, he folds and calls exactly right. What is gained from the books is real (3.6 bb/100 over the same trust without the choice), and it is lent by an open door of sixty.
- **Trust is the cheaper way to the same money,** as [FREE.md](FREE.md) has it: three quarters without the brake won 3.81 ± 0.25 more than today's thinking on these rivers and gave him 6.17 ± 0.41 less.
- **Half the trust without the brake came out as before** (-15.63 ± 0.39 in [BRAKE.md](BRAKE.md) on 20,000 hands a table).
- **Still open:** the flop and the turn, where hands change after the round and a choice may give away less. They are asked next.

## What came out on the turn

**Read once on 1 January 2027 at 13:37:37 UTC:** 1,600 hands at each of the three tables, every fifth two-player turn of them, 98 turns, none that couldn't be worked out. What somebody who knows how we play the turn wins more than from today's thinking, bb/100. (From that he takes 82.56 ± 11.77 out of the pots from the turn on, which is all that there is to win and no measure of a weakness; it can't be held against the river's 25.42.) The last column is what the form costs against somebody who plays the turn just as our own thinking expects.

| Form | Outside bot | `second` | `small` | The three alike | It costs where nobody knows |
| --- | ---: | ---: | ---: | ---: | ---: |
| f: half the trust, with the brake | +0.53 ± 0.37 | -0.85 ± 0.74 | -1.40 ± 0.93 | -0.57 ± 0.42 | -0.08 ± 0.04 |
| half the trust without it | -1.11 ± 1.26 | -8.82 ± 2.92 | -3.83 ± 1.97 | **-4.58 ± 1.24** | -0.05 ± 0.12 |
| three quarters without it ([MORE_TRUST.md](MORE_TRUST.md)) | -1.79 ± 0.97 | -3.73 ± 2.99 | -2.39 ± 1.93 | **-2.64 ± 1.23** | +0.20 ± 0.14 |
| three quarters, and the choice from 1 in 100 on | +31.37 ± 8.03 | +51.12 ± 11.49 | +38.54 ± 10.34 | **+40.34 ± 5.81** | +1.04 ± 0.29 |
| three quarters, and the choice from 1 in 10 on | +12.25 ± 2.93 | +26.48 ± 6.61 | +19.92 ± 6.21 | **+19.55 ± 3.18** | +0.33 ± 0.17 |
| half, and the choice from 1 in 100 on | +35.09 ± 11.52 | +36.67 ± 8.37 | +39.90 ± 10.41 | **+37.22 ± 5.88** | +0.70 ± 0.24 |

- **The choice is out on the turn too, in every form.**
- **Three quarters of the trust without the brake gives him less than today's thinking, on the turn as on the river** (-2.64 ± 1.23 and -6.17 ± 0.41), and it costs 0.20 ± 0.14 against somebody who plays as our thinking expects. Practice had said +6.1 ± 4.5 on ten turns; it was luck. These forms still had the hole of [BY_HAND.md](BY_HAND.md) inside (where no file ever comes, they made every move alike).

## What came out on the flop, and the three rounds together

**Read once on 1 January 2027 at 13:56:36 UTC:** 1,600 hands at each of the three tables, every fifth two-player flop of them, 151 flops, none that couldn't be worked out. The columns are those of the turn. (From today's thinking he takes 73.03 ± 9.26 out of the pots from the flop on.)

| Form | Outside bot | `second` | `small` | The three alike | It costs where nobody knows |
| --- | ---: | ---: | ---: | ---: | ---: |
| half the trust without the brake, he goes on from the end as our file does ([FLOP.md](FLOP.md)'s b) | -4.25 ± 0.90 | -7.49 ± 2.32 | -6.69 ± 1.71 | **-6.15 ± 1.01** | +0.01 ± 0.07 |
| three quarters, the same ([MORE_TRUST.md](MORE_TRUST.md)) | -2.14 ± 0.58 | -3.90 ± 2.14 | -4.32 ± 1.42 | **-3.45 ± 0.88** | +0.29 ± 0.09 |
| three quarters, and the choice from 1 in 100 on | +40.90 ± 7.28 | +68.62 ± 12.22 | +51.49 ± 9.00 | **+53.67 ± 5.61** | +0.82 ± 0.13 |
| three quarters, and the choice from 1 in 10 on | +25.05 ± 4.52 | +34.64 ± 6.11 | +28.71 ± 4.93 | **+29.47 ± 3.02** | +0.33 ± 0.10 |
| half, the choice from 1 in 100 on, he goes on as the file does that he is | +35.69 ± 6.60 | +53.62 ± 9.26 | +41.83 ± 7.42 | **+43.71 ± 4.53** | +0.32 ± 0.11 |

- **The choice is out on all three rounds, in every form.** It is asked nowhere any more.
- **MORE_TRUST.md's form, the three rounds added up: -12.26 ± 1.57 (the flop -3.45, the turn -2.64, the river -6.17): no more open than today's thinking,** by the line of this page, and a good deal less. Half the trust without the brake would be less open still: -6.15, -4.58 and -15.63.
- **What it costs.** Against somebody who plays just as our own thinking expects, three quarters cost 0.29 ± 0.09 on the flop and 0.20 ± 0.14 on the turn; half costs nothing on either. That is the price at a strong one who thinks as we do, and it fits what [FREE.md](FREE.md) found on the river (0.31 ± 0.12 less from the stranger who thinks).
- **What it can't say:** each round is asked by itself, in pots of two, with our bets in the tree. Somebody who knows us wins on all rounds together, perhaps more than the sum, and nobody outside has our files. The attacker of [ATTACKER.md](ATTACKER.md) is asked about whole hands.
