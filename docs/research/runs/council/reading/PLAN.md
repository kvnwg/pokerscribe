# Reading weak players better: the plan

Written on 25 December 2026, 02:00 UTC, before the first counted figure. $0: one free container.

## What is asked

The council's models tell it what weaker players would do (`engine/crates/council/README.md`). Somebody who has 200 other people of the right maker wins 207 bb/100 more than our file. Our four kinds of model, averaged and without
caution, win 102 (`../room/README.md`). Can we read the players better, and get a part of the 105 between them? **And not by knowing the exam's makers: a gain counts only if it is still there without the related kind of model.**

## First a cheap measure: bits

A model says how likely each move of a player was. The number of bits is minus the logarithm (base 2) of that chance. Fewer bits: better foretold. **Bits lost** are the bits above those of the truth, the player's own strategy.

**How it is taken** (`engine/crates/council/examples/bits.rs`, read by `bits.py` here). The plain file plays sessions of 360 hands with five players of one maker. A council's notes are taken after 0, 10, 30, 100 and 300 hands. Each time they foretell
the **same 60 hands**, the last ones. None of these players change, so that is fair, and all figures are about the same decisions. Every decision of the five counts, also after we have folded, because we see those too.

Only the kind of move is foretold (fold, check, call, raise), not the size of a bet.

**Who foretells:**

| Name | What it is |
| --- | --- |
| the truth | the player itself |
| the right maker | 200 others of the same maker, the 12 that fit the notes best, each weighed by its fit |
| G, T, D, R | each of our four kinds alone: its 12 best, weighed by their fit |
| the average | step 3 of the room: each kind reads the hand by itself, then the plain average of the four |
| the pot | all 48 in one list, weighed by their fit whatever their kind |
| our file | as if the player were one of us |

**Which measure is the right one?** We know the chips of four of these (without any caution, together): truth 259, maker 207, average 102, pot 71. So a good measure puts them in this order. Six measures are tried, in this order of preference:

| | Bits of | Over |
| --- | --- | --- |
| A | the move, by what everybody sees | all decisions |
| B | the move, if one knows the player's cards: what does this player do **with this hand**? | all decisions |
| C | the move and the cards together (A, and how likely the hand really held was) | all decisions |
| D | as B | only against a bet |
| E | as B | only after the flop |
| F | as B, each decision counted by the size of the pot | all decisions |

**A floor.** Some players and some models never do certain things with certain hands. One such move would count for more than all the others together. So with the cards known (B to F) no single move says more than a chance of 0.02 against anybody, which is
the council's own floor, and nobody is called wrong about the cards by more than a factor of 50. (Added at 02:03 UTC, after a trial with the toy file, two sessions a kind, and before any counted figure.)

**The rule:** the first one in this list that puts all four known ones in the order of their chips, at the three kinds together, and none of them wrongly by more than two errors at a single kind. If none does, the closest one is used, and the README says so.
If time allows, the four kinds alone (G, T, D, R) are played for chips too: then there are eight known ones and not four.

**A control** (added at 02:30 UTC, before any counted figure). The average and the pot differ in two things. The pot weighs the kinds by their fit. And it plays on by one plan for all of them, where the average lets each kind pick the plan that is best against
itself. Bits see only the first. So one more arm is played for chips, on the players and cards of the bits' known ones: **the pot's way of playing with the average's belief** (every kind counts the same, `pool=on&deals=4&within=1&between=0`). If it wins about as much as the pot,
then the pot doesn't lose by its belief, and the order of average and pot is no test for a measure of belief. Then this arm takes the average's place in the comparison with the pot.

**How the measure is picked with eight known ones** (written at 03:00 UTC, when the chips of the formula kind were there and the other two kinds' weren't). At the formula kind the control wins as much as the pot, +116 ± 10 and +124 ± 12, and the average +160 ± 12.
So the average's lead there is its way of playing. Eight beliefs are played in one and the same way, by one plan: the truth, the right maker, the pot, the control (which believes what the average believes), and G, T, D and R alone. At each kind of player, every two of
them whose chips differ by more than 2 errors (paired) are a question: does the measure put them in the same order? **The measure with the most right answers over the three kinds is used; between equals the first in the list.** If the control turns out to win
as much more than the pot as the average does, the first rule stands.

