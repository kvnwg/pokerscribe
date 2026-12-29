# Which of the council's moves are worth their price? ($0, on the lab file)

**Status, 29 December 2026, 22:30 UTC: the plan stands, the strikes are being played and no row of them has been read.** Nothing here adopts anything or changes a gate.

**Like you're five.** Our robot plays small tricks on weak players. Every trick has a price tag, because somebody very clever could be sitting there and turn the
trick around. The robot only has a little pocket money for tricks, and at the weak tables it runs out. So we ask: which tricks bring much and cost little? If we
buy only those, the same pocket money goes further.

**The question.** What holds the council back is what its safety costs. As long as the accounts run dry, the win is (gain a hand) / (price a hand) x (what is in the
accounts). So only the ratio counts: what a move wins from weak players for each blind that a cheat wins from it. Is there a way of choosing moves that wins clearly more than
today's best form, `pays=0.06&credit=7.5&bold=0.19:1:agreed`, and is as safe by the same rule?

## The two sides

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

### Added at 22:30 UTC, after the weak side was read and before any row of a strike was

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

`worth-their-price`, 1,320,641 to 1,320,700 (`seeds.json`): acting weak 641; the strikes' deals 642; acting weak for the fresh strikes 643 and their deals 644; the fresh sessions 651 to 655; practice, never counted, 691 to 700; the rest held. The weak players of the replay and of its check are the judge's, on the judge's cards. The folk's sealed seeds and the held-out tables are played by nobody.

## The programs

`run.sh` plays the steps, `paper.py` does the sums. New in `engine/crates/council/examples`, for measuring only: `robbed.rs`, `room --books` (`players/books.rs`), more attackers (`players/attackers.rs`, taken from `../bold/safety`).
**Tried on practice deals** (seeds 1,320,691 and 692, never counted): `robbed` wins the same chips as `strike` on each of 12 deals (72 hands); on 360 hands the three parts add up to +1.02 ± 0.61 and the same deals played gave +0.50 ± 0.63; and the replay with accounts comes to the same 1,467 of 1,467 decisions as the log.
