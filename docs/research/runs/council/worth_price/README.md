# Which of the council's moves are worth their price? ($0, on the lab file)

**Answer, 29 December 2026, 23:21 UTC: no. No way of choosing moves passes the stop rule, so nothing is played on fresh cards.** The forms that the paper picks are 11.7 ± 1.1 bb/100 behind today's best form
(`pays=0.06&credit=7.5&bold=0.19:1:agreed`) in frame A, 12.8 ± 1.1 behind in B and 0.2 ± 0.1 behind in C. They had to be 4 ahead with two errors to spare. The best of all 1,728, picked with every table and every strike in view, is only 1.0 ± 0.2 ahead.
Nothing here adopts anything or changes a gate.

**Like you're five.** Our robot plays small tricks on weak players. Every trick has a price tag, because somebody very clever could be sitting there and turn the
trick around. We looked for tricks that bring much and cost little. We found some that cost nothing, but they bring little too. The tricks that bring the most are the same ones that cost the most. And at
some of the tables the robot's purse is full anyway, so cheaper tricks don't help there.

## What stood in the way

1. **The accounts aren't dry everywhere.** Of the hands against players it is sure of, the council can pay for the braver way in 84, 93 and 51 of 100 at G, R and amateur, and in 48, 44, 31 and 21 at T, formula, learned and D. Where the purse is full, a form
   that gives up a third of the gain loses that third, however cheap it is. Even if **all** of `agreed`'s moves cost 0.07 in place of 0.19, the mean would grow by only 5.6 ± 0.5.
2. **What earns is what costs.** Extra value bets and other sizes are 30 of `agreed`'s 49 bb/100, and 54 of the 81 that the worst cheat takes.
3. **The moves that a cheat never takes anything from are few.** Folds and checks win 14 bb/100 and cost nothing one can see. But the careful way at 0.06 has more than half of the folds' gain already.
4. **What a move loses among copies says little about what a cheat makes of it.** 46 of the worst cheat's 81 come from moves that lose nothing among copies. So a bigger hedge takes gain away faster than price.
5. **It isn't the error in the prices.** If the strikes had no error at all, the best form would be 2.5 ± 0.3 ahead, and even that is flattered by the choice.

## The two sides

What `agreed`'s moves win at the seven weak tables without a price (560 sessions), and what two cheats win from the same kind of move at five open councils (7,680 hands each), in bb/100. All four strikes, with the average and the careful way too: `results/sides.txt`.

| Moves of `agreed` | Win from weak players | `trap6` after `small:1` (the worst) | `fcpa6` after `small:1` | Won for each blind the worst cheat wins |
| --- | --- | --- | --- | --- |
| **All** | **+49.4 ± 1.8** | **+80.6 ± 11.7** | +48.3 ± 10.7 | 0.6 |
| A fold more | +11.5 ± 0.7 | -3.8 ± 6.1 | -1.5 ± 5.2 | costs nothing one can see |
| A check or call where the file bets | +2.4 ± 0.2 | -7.2 ± 2.9 | -0.6 ± 1.9 | costs nothing one can see |
| Extra value bet | +19.6 ± 1.2 | +32.8 ± 8.8 | +12.2 ± 6.3 | 0.6 |
| Another size | +10.5 ± 0.8 | +21.5 ± 6.2 | +17.3 ± 4.0 | 0.5 |
| **A call where the file folds** | +3.3 ± 0.5 | +22.3 ± 5.0 | +18.7 ± 5.7 | **0.15** |
| **Extra bluff** | +2.0 ± 0.2 | +15.1 ± 3.5 | +2.1 ± 0.7 | **0.13** |
| Before the flop | +6.6 ± 0.4 | +4.8 ± 2.7 | +5.2 ± 2.7 | 1.4 |
| Flop | +12.7 ± 0.9 | +25.7 ± 5.8 | +39.0 ± 9.1 | 0.5 |
| Turn | +12.0 ± 0.9 | +22.5 ± 5.5 | +1.4 ± 4.6 | 0.5 |
| River | +18.1 ± 1.0 | +27.6 ± 9.0 | +2.7 ± 2.9 | 0.7 |
| Pots up to 5 blinds | +6.7 ± 0.7 | +11.0 ± 2.6 | +9.2 ± 2.4 | 0.6 |
| 5 to 10 | +7.9 ± 0.6 | +31.9 ± 7.7 | +11.2 ± 3.5 | 0.25 |
| 10 to 20 | +8.5 ± 0.6 | +10.2 ± 5.8 | +6.5 ± 4.1 | 0.8 |
| 20 to 40 | +8.7 ± 0.6 | +3.0 ± 4.6 | -1.0 ± 4.2 | can't be told |
| Over 40 | +17.5 ± 1.0 | +24.4 ± 7.8 | +22.5 ± 8.5 | 0.7 |
| Loses nothing among copies | +31.5 ± 1.3 | +46.3 ± 9.3 | +36.3 ± 8.2 | 0.7 |
| Loses up to 1 blind there | +2.6 | +9.8 | +3.4 | 0.3 |
| Loses 1 to 4 | +5.8 | +10.3 | +0.7 | 0.6 |
| Loses over 4 | +9.5 ± 0.8 | +14.2 ± 5.8 | +7.8 ± 3.9 | 0.7 |

