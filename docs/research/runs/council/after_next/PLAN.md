# The council's version after the next one: two candidates, tested once

Begun on 25 December 2026, 12:15 UTC. **Everything on this page was fixed before the first counted hand** (the commit's time says so), but for the order of the runs ("The order" below), changed at 15:46 UTC before anything was read. $0, offline, four cores. It adopts nothing.

**When X1's answer comes (25 December, UTC): its price at about 16:55, its lead over V1b (point 2 of the rule) at about 18:30, against V1 and V0 (point 3) at about 19:50.** Then its trick on paper if it passes, and X2.

**The question, in one sentence:** is the next council (V1b) worth more with single real people as a fifth kind of model, and more still if its models are fitted to each player during a session?

## The councils

All have `salt=1&home=seat&credit=7.5`.

| | What it is | Words | Price |
| --- | --- | --- | --- |
| V0 | Today's safer council | | 0.06 |
| V1 | The average of the four kinds of model, no extra bluffs | `agree=off&bluffs=off` | 0.15 (`../room_safety/`) |
| V1b | The same, but it adds a bluff where every kind sees the gain | `agree=off&bluffs=agree` | its own, step 1 |
| **X1** | V1b with a fifth kind: 200 single real people from other sites (letter P, `../people/`) | V1b's and `kinds=GTDRP` | its own, step 1 |
| **X2** | X1, and the models are corrected for each player by what the player does (`../room/`) | X1's and `pull=1:1:0.03` | its own, step 1 |

**X1 and X2 are the candidates, and there are no others.** V0, V1 and V1b play beside them on the same cards.

**What had to be built for X2:** until now a single person couldn't be fitted. It can now: the correction works on the person's own chances, with the player's moods in them, and the sizes of the raises stay the person's (`engine/crates/council/src/models.rs`, with a test). X2 has no agent's name yet, because `pull=` is only for programs that measure. If it goes on, a name has to be allowed first.

**Every older council plays as before.** The frozen one, the safer one, the plain average and two more came out the same in the program from before all this work and in the one used here: 192 of 192 rows (8 sessions of 300 hands at formula, amateur, learned and strong players, the older lab file, seed 1,316,601).

## The file

A new lab file of the bigger tree, as our best bot's: `six-mwi`, limps merged, 60 card groups, 128 hands a deal, 30.76 million rounds, seed 1,318,461 (`../../trainer_hands/programs/hands_lab.rs`). The prices 0.06 and 0.15 come from another file of the same recipe.

## Step 1: each candidate's own price

As in `../room_safety/soft.sh`: somebody acts weak in the cheapest way (`small:1`) until three of five councils are open. With the notes of that moment five councils meet `fcpa6` and `trap6`, 300 deals a session from all six seats. V1b, X1 and X2 each write their own notes, because each reads players with other models. The slots' deals are the same for all three.

- **The price:** the loss a hand to the worse attacker plus two errors, divided by five, rounded up to the next 0.01.
- **Sessions:** 16, as in the rented job for V1b. On practice cards one session of all three candidates takes 10.5 minutes, so 16 take under 3 hours.
- **The best trick on paper** at that price, as there: 4,000 sessions of what acting weak costs, 60 of what the accounts hold after each of four cheap ways, 400 of somebody who calls everything. **A candidate whose highest upper 95% bound is +5 bb/100 or more is out,** whatever it wins.
- **The trick is played after the tables, and only for a candidate that passes point 2 below** (my change of the order, 25 December, 14:22 UTC). The bar is fixed here, so the order can't bend it, and it saves about an hour a council if a candidate falls at the tables. V1b's own trick is read by the rented job on the real file.

## Step 2: fresh weak tables at those prices

| Place | Players | Left out of every council | Sessions of 300 hands |
| --- | --- | --- | --- |
| **The folk**, single real people | its tuning seed 1,317,852 | nothing | 200 |
| Formula | 1,316,667 | G | 120 |
| Amateur | 1,316,667 | R | 120 |
| Learned | 1,316,667 | T, D and P | 120 |
| `gut`, the blind kind | 1,316,667 | nothing | 120 |

**Why these sizes.** The errors of "with P less without P" at 80 sessions are known from `../people/`: 3.2 at the folk, 4.0 formula, 3.0 amateur, 6.2 `gut`, and none at the learned players, where P is left out. With the sizes above the figure that chooses has an error of about 1.3 bb/100. **A true lead of +5 is then seen with a chance of about 0.9**, one of +4 with 0.7, one of +3 with 0.4. With 80 sessions everywhere it would be 0.56.

**The rule** (the manager's, written before the runs):

1. **The figure that chooses** is half the folk, half the plain mean of the four other places. Priced: every changed move is played out 60 times against the very players.
2. **A candidate goes on only if** this figure is ahead of V1b's by 2.5 errors, and it is behind V1b by 2.5 errors at none of the five places.
3. **One condition more, added by me on 25 December, 14:22 UTC, before the first counted hand:** the figure must also not be below V1's or V0's. V1b may add bluffs, so its price may come out higher than V1's 0.15. A candidate that only beats a V1b weakened by its price would be no step forward.
4. **X2 goes on only if** it is also ahead of X1 by one error or more. Else X1 does, if it may. The same if X2 falls at the trick.
5. **If neither goes on, that is the answer.** No third form is tried on these cards.

Everything is read once, when all of it has played: `python3 read.py chips OUT`. The program says the rule's answer by itself.

## The order: X1 first

Changed on 25 December, 15:46 UTC, because the next version waits for X1's answer. Six of the 16 sessions of strikes were played then, nothing was read, and no table had been played. **Councils, prices, cards, sizes and the rule stay as they are.** Only the order changes:

1. The strikes of V1b and X1, and their prices.
2. The tables of V1b and X1. **Point 2 is read then, for X1 alone.**
3. The tables of V0 and V1 on the same cards. Point 3 is read.
4. X1's trick on paper, if it has passed.
5. X2: its strikes, its price, its tables on the same cards, and point 4.

**Changed again at 18:02 UTC, after point 2 was read for X1:** X1 fell there, so V1 and V0 can't change its answer any more. X2 plays before them, because its answer is the open one. X2's words, sizes and rule stay as they are.

- **Each group plays in a run of its own.** The cards, the dice and the plain file are the same in every run. On the practice cards all five versions came out the same to the last digit in three runs as in one, at all five places, and `read.py` stops if the plain file ever plays a session in two ways.
- **X1's answer can't change X2's test.** X2's words, sizes and rule are above, and its price comes from its own strikes.

## What these tables can't say

- **The folk's tuning tables are kind to P.** Its players come from the same sort of network as P's people, taught on other sites. In `../people/` the fifth kind won +2.6 ± 3.2 there and +7.5 ± 2.1 at the other four places. The honest test is the folk's sealed people, and **they stay shut** until the manager says so.
- **At the learned players X1 is V1b with another price.** Only X2 can win something there.
- **The prices are noisy.** Sixteen sessions leave an error of about 0.015 on a price, and 0.01 more costs about 0.8 bb/100 at the folk (`../people/`: 12 to 16 for 0.18). So a price that is unlucky by 0.015 costs a candidate about 1.2. That is part of the test, because the version that sits down has its own price too.
- **One lab file.** Our real file is about ten times as big, and a version that goes on is priced there again.

## Trade-offs

Nothing here trains, adopts or changes an agent. The lab file has 60 card groups where the real one has 200. All five councils play on it, so it shifts all of them alike. That can't hide a loss from a gate, because a version that goes on is measured on the real file before anybody sits down with it.

## Step 3: speed

Seconds a decision by street: the middle one, 95%, the slowest. One thread, nothing beside it, on the practice cards. It decides nothing.

## The hours

Measured on the practice cards with the same programs on four cores (seed 1,318,480, 13:39 to 14:21 UTC). They gave times and showed that the programs work. None of their figures is counted.

| | Practice | The counted run | Hours |
| --- | --- | --- | --- |
| Acting weak, and the plain files | 8 sessions in 40 to 60 s | 40 sessions a council, 12,000 deals | 0.3 |
| Strikes | 10.5 minutes a session for all three | 16 sessions | 2.8 |
| The folk | 4 sessions in 133 s | 200 sessions | 1.9 |
| The four other places | 4 sessions of each in 234 s | 120 sessions of each | 2.0 |
| The trick, for a candidate that needs it | | 4,000 sessions of its cost once, then 60 and 400 | 1, and 1 a candidate |
| Speed | | | 0.2 |
| **Together** | | | **7 without a trick, 9 to 10 with** |

In three groups the tables take about as long: 48 + 34 + 47 s for the folk's four practice sessions, 133 s in one run.

## Seeds

`council-after-next` in `../../../seeds.json`, 1,318,461 to 1,318,520: a new lab file's training 1,318,461; acting weak 1,318,462; its attackers' deals 1,318,463; what acting weak costs 1,318,464; who calls everything 1,318,465; the accounts after acting weak 1,318,466; cards at the weak tables 1,318,471 (formula), 1,318,472 (amateur),
1,318,473 (learned), 1,318,474 (`gut`) and 1,318,475 (the folk's tuning people); practice and speed, never counted, 1,318,480. The manager's look at what the exam would see uses 1,318,511 to 1,318,514 of this block (`../next_version/EXAM_KINDS_2.md`, other tables, another file). The rest is held. Players: 1,316,667 of the exam's tuning range, 1,316,610 for practice, 1,316,627 for who acts weak; the folk's tables 1,317,852, for practice 1,317,845. **The folk's sealed people (1,317,861 to 1,317,880) stay shut.**

## The programs

`run.sh` plays everything (`strikes`, `paper`, `tables`, `speed`), for the versions in `WHO`, and `read.py` reads it. The same command goes on after a stop.