"The pot" in the bits is the one that was played: a kind's weight counts only the 12 models asked of it, so early in a session the two big kinds count for little. "A fairer pot" counts all models of a kind.

## The candidates

**Everything a candidate needs to be told is learned on our own practice players, never on the exam's** (`engine/crates/council/src/practice.rs`): fresh ones from our four makers, none of them in the council's library. G and R are drawn anew. T and D are
other people, from the audit's "odd" files, which the library never saw. **At a table of one maker, its own kind of model is taken away** (T and D are related and go together). So the numbers are learned where the right maker is missing, as at a real table.

1. **Softer weights.** Within a kind, a model counts by its fit to the power a. Between the kinds, a kind counts by its fit to the power b. The average is a = 1, b = 0. The pot is a = 1, b = 1. Both are tried from 0 to 1, and also falling with the hands seen.
2. **Fitted models.** Every model asked gets small corrections during the session, by kind of spot, so that it folds, calls and raises as often as this player did. They are pulled back to nothing when there are few hands. How strongly is learned on the practice players.
3. **More kinds of our own**, if 1 and 2 leave much.
4. **A learned reader.** Only an estimate, then the manager decides.

**Two ways to play with a belief** (added at 03:00 UTC, for the same reason). `pool=on`: one list, one plan. `agree=off`: each kind has its own plan, as in the average, and the kinds' figures are averaged, each weighed by its fit to the power b. The candidates
play the second way, beside the average. If there is time, the best one plays the first way too.

**How the numbers are chosen** (added at 03:02 UTC, before any practice figure). At the formula kind D alone loses 142 bb/100 and R alone wins 55, though D's bits are the better ones. So bits are a rough guide, and chips on our own players are cheap: `room` seats
them too. The bits of the practice players pick at most six settings of each candidate. Those play for chips at the practice players, without the related kind and without caution, 40 sessions a maker. The setting with the most chips there is the candidate; if several are
within one error of it, the one with the fewest bits. The two best candidates are looked at once more on the players for checking.

**The settings that play for chips on our own players** (written at 03:20 UTC, before any chips there; the practice bits are in the README). A power of 15 is a number of hands: the power is 15 / (15 + hands seen).

| Softer weights | Within a kind | Between the kinds |
| --- | --- | --- |
| the average | 1 | 0 |
| 1 | 15 | 0 |
| 2 | 15 | 5 |
| 3, fewest bits | 15 | 15 |
| 4 | 0.1 | 0.1 |
| 5 | 15 | 40 |

| Fitted models | Pull before the flop : after it : floor | Within, between |
| --- | --- | --- |
| 1, fewest bits | 1 : 1 : 0.1 | 15, 15 |
| 2 | 1 : 1 : 0.1 | 15, 0 |
| 3 | 1.5 : 1.5 : 0.1 | 15, 15 |
| 4 | 1 : 1 : 0.05 | 15, 15 |
| 5 | 1.2 : 0.6 : 0.1 | 15, 15 |
| 6, no corrections, only the floor | 0.01 : 0.01 : 0.1 | 15, 15 |

Only 64 models of each kind are fitted, the ones most unlike each other. On the same practice sessions that costs 0.003 to 0.004 bits of the 0.14 to 0.15 saved.

**Changed at 03:40 UTC, after the softer weights had played at the first maker (G) and before any chips of a fitted model.** Priced, bb/100 over the plain file: the average +135, setting 1 +118, 2 +83, **3 -85, 4 -58, 5 -151**. So every weight between the kinds
costs chips there, the more the heavier. Nearly all of it is raises of three pots and more, before the flop and after it. Two things follow, both on the practice players only:

- Settings 3, 4 and 5 don't play at T, D and R. They would have to win about 70 more than the average at each of the three to come out ahead.
- The fitted models play with the plain average between the kinds, which is also the way they were nearly as good in bits. **The settings are now:** pull 1 : 1 with a floor of 0.1; 1 : 1 with 0.05; no corrections and only the floor of 0.1; and 1 : 1 with 0.1 with the
weights of setting 2 (15, 5). The first three have weights 1 and 0.

