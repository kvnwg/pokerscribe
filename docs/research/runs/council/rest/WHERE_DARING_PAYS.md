# Why daring wins so little at `amateur` and at the folk ($0, one look at rows that were there, no bar, 31 December 2026, 17:01 UTC)

The rows of [MORE_DICE_REAL.md](MORE_DICE_REAL.md): the real file, 64 evenings at each table. Nobody asked them this question beforehand, so what stands here is an idea with figures and no result.

**Like you're five:** our new robot dares two things more often: to pay to see a card, and to push its opponents. Paying is right against everybody. Pushing is right only against people who give up when they are pushed. Two of our four kinds do. The other two, and real people are one of them, don't.

## What less care changes, by the way the move goes

`margin=0.7` instead of 1 with the same dice, bb/100 (the mean of the two pairs of forms that differ in nothing else):

| The braver council ... | `formula` | `learned` | `amateur` | The folk | `amateur` and folk |
| --- | ---: | ---: | ---: | ---: | ---: |
| **calls where it folded** | +7.6 ± 0.4 | +3.4 ± 0.3 | +2.0 ± 0.2 | +1.2 ± 0.2 | **+1.6 ± 0.2** |
| **raises more** (raises where it didn't, or a bigger size) | +4.2 ± 0.9 | +1.3 ± 0.4 | -1.1 ± 0.4 | -1.5 ± 0.4 | **-1.3 ± 0.3** |
| all the rest | -0.5 ± 0.6 | +1.0 ± 0.3 | +0.8 ± 0.4 | +0.0 ± 0.2 | +0.4 ± 0.2 |

**So at these two kinds the raises eat most of what the calls win.**

- **It isn't that we don't know them yet.** In none of the three hundreds of an evening do the raises win anything at `amateur` or at the folk, not in the last one either (-1.0 ± 0.7 and -0.3 ± 0.6), while at `formula` they win +2.8, +3.1 and +4.4.
- **Today's plan says the same from the other side.** After the flop it wins at `amateur` and the folk just by raising less: it checks or calls instead of raising, or raises smaller (+23.7 and +8.6 together). At `formula` and `learned` those very changes lose (-11.3 and -2.3).
- **The calls** are most of the gain everywhere, most of them before the flop, and small each time: +0.4 bb a changed hand at both kinds, +1.3 at `formula`.
- **Why the folk stays small anyway:** the new form moves otherwise 21 times in 100 hands there (32 times at `formula`), and such a move is worth a fifth of one at `formula`.

## What I make of it

The errors that `margin` takes off are only the luck of the dice. Whether a call is right hangs on what the others hold, and the notes know a lot about that. Whether a raise is right hangs on how they answer it, and that is what our models know least about people. More dice don't help there: they make a wrong picture sharper. (My reading, not measured.)

**And one thing in the engine makes it worse: the four kinds of model always have an equal say.** The notes choose the models within a kind, but not between the kinds. So after 200 hands with people who don't give up, the invented and the learned players still have half of the say about a raise.

Giving the whole say to the kind that has foretold the players best was tried on 25 December ([say](../say/README.md)): +14.6 ± 7.3 at the amateurs of our own making, but -28.3 ± 9.3 at the invented players, all of it in its big bets, so it stopped. That is the same split as here. It speaks for a change that touches raises only, and only where people sit.

**The idea: two kinds of care.** Less care for calls, folds and checks. For raising more, the old care, or even more of it, **as far as the notes say that people sit there**: the two kinds of model made of people, doubles and amateurs, have foretold somebody who is still in better than the invented and the learned kind. The notes count that already, for the lock at the door (`fits=`). Where the other two explain the table, raising stays as brave as now. The average itself stays as it is.

- **What it could bring,** by these rows, if raising more went back to the old care exactly at the two kinds: about +1.5 at `amateur` and +1.5 at the folk on top of both together (± 0.6 and ± 0.5), nothing lost elsewhere. If the old care came back everywhere: the same there, but -2.5 at `formula` and -1.2 at `learned`. That is why it should ask who sits there. These are the rows that gave the idea, so on fresh ones it will be less.
- **What isn't known:** whether the notes tell the tables apart early enough, and whether raises there want more care than the old one.
- **What it takes to see it:** the two forms differ only at raises. For an error of 0.3 in the mean of `amateur` and the folk that is about 130 evenings of each, with two councils instead of five: about an hour of twelve free machines, and some evenings more to see that nothing is lost at the other two.
- **It also asks less of cheats:** somebody who only pretends to be weak gains when we put more money in with too little.

Program and everything it said: [why.py](more_dice_real/why.py), [why.txt](more_dice_real/why.txt).