**The log may be used.** The parts add up to what the same deals gave: they differ by +0.15 ± 0.16, 0.00 ± 0.17, +0.07 ± 0.15 and +0.03 ± 0.13 blinds a hand (`trap6` after `small:1`, `trap6` and `trap-half` after `gives:6`, `fcpa6` after `small:1`; `results/check.txt`).
Of `trap6`'s +0.87 ± 0.16 after `small:1`, the council's moves are 0.81, what the moves tell besides is 0.21, and the cheat's own waiting costs them 0.15.

## On paper

| Form | Price | No price | Win at its price | Less today's best form |
| --- | --- | --- | --- | --- |
| Today's best form, `agreed` at 0.19 | 0.19 | +49.4 | +34.5 | |
| `agreed` at the price that this paper gives it | 0.24 | +49.4 | +32.7 | -1.8 ± 0.3 |
| The careful way alone | 0.06 | +21.2 | +18.4 | -16.1 ± 1.3 |
| **A: the forms chosen without the table** | 0.07 to 0.30 | | +22.8 | **-11.7 ± 1.1**, at G -73 |
| **B: alone** | 0.07 to 0.30 | | +21.7 | **-12.8 ± 1.1**, at G -73 |
| **C: under `agreed`** | 0.06 to 0.09 | | +34.3 | **-0.2 ± 0.1** |
| The best of A with everything in view: `agreed` with extra calls only where all kinds agree | 0.21 | +49.0 | +33.6 | -0.9 ± 0.3 |
| The best of C with everything in view: folds, checks and calls by the average in pots up to 40, and `agreed` above it | 0.05 | +25.9 | +35.5 | +1.0 ± 0.2 |

- **The knobs from `agreed`, one at a time (frame A):** hedge 0.4 to 0.8: -2.9 to -8.8. Pots up to 40, 20, 10: -4.1, -7.2, -10.0. Only from the flop on, only turn and river, not on the river: -3.0, -6.0, -7.6. Extra calls only where all kinds agree: -0.9. All behind. `agreed` itself is 1.8 behind at the price it gets here, so the last one is a little better than that, by 0.9 ± 0.3.
- **A and B are far behind mainly at G,** the one table where `agreed` wins four times as much as at the others on average. Without G in view, the paper picks a cheap form of folds and checks and gives that up. The other six tables are 1.4 behind in A.
- **The accounts on paper beside today's best form really played** on the same cards, 40 sessions each: formula +28.0 on paper and +26.8 played (+1.2 ± 3.9), amateur +8.9 and +3.7 (+5.2 ± 5.0). Within two errors, but the errors are wide.

## Worth knowing

- **The price of `agreed` comes out higher here than 0.19:** 0.24 from the log, and 0.22 by the old sum from the same strikes as they were played. For the average it is 0.32 (was 0.24), for the careful way 0.08 (was 0.06). One lab file, new notes, `trap6` still the worst cheat. At an honest 0.24 today's best form wins 1.8 less.
- **After the fact, not a test: the same win for less.** `agreed` with no extra bluff at all and extra calls only where all kinds agree costs 0.18 and wins as much as today's best form (-0.3 ± 0.3). If the prices above hold up elsewhere, that form stays under 0.19 where `agreed` doesn't. In the engine that would be `bluffs=off` and a new word for the calls. Nobody has struck it on fresh cards.
- **Today's careful way pays nearly its whole price for extra bluffs.** Without them the three cheats that wait win about nothing from it (-0.02, 0.01 and 0.00, each ± 0.08) where they won 0.14 to 0.19 a hand; `fcpa6` wins 0.09 instead of 0.11. It wins 2.1 of its 21.2 bb/100 with them. After the fact too.
- **729 more forms, after the fact** (each kind of move by the average, where all agree, or never; `results/after.txt`): the best is +1.1 ± 0.3 with everything in view and -0.1 ± 0.2 chosen without the table.

**What it doesn't say.** All of this is one lab file with 60 card groups, five frozen councils, and moves counted at the places where `agreed` came to. The cheats' play was fixed to `agreed`: against another form they would play a little otherwise, and win more than the paper says.