**One more question to our own players** (written at 04:14 UTC; the fitted models had played at G, T and D, not at R). D, the doubles, loses the most chips alone, by raises that are far too big. So the average and the fitted models play once more **without D**, at the two makers where it still sits in
the council: G (then T and R are left) and R (then G and T). Without D is taken only if it wins more than with it by 2.5 errors, the two together. Otherwise all four kinds stay.

**Fixed at 04:28 UTC, by the rule above, before any figure at the exam's tuning players:**

- **Candidate 1, softer weights: 15 within a kind and 5 between them** (`within=15&between=5`). +66 over the plain file at our own players, where the average has +64.
- **Candidate 2, fitted models: pull 1 : 1, floor 0.1, the plain average between the kinds** (`pull=1:1:0.1`). +97 ± 9, that is 33 ± 8.5 more than the average. The floor of 0.05 has +96 and more bits.

Both are read once in bits. For chips the fitted models go first; the softer weights play there only if there is time, because they won nothing at our own players.

**All four kinds stay** (04:35 UTC). Without D the average wins 34 ± 15 more at G and R together, which is 2.3 errors and not 2.5. The fitted models win 22 ± 14 less without D.

**What counts as better in bits:** fewer bits than the average, by the measure chosen above, after 30, 100 and 300 hands taken together, **without the related kind of model**, by 2.5 errors, at the exam's three tuning kinds together, and not clearly worse (2 errors) at any one.
The session is the unit of every error. The candidates' numbers are fixed on the practice players first. The exam's tuning players are then read once for each candidate.

## Then the table

The best one or two play in `room` beside step 3, on the same sessions, players and cards: first without caution, then with today's (one error off, the hedge, the gate, the account).

**A candidate counts if, without the related kind of model, it wins more than step 3 without that kind, by 2.5 errors, the three kinds together, priced.** With caution it is compared with the average with the same caution. Beside it stand the figures with all four
kinds. Whatever is proposed must win again on fresh players and cards.

**The order of the runs** (04:36 UTC, before any of them): without the related kind and without caution; the same with today's caution (`agree=off`), without and with the account (`pays=0.06&credit=7.5`); both again with all four kinds of model; and then the fresh players and
cards, without the related kind, without caution and with the account. The test that decides is the first one, and then its repeat on the fresh ones.

The `gut` kind was used for choosing by the other session. It is read once at the end, when the candidate is fixed, and only as a hint. The fresh kind of another session (`engine/crates/folk`) is never looked at.

## The second round (05:05 UTC)

**The first round's candidate 2 failed.** At the exam's tuning players, without the related kind and without caution, the fitted models (`pull=1:1:0.1`) win 37 ± 7.5 bb/100 **less** than the average: formula -42 ± 12, amateur -87 ± 14, learned +16 ± 13. They had fewer bits, and more chips at our own players.
Its other runs were stopped, except what was there: at the formula kind with the usual caution it wins 9 more than the average (+83 ± 9 against +74 ± 8), with the account 8 more. The two other kinds with caution are played later, for the record only.

**So measure F, in the plain file's sessions, isn't good enough.** What it misses: the council raises far more than the plain file, and people's answers to such raises hardly come up when the plain file plays. New: `bits --play` lets the council itself play the session (the average, without caution,
without the related kind). Read so far, at the amateur kind only: over the decisions while we are still in the hand, the floor of 0.1 makes the fitted models worse than the average (+0.021 ± 0.005 bits), and a floor of 0.01 makes them better (-0.028 ± 0.005). The floor alone, 0.1 without
corrections, had already lost 54 ± 8 bb/100 at our own players.

What is fixed now, before the other six makers are read and before any more chips:

1. **The new measure, P:** bits with the cards known, each decision counted by the pot, only while we are still in the hand, in sessions that the average plays. It is looked at beside the old one and four others on every pair of arm and maker whose chips are known (our four makers and the exam's three).
**It is used only if it puts more of the clear ones on the right side than F does.**
2. **The new settings, at our own players only:** a floor of 0.01, with a pull of 1 : 1 and of 0.5 : 0.5, and 1 : 1 with a floor of 0.03. Chips, 40 sessions a maker, the same cards. The most chips win; within one error, the fewest bits by the measure of point 1.
3. **The new candidate counts only on players nobody has looked at**: tuning seed 1,316,694, sessions 0 to 39, cards 1,317,901 to 1,317,903. The rule is the old one: without the related kind and without caution, 2.5 errors more than the average, the three kinds together. This is the second candidate of
this sort, so one of two tries: if it wins, it must win again on sessions 40 to 79 of the same seeds. With caution and the account it plays beside, on the same sessions.

**Added at 05:25 UTC, before any chips of the second round were read.**

- **A fault in `bits.py` is mended** (README, "A fault in the measure"). All bits are worked out anew. No choice of the first round changes: the same settings have the fewest bits.
- **The new measure P is used.** Of the 15 clear pairs of arm and maker it puts 14 on the right side; F in the same sessions puts 12.
- **The floor pulls two ways in P:** at the makers G, T, D and learned a big floor helps, at R, amateur and formula it hurts. So the floor of 0.05 from the first round, whose chips at our own players are known (+32 ± 9 more than the average), is in the race with the three new ones. That makes four settings: floors of 0.01, 0.03 and
0.05 with a pull of 1 : 1, and 0.01 with 0.5 : 0.5. The floor of 0.1 isn't, because it failed.

**The race at our own players, read at 05:47 UTC.** Over the plain file, without the related kind and without caution, 40 sessions a maker: floor 0.01 +113 ± 9, floor 0.03 +111 ± 9, floor 0.05 +96 ± 10, pull 0.5 with floor 0.01 +93 ± 8, the average +64 ± 8. The first two are within one error, so the fewer bits by P decide, and
P of the floor of 0.03 is measured now (`played3`, the four makers together). A program picks and starts the fresh players at once, so nobody reads in between.

**The pick was the floor of 0.03** (`pull=1:1:0.03`), by P: 0.393 bits against 0.420 with 0.01. **At the fresh players it wins, read at 06:05 UTC:** +19.8 ± 6.5 more than the average, 3.0 errors, without the related kind and without caution (formula +5 ± 11, amateur +27 ± 13, learned +28 ± 9).

**The repeat** (written at 06:07 UTC, before it plays): sessions 40 to **119** of the same seeds, 80 a kind and not 40. The lead is smaller than at our own players, and 40 sessions would miss a true lead of 20 nearly every other time. Read once, when all have played. It asks for 2.5 errors by itself, the first 40 sessions not
counted. With the account beside it, in the same sessions, for the record.

**The repeat failed, read at 06:33 UTC:** without caution and without the related kind +7.5 ± 5.3 more than the average on 80 new sessions a kind, 1.4 errors (formula +22 ± 11, amateur -4 ± 10, learned +5 ± 7). In chips it is +18.2 ± 6.6, but the priced figure is the one that counts. **So by the rule of this plan the fitted
models aren't shown to win more without caution.**

**One question more, with caution** (written at 06:33 UTC, before any of it plays). On sessions 0 to 39 the fitted models with today's caution (`agree=off`, one error off, the hedge and the gate) were 15.3 ± 3.8 ahead of the average with the same caution, and with the account 5.9 ± 3.2. A version would be fielded with caution, so this is the comparison
that matters in the end, but it wasn't the one that decides here, and it was picked after it was seen. So it gets a test of its own: **sessions 120 to 199** of the same seeds, which nobody has looked at, 80 a kind, without the related kind. Two figures, each asked for 2.5 errors by itself, priced, the three kinds together: with the usual caution,
and with the account. No other sessions are added afterwards, whatever comes out. If the first wins, the README says "with caution, shown once and repeated; without caution, not"; if it doesn't, the fitted models are a hint and nothing more.

This takes the place of the account's runs on sessions 40 to 119.

**Seen afterwards, and predicted for the new sessions** (06:36 UTC, sessions 120 to 199 are playing and unread). The lead without caution by hands of the session, the three kinds together: hands 1 to 30 -2 ± 23 and -23 ± 17, hands 31 to 100 -11 ± 14 and -5 ± 11, **hands 101 to 300 +34 ± 8 and +17 ± 6** (sessions 0 to 39,
and 40 to 119). So the corrections may only help once there are enough hands, and hurt before. That was found by looking, so it counts for nothing yet. The prediction: in the new sessions with the usual caution the lead in hands 101 to 300 is above zero by 2.5 errors. It is a third figure and decides nothing about the
candidate as it stands. If it comes true, a version that starts to fit after 100 hands is worth a test of its own.

**Read at 07:05 UTC, sessions 120 to 199, 80 a kind, without the related kind. Both figures pass.**

| Priced, bb/100: the fitted models over the average | Formula | Amateur | Learned | Together | Errors |
| --- | --- | --- | --- | --- | --- |
| **The usual caution** | +23.9 ± 6.5 | +3.5 ± 5.0 | +8.0 ± 3.4 | **+11.8 ± 3.0** | 3.9 |
| **With the account** | +17.1 ± 5.7 | +1.0 ± 4.1 | +5.1 ± 2.5 | **+7.7 ± 2.5** | 3.0 |
| The prediction: the usual caution, hands 101 to 300 | +33.2 ± 7.9 | +4.9 ± 6.1 | +9.2 ± 5.1 | **+15.7 ± 3.7** | 4.2 |

**So with caution the lead is shown and repeated, without caution it isn't.** The prediction came true too. But a version that starts to fit later isn't needed: with caution the first 100 hands lose nothing (-0.3 ± 6.0 in hands 1 to 30, +5.7 ± 5.8 in 31 to 100).

**Read at 07:52 UTC, for the record: with all four kinds of model the lead is gone.** Sessions 0 to 39, the fitted models over the average: no caution +5.2 ± 7.1, the usual caution +0.9 ± 4.0, with the account +3.7 ± 3.0. Bits in sessions that the average plays (`final-bits.txt`), measure P: 0.041 ± 0.014 fewer without the related
kind, 0.005 ± 0.005 fewer with all four. So the corrections do a part of what a kind does that knows the maker, and add next to nothing where there is one.

**One reading at the blind kind, `gut`** (07:07 UTC, before it plays). The candidate is fixed: `pull=1:1:0.03`, all four kinds of model, beside the average, with the usual caution and with the account. 80 sessions, the players and cards of the other session (1,316,655 and 1,317,735). `gut` has been used up for choosing, by the other session, not
by this one. So it is a hint, whatever comes out, and nothing is changed after it.

**Read at 08:13 UTC, the last reading:** the fitted models over the average +0.9 ± 8.3 with the usual caution and +14.2 ± 7.4 with the account, priced, 80 sessions. Not clear either way. The average itself comes out as in the other session (+93 ± 7 and +62 ± 7).

## Seeds

| What | Players | Cards |
| --- | --- | --- |
| Trials, never counted, and the look at sessions the council plays | 1,316,605 and 1,317,881 | 1,317,881 |
| Bits of the known ones: the room's own players | 1,316,608 | 1,317,882 |
| Bits of the candidates | 1,316,693 | 1,317,883 |
| Practice players, for learning | 1,317,891 | 1,317,892 |
| Practice players, for checking what was learned | 1,317,893 | 1,317,894 |
| Chips at the practice players, for learning | 1,317,891 | 1,317,904 (G), 905 (T), 906 (D), 907 (R) |
| Chips at the practice players, for checking | 1,317,893 | 1,317,908 (G), 909 (T), 910 (D), 911 (R) |
| Chips, beside step 3 | 1,316,608 | the room's 1,317,731, 1,317,732, 1,317,733 |
| Chips, fresh players and cards (sessions 0 to 39 the test, 40 to 119 the repeat, 120 to 199 the question with caution) | 1,316,694 | 1,317,901 (formula), 1,317,902 (amateur), 1,317,903 (learned) |
| Second round: bits in sessions the council plays | 1,317,891 and 1,316,608 again | 1,317,881 |

40 sessions a kind. The others are held for follow-ups. The 200 others of the right maker are the room's (1,317,723). The lab file is made as in the room's plan: 60 card groups, 128 hands a deal, 30 million rounds, training 1,317,721. Four threads don't
train the same file twice, so it isn't theirs to the last digit.