---

*From here on: the plan as it was written before the strikes.*

**The question.** What holds the council back is what its safety costs. As long as the accounts run dry, the win is (gain a hand) / (price a hand) x (what is in the
accounts). So only the ratio counts: what a move wins from weak players for each blind that a cheat wins from it. Is there a way of choosing moves that wins clearly more than
today's best form, `pays=0.06&credit=7.5&bold=0.19:1:agreed`, and is as safe by the same rule?

## How the two sides are measured

**The weak side is there already:** the log of the judge (`../judge/`), 80 sessions of 300 hands at each of seven tables (our own practice players G, T, D and R, and the exam's formula, amateur,
learned), every candidate move at every open decision with what it wins from the very players. It was played without a price. So the same sessions are
played once more with accounts that are only written down (`room --books`), and the paper then keeps them at any price: who gave how much, how many councils may share it, of whom the council is sure.

**The cheat's side** (`robbed`): five open `agreed` councils with notes that stand still, and a cheat who knows everything but the cards. The cheat's play is held fixed and what they win more than from
five plain files is taken apart, decision by decision. At each one the hand is played on by plain files, whom the cheat takes for plain files, once from the move that was made and once from the move that plain files
would have made. Summed over the hand that is on average all that they win more. It has three parts:

- **moves:** the council plays another move than our file. Every candidate gets its worth, not only the one that was played, so any rule can be counted.
- **told:** the council plays our file's move, but the cheat learns something else from it.
- **own:** the cheat plays otherwise than against plain files, for instance waits.

**The check before it is used:** moves, told and own together against (won from the councils less won from plain files on the same deals), strike by strike. They must agree within two errors of the difference.
If they don't, the log isn't used.

| Strike | Notes from acting as | Size |
| --- | --- | --- |
| `trap6` | `small:1` | 16 sessions of notes, 80 deals from all six seats each, 7,680 hands |
| `trap6` | `gives:6` | the same |
| `trap-half` | `gives:6` | the same |
| `fcpa6` | `small:1` | the same |

At five plain files `trap6`, `trap-half` and `fcpa6` play the same deals. Each candidate is played on 8 times (in the practice run the luck of 16 play-outs was 5% of the variance of a sum, the rest is the deals).

**The two tables:** gain a hand at each weak table and worth to each cheat, by kind of move, street, size of the pot, and what the move loses among copies. Each with its error.

## On paper: the rules, written down before the cheat's side is looked at

Every form keeps today's frame: `pays=0.06&credit=7.5`, and a braver way at its own price once the account covers that price and one blind more. Only the braver way is chosen here. **A move goes by the
average of the kinds if it fits the four knobs. Every other move needs all kinds to agree, as in today's careful way,** so a form never knows less than today's council.

| Knob | Values |
| --- | --- |
| **Hedge**: the part of a move's worth that counts among copies of our file | 0.3 (today), 0.4, 0.5, 0.6, 0.67, 0.8 |
| **Pot**: only in pots up to | 10, 20, 40 blinds, any |
| **Kinds of moves** that go by the average | all; all but extra bluffs (that is `agreed`); all but bluffs and calls; all but extra bets; only folds and checks; only folds |
| **Streets** on which moves go by the average | all; from the flop on; turn and river; before the river |

576 forms; `agreed` is one of them. (The hedge as a weight on the copies beside the least of the kinds is 0.43 to 4, so the span named in the task, 0.3 to 2, is in it.)

### Added at 22:20 UTC, after the weak side was read and before any row of a strike was

**The accounts are only dry at some tables.** With today's best form a player whom the council is sure of can pay for the braver way in 84, 48, 21, 93, 44, 51 and 31 of 100 hands (G, T, D, R, formula, amateur, learned). So a lower price
can't do as much as the ratio promises. If **all** of `agreed`'s moves cost less, and nothing else changed, the mean of the seven tables would grow by

| Price of `agreed` | 0.07 | 0.10 | 0.13 | 0.16 | 0.19 | 0.24 | nothing |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Behind today's floor of one blind (frame A) | +5.6 ± 0.5 | +3.6 ± 0.4 | +2.3 ± 0.3 | +0.9 ± 0.2 | 0 | -1.8 ± 0.3 | +14.9 ± 0.7 |
| Alone, without a floor (frame B) | +7.1 ± 0.5 | +4.6 ± 0.5 | +2.6 ± 0.4 | +0.7 ± 0.3 | -0.5 ± 0.3 | -2.5 ± 0.4 | +14.9 ± 0.7 |

That is the most that any form can win which leaves some of these moves out. A form that gives up a third of the gain loses it in full where the accounts are full. So the same 576 forms are also tried in two other frames, each with its own choice without the table:

- **A, as above:** the careful way at 0.06, and the form behind the floor.
- **B, alone:** the form is the only way, at its price: `pays=P&credit=7.5`. Its price may be as low as 0.01.
- **C, in between:** the form takes the careful way's place at its price, and `agreed` stays above it at 0.19 for full accounts. Forms that would cost 0.19 or more don't stand here.

The stop rule is the same for each, and the best of the three counts. Three looks instead of one make luck a little likelier. The bar of 4 bb/100 with two errors on top leaves room for that, and nothing is adopted on paper.

**What a move is:** a *fold* more; a *check* or call where the file bets; a *call* where the file folds; an extra *bluff* (a bet or raise where the file does neither, with a hand that beats fewer than 60 of 100); an extra *value* bet (the same with a better
hand); another *size*.

**The price of a form,** by the old rule: for each of the four strikes, what the form's moves bring this cheat a hand, plus told and own in the measure in which the form changes as many moves as `agreed` does, divided by the share of councils that are open, plus how far the attacker is
behind the better one of `trap6` and `fcpa6` at plain files. The worst strike and two errors, divided by five, rounded up to a cent, and at least 0.07 (a braver way must cost more than the usual one).

**The win of a form:** its moves' true worth at the seven tables with accounts kept hand by hand at that price. Both halves of the log (played by the average and by "all agree") count alike.

**So that luck isn't taken for a good form:** the form for each table is chosen on the other six tables, with the prices from one half of the notes (slots 0 to 7 or 8 to 15), and is then paid for at the price from the other half. Both ways round, averaged.

**The check of the paper:** today's best form is really played with its accounts on the same cards at formula and amateur. The paper must give its win within two errors.

## The stop rule

A form goes on only if it is ahead of `bold=0.19:1:agreed` **by 4 bb/100 with two errors to spare** (the difference less two errors is 4 or more) in the mean of the seven tables, and at no table more than 2 behind. It must also be ahead by as much of `agreed` at the price that this very paper gives it, if that is lower than 0.19: otherwise the win would only be another way of measuring the price.
If no form is: that is the answer, with what stood in the way.

## If one is: played on fresh cards, at most two forms

1. **Does the price hold?** Five open councils of the form, 16 sessions of notes, 100 deals from six seats each: `trap6`, `trap-half` and `fcpa6` after both ways of acting weak, and a cheat who aims at exactly the moves that the form still makes. The price is worked out again by the old rule from these strikes alone. The dearer one of the two prices counts from then on.
2. **Does it win?** 100 fresh sessions of 300 hands at each of formula, amateur, learned, gut and the open people of folk, on the same cards as today's best form. **Passed** if it is ahead by 2.5 errors in the mean of the five, by at least 4 bb/100, and nowhere behind by more than two errors.

## What may hide something

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| A form's moves are counted at the places where `agreed` came to | A form that bluffs less comes to other places later in the hand | The fresh strikes and sessions |
| What a move tells the cheat is taken from `agreed`'s own chances | Another form would tell something else, for better or worse | The fresh strikes |
| The cheat's play is fixed to a form that isn't the one they meet | They would do better with the right one in their head | The fresh strikes, where they know the form |
| A class that looks free may only be rare among 30,000 hands | A hole that nobody saw | Its error stands beside it, and two errors are in every price |
| Accounts on paper are fed by the gifts of sessions played without a price | Weak players may give a little more or less | The check of the paper, then the fresh sessions |
| A lab file with 60 card groups | The real file's figures differ | The manager repeats what counts there |

## Seeds

`worth-their-price`, 1,320,641 to 1,320,700 (`seeds.json`): acting weak 641; the strikes' deals 642; acting weak for the fresh strikes 643 and their deals 644; the fresh sessions 651 to 655 (643 to 655 weren't needed here: no form got that far; `which.sh` takes 644 and 651 to 655 for the real file's logs, `ALONE.md`; 656 to 659 are for `../rest/README.md`); practice, never counted, 691 to 700; the rest held. The weak players of the replay and of its check are the judge's, on the judge's cards. The folk's sealed seeds and the held-out tables are played by nobody.

## The programs

`run.sh` plays the steps, `paper.py` does the sums. New in `engine/crates/council/examples`, for measuring only: `robbed.rs`, `room --books` (`players/books.rs`), more attackers (`players/attackers.rs`, taken from `../bold/safety`).
**Tried on practice deals** (seeds 1,320,691 and 692, never counted): `robbed` wins the same chips as `strike` on each of 12 deals (72 hands); on 360 hands the three parts add up to +1.02 ± 0.61 and the same deals played gave +0.50 ± 0.63; and the replay with accounts comes to the same 1,467 of 1,467 decisions as the log.
