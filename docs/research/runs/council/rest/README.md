# Where the rest lies: what stands between our council and somebody who knows the weak players' ways ($0, lab file)

**Status, 30 December 2026, 04:50 UTC: the first word, from 32 sessions a table.** The plan below stood here before the first counted hand. The answer comes by 09:00 UTC. Nothing here adopts anything.

**First word: the rest lies in what our kinds of model can't say at all.** That step is worth +141.9 ± 12.2 bb/100 of the way from A (+40) to the truth (+246). Our caution is second with +50.7 ± 7.4, 91 ± 14 behind.

| Step (lab file, 32 sessions a table) | Mean of the exam's three | `formula` | `amateur` | `learned` | `folk`, beside |
| --- | ---: | ---: | ---: | ---: | ---: |
| What we have, A (`lent`) | +40.3 ± 3.7 | +66 ± 7 | +10 ± 6 | +46 ± 6 | +30 ± 8 |
| Waiting and paying | +14.0 ± 4.2 | +3 ± 7 | +17 ± 8 | +22 ± 7 | +3 ± 7 |
| Caution about the moves | +50.7 ± 7.4 | +96 ± 15 | +22 ± 13 | +34 ± 10 | **-29 ± 13** |
| The average over the kinds | -7.2 ± 9.8 | -16 ± 20 | +10 ± 18 | -17 ± 11 | -44 ± 18 |
| Learning in one evening | +6.6 ± 10.1 | +15 ± 21 | -2 ± 17 | +7 ± 13 | +16 ± 16 |
| **What our kinds can't say** | **+141.9 ± 12.2** | +285 ± 26 | +119 ± 20 | +22 ± 15 | +57 ± 18 |
| The truth, all steps together | +246.3 ± 9.9 | +449 ± 23 | +177 ± 14 | +113 ± 12 | +33 ± 14 |

- **Knowing which kind is right brings nothing** (-7 ± 10), and neither does watching the same five for 2,000 hands (+7 ± 10, all four kinds together +12 ± 8). Our models aren't short of hands, they are short of words: they can't take the shape these players have.
- **Most of the big step is the sort of people, not the person.** 200 other people by the right maker win +115 ± 11 more than our best kind, the very person another +34 ± 10.
- **Caution is dear at the exam's three and right at the folk,** where playing without it costs 29 ± 13. With the true players as the model it costs 102 ± 9.
- B (`trim`) stands at +31.7 ± 3.7, A 8.6 ± 3.4 ahead: both fit what was known.
- The check by chips: rung 3 +98 ± 9 beside +105 priced, rung 6 +246 ± 13 beside +246. The pricing holds.

**The question** (the manager, 02:36 UTC). At weak tables somebody who knows the five players' own ways (never their cards) wins about 259 bb/100 more than our file, the average of our four kinds of model about 102 (`../room/README.md`, 25 December), and today's new forms about 30 to 45. Which step loses how much?

**Like you're five.** Our robot plays against five kids who always make the same mistakes. A fairy who knows each kid's mistakes by heart wins a big pile of sweets. Our robot wins a small pile. We build a ladder from the robot to the fairy: first the robot may start at once, then it may be brave, then we tell it which picture book describes these kids best, then it may watch the same kids for thousands of games. At each rung we count the sweets. The biggest rung is where we have to work.

## The ladder

The same cards and players in every rung, 300 hands a session, the lab file (`mwi-1`, 60 card groups), `room --price 60`. bb/100 more than the plain file, priced: every move that isn't the file's is played out 60 times against the very players at the table, ours and the file's.

| | Rung | Words behind `salt=1&home=seat&agree=off` | What the step up to it costs today |
| --- | --- | --- | --- |
| 1 | A, `lent` | `pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=agree&pull=1:1:0.03&rise=0.02` | |
| 1 | B, `trim` | the same with `bluffs=off&sizes=agree` | (beside the ladder) |
| 2 | The same moves, open from the first hand, a purse without end | `bluffs=agree&gate=off&pull=1:1:0.03` | waiting and paying |
| 3 | And no caution about the moves: no error taken off, no hedge, bluffs by the average too | `gate=off&margin=0&hedge=0&pull=1:1:0.03` | caution |
| 4 | Only the right kind of model is asked, from the first hand | `kinds=K` on top of 3 | the average over the kinds |
| 5 | And it has watched these very five for 2,000 hands before, notes and fitting | `seen=2000` on top of 4 | learning in one evening |
| 6 | The truth: the very players as the model | `see=truth&margin=0&hedge=0` | what our kinds can't say at all |

**The manager's ladder has no rung 3.** It is there because the truth plays without caution: without that rung the cost of caution would hide in "the right kind".

**Beside the ladder,** on the same cards:

- `gate`: rung 1 A without its purse but with its gate (`bluffs=agree&pull=1:1:0.03&rise=0.02`): splits step 2 into waiting and paying.
- `four-seen`: rung 3 with `seen=2000`: what thousands of hands bring if nobody says which kind is right.
- `maker`: 200 other people of the right maker, who fits found out in the evening (`see=maker&margin=0&hedge=0`; not at the folk). It splits step 6: the right sort of people, against the right person.
- `careful-truth`: the truth with our caution (`see=truth&margin=1&hedge=0.3`). What a step costs hangs on the order, and this is caution's price at the other end of the ladder.

**New for this: `seen=N`,** a word of `room` only. The arm watches N hands of the very five before the session, on other cards, with our plain file in our chair, and sees only what anybody at the table sees. It is a measuring tool like `see=`.

**The right kind** isn't the best of four on the counted cards, that would flatter rung 4. It is picked on practice cards (seed 1,320,691, 8 sessions a table, all four kinds alone by rung 4's words): the one that wins most there. (02:48 UTC, before any counted hand: after 8 sessions two kinds were level at `formula`, +180 ± 21 and +183 ± 46, so `formula`, `amateur` and the folk get 24 more on the same practice seed.)

**The tables:** `formula`, `amateur`, `learned` (the exam's makers, tuning tables 1,316,671) and `folk` (its open people, 1,317,849). `gut` can't be opened, so it has no truth and no ladder.

**Picked (02:58 UTC, practice cards only).** One kind alone, rung 4's words, bb/100 more than the plain file:

| Table | Sessions | G, invented | T, learned types | D, doubles | R, amateurs | The right kind |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `formula` | 32 (D 8) | +135 ± 16 | +146 ± 16 | +22 ± 39 | +135 ± 16 | T (three are level) |
| `amateur` | 32 (D 8) | -7 ± 13 | -32 ± 13 | -177 ± 26 | +42 ± 15 | R |
| `learned` | 8 | +37 ± 34 | +117 ± 23 | -145 ± 44 | -84 ± 11 | T |
| `folk` | 32 (D 8) | -7 ± 11 | -1 ± 15 | -155 ± 29 | -157 ± 14 | T (none is right) |

## How it is read (written before the first counted hand)

1. **The figure of a step** is the difference of two neighbouring rungs, session by session, in the mean of `formula`, `amateur` and `learned`; each table and the folk stand beside it. One standard error.
2. **The steps are ordered by that figure.** The biggest one is named alone if it is ahead of the next by at least two errors of their difference, else both are named. At the folk the order is read by itself.
3. **Whole rounds only** (4 sessions at each of the four tables, all rungs). A first word from the rounds that are there at about 04:50 UTC, the answer from those at about 08:30. No rung is changed or added in between. Fewer than 16 sessions a table: no order is claimed.
4. **A step may come out below 0.** It stays in the ladder as it is.
5. **Chips really won** stand beside the priced figure for each rung, as a check: if rungs 3 and 6 differ between the two by more than 2.5 errors, the pricing is looked at before anything is said.
6. **The lab file:** the ladder's rungs 3 to 6 are about the players and the models, and the file is only what they are measured against. Rungs 1 and 2 hang on the file (what the gate and the price see). They get a command for the real file if step 2 or 3 is among the two biggest.

What follows from the biggest step (two or three ways to climb it, each with a test of an hour) is written after the reading and is a proposal.

**Seeds:** the block `worth-their-price`: 1,320,656 `formula`, 657 `amateur`, 658 `learned`, 659 `folk`; practice 691 and 692. The folk's sealed people are played by nobody.

## The big step in its parts (written 04:53 UTC, before its first counted hand, after the first word)

Our models are asked three things: **what a player holds** after what it did, **how it answers a bet,** and **what it does when it may check.** `room` can tell the models of rung 5 one or two of these from the truth (`told=`). Told nothing it is rung 5, told all three it is rung 6 (checked on practice cards, move for move).

- **Played:** the six ways between, by `split.sh`, on the ladder's cards of rounds 0 to 7 (32 sessions each at `formula`, `amateur`, `learned`). Not at the folk: its moods can't be told.
- **Read once, when the eight rounds are whole,** by `split.py`: a part's share is its mean gain over the six orders in which the three can be told, session by session, in the mean of the three tables. The biggest is named alone if it is ahead of the next by two errors of their difference, else both are named. What a part brings told first and told last stands beside it.
- **The ladder stands still meanwhile** (after round 8) and goes on afterwards with the time that is left. Its leading step is ahead by 6.5 errors, so more rounds only make errors finer. It is still read at about 08:30 by the rounds that are there.

**Read once, 05:45 UTC, 32 sessions a table: it is how they answer a bet.**

| Each part's share of the step | Mean of the three | `formula` | `amateur` | `learned` | Told first | Told last |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **How they answer a bet** | **+106.3 ± 8.2** | +217 ± 18 | +89 ± 13 | +13 ± 10 | +108 ± 11 | +111 ± 11 |
| What they hold | +33.9 ± 5.3 | +45 ± 11 | +46 ± 9 | +11 ± 8 | +35 ± 9 | +40 ± 8 |
| What they do when they may check | +1.7 ± 4.6 | +24 ± 9 | -16 ± 8 | -2 ± 7 | +1 ± 8 | +9 ± 7 |

- **Three quarters of the biggest step, 72.5 ± 8.8 ahead of the next part.** It hardly matters whether it is told first or last, so it can be worked on by itself.
- That is a much smaller thing to learn than a whole player: who folds, calls or raises when we bet, by street, price and hand. And anybody at the table sees it.

## New numbers, or new words? (written 05:02 UTC, before its first counted hand)

Watching 2,000 hands brings our models nothing. Either their numbers are wrong and thirteen corrections are too few to mend them, or their words are too few for such a player. Our learned types have the most words: a table with one row for each of 119 kinds of spot and each kind of hand (`council::learned`). So `room` can now fill that very table with **the right numbers,** counted from the open book over 20,000 hands with every hand the player could hold (`examples/players/words.rs`, measuring only), and let a seer play by it:

| `see=` | What it knows |
| --- | --- |
| `strangers` | 12 others by the right maker, and it never finds out who fits |
| `mean` | One table for all five: the mean of 200 others by the right maker |
| `words` | Each of the five, as well as such a table can say it |
| `fine` | The same, with the price of a bet in steps of a fortieth |

- **The check** (practice cards): at the learned players, who are made of such tables, `words` wins what the truth wins (+130 and +130, 8 sessions). A first try with 4,000 hands did not (+59): rare spots stayed empty, so they now lean on the crowd's mean, and every second hand a wild player sits in our chair while counting.
- **Played** on the ladder's cards, sessions 0 to 31, by `words.sh`. **Read once** by `words.py`, in the mean of `formula` and `amateur` (at the learned players there is hardly a gap): how much of the way from rung 5 to rung 6 each seer goes.
- **`words` goes at least 75 of 100 parts of the way: the words do, the numbers are wrong.** Then the climb is better numbers: types learned from the right sort of people. **Under 50: the words are too few,** and the climb is a richer form. Between: both, and it is said so.
- **`mean`** says how much of it needs nobody told apart at all, only the crowd's usual ways. `fine` less `words` says whether prices have to be told more finely.

**Read once, 05:33 UTC, 32 sessions a table: both, two thirds of it wrong numbers.**

| bb/100 more than the plain file | `formula` and `amateur` | Of the way | `formula` | `amateur` | `learned` |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rung 5, our best kind, 2,000 hands watched | +110.8 ± 13.3 | 0 | +164 ± 22 | +58 ± 15 | +92 ± 13 |
| The crowd's mean, in our types' words | +187.0 ± 12.7 | 38 ± 7 | +309 ± 21 | +65 ± 14 | +107 ± 15 |
| 12 strangers of the right crowd, nobody told apart | +224.7 ± 13.8 | 56 ± 7 | +361 ± 23 | +89 ± 16 | +107 ± 11 |
| **Each of the five, in our types' words** | +245.2 ± 15.9 | **67 ± 6** | +361 ± 30 | +129 ± 12 | +115 ± 14 |
| The same, prices told finely | +261.4 ± 13.8 | 75 ± 6 | +371 ± 24 | +152 ± 13 | +123 ± 14 |
| 200 of the crowd, and who fits | +261.6 ± 13.5 | 75 ± 6 | +399 ± 23 | +125 ± 15 | +115 ± 11 |
| Rung 6, the truth | +312.9 ± 13.4 | 100 | +449 ± 23 | +177 ± 14 | +113 ± 12 |

- 67 lies between the two lines (50 and 75), so by the rule it is both: **two thirds of the way needs only better numbers in the tables we have,** the last third finer words. That finer prices help is not shown (+16.2 ± 10.3).
- **More than half of the way needs nobody told apart:** 12 strangers of the right crowd do it from the first hand on. What we lack is mostly how such a crowd plays, not who sits where.

## Where could the right answers come from? (written 06:12 UTC, before its first counted hand)

The answers to a bet are three quarters of the big step. This asks who could tell them to us. Our own four kinds of model stay as they are, each with its own idea of what a player holds and what it does when it may check. Only what a player does **when it has to answer a bet** comes from somebody else (`told=answers&by=`):

| `by=` | Whose answers |
| --- | --- |
| `truth` | The five's own: the ceiling |
| `words` | The five's own, as well as a table of our learned types can say it |
| `often` | **How often** they fold, call and raise in each of the 119 kinds of spot is right. **With which hands** is what our learned types would do |
| `ours`, `mean` | The mean of our learned types, and the mean of 200 others by the right maker |
| `100` | A table learned on 100 earlier evenings with that crowd at other tables, by what our chair sees: all moves, and the cards that were shown. Hidden cards are worked out as likely hands, going round 12 times |
| `tonight` | The same, but learned only this evening and for all five together, anew every 10 hands. **It needs nothing from before** |

Beside them **`met`**: nothing is told, but the learned kind T has one more type, the table of `100`, and the notes decide who fits. And the exam's form, A with purse, gate and caution: with the true answers, and with `often`.

- **Played** on the ladder's cards, sessions 0 to 31, at `formula`, `amateur` and `learned`, by `answers.sh`. Read once when all three are whole, by `answers.py`, in the mean of the three. Rung 3 (four kinds, no caution) is what everything without A is measured against.
- **If `often` brings at least two thirds of what the true answers bring, counting is enough:** no shown cards are needed, only enough spots. Under one third, it is about the hands.
- **`100`, `tonight` and `met` are ways to climb only if they are ahead of rung 3 by 2.5 errors.** Behind by 2.5: not in this form. Else: not shown.
- **What A gains from the true answers** is the most that this climb can bring the bot as it sits in the exam. If that is under 10 bb/100, caution comes first, whatever the ladder says.
- **Known from practice cards** (16 sessions, hints): `often` +115 ± 30 of `truth` +180 ± 47 at `formula`; `tonight` +44 ± 20 at `formula`, but -73 ± 38 at `amateur`, and `100` -56 ± 27 there. So I expect learned answers to fail in the mean as they are.

**Read once, 07:15 UTC, 32 sessions a table: the true answers alone are the whole step.**

| Four kinds without caution (rung 3, +105.0 ± 6.5), and more than that if their answers to a bet come from | Mean of the three | `formula` | `amateur` | `learned` |
| --- | ---: | ---: | ---: | ---: |
| **The five themselves** | **+145.6 ± 8.3** | +253 ± 19 | +143 ± 12 | +41 ± 10 |
| The five, in our types' words | +71.8 ± 10.3 | +140 ± 20 | +31 ± 20 | +45 ± 12 |
| How often is right, with whose hands is ours | +56.7 ± 10.7 | +121 ± 21 | +19 ± 21 | +30 ± 11 |
| The crowd's mean | +54.7 ± 9.2 | +105 ± 19 | +27 ± 17 | +32 ± 10 |
| Learned on 100 evenings with the crowd | +24.7 ± 10.7 | +97 ± 21 | -39 ± 21 | +16 ± 12 |
| **Nothing told, but kind T has met the crowd on 100 evenings** (`met`) | **+21.0 ± 8.1** | +28 ± 15 | +24 ± 15 | +10 ± 12 |
| Our types' mean | -23.6 ± 9.2 | -14 ± 16 | -87 ± 19 | +30 ± 12 |
| Learned this evening, all five together | -22.6 ± 10.0 | +6 ± 18 | -76 ± 21 | +3 ± 11 |

| In the exam's form: purse, gate, caution | Mean of the three | `formula` | `amateur` | `learned` |
| --- | ---: | ---: | ---: | ---: |
| A as it is | +40.3 ± 3.7 | +66 ± 7 | +10 ± 6 | +46 ± 6 |
| **With the five's own answers, more than A** | **+69.2 ± 5.1** | +104 ± 10 | +83 ± 10 | +21 ± 7 |
| With how often right, more than A | +30.4 ± 5.6 | +39 ± 12 | +28 ± 10 | +24 ± 6 |

- **Whoever knows only how these players answer a bet wins as much as whoever knows everything** (+251 against +246). Everything else our models say is good enough.
- **It is worth +69 ± 5 in the exam's form too,** purse and caution included. That is more than A wins altogether, and far over the 10 that the plan asked for.
- **Counting alone isn't enough: `often` brings 39 ± 7 of 100 parts,** between the plan's two lines. It is about how often and about with whose hands. Part of the reason is the base: with our types' mean hands the answers are worse than our four kinds' own by 24 ± 9, and right counts lift them by 80 ± 10.
- **Of the three that could be learned, only `met` passes, narrowly** (2.6 errors, in chips +22 ± 9). `100` isn't shown (2.3 errors), and `tonight` points the wrong way: one evening is too short to learn a whole table from nothing.

## How they answer a bet, and what our kinds expect (looked at afterwards, it decides nothing)

The example `answers` asks both the players' own books and our four kinds about the same spots after the flop and the same hands (40 tables a maker that nobody counts, 200 hands each, a wild player in our chair who bets any size). Of 100 answers, how many fold, and in brackets how many raise:

| | `formula` | Our four | `amateur` | Our four | `learned` | Our four |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Flop | **67** (0) | 49 (8) | **65** (3) | 47 (8) | **59** (8) | 49 (7) |
| Turn | 52 (1) | 42 (9) | 33 (8) | 36 (9) | 50 (7) | 39 (9) |
| River | 57 (2) | 51 (9) | **27** (10) | 44 (9) | 58 (6) | 48 (8) |
| Good hands (the best fifth of all hands on the board) | **53 (2)** | **17 (20)** | 14 (12) | 16 (19) | 22 (16) | 16 (19) |
| Middle | 68 (0) | 59 (3) | 66 (1) | 53 (3) | 68 (4) | 53 (3) |
| Weak (the worse half) | 67 (0) | 70 (2) | **81** (2) | 68 (2) | **81** (3) | 69 (2) |

- **On the flop all three crowds fold much more than our four kinds expect,** 59 to 67 of 100 against 47 to 49.
- **`formula` players hardly look at their cards:** they fold good hands 53 times of 100, where we expect 17, and raise them 2 times where we expect 20.
- **Our corrections can't say either.** A correction is one number a question, and the better hands always change their mind last: whoever folds more lets go of the worst hands, and whoever never raises is still thought to raise the best ones. That is why 2,000 watched hands bring nothing. **The missing word is how much a player looks at the cards at all** (`tilt=`, below).

## Does having met the crowd pay in the exam's form, and what does it do to strangers? (written 07:18 UTC, before its first counted hand)

`met` was the best of three and passed by a hair, without caution, and with the right crowd. So it is asked again on **cards nobody has played** (the same seeds, sessions 32 to 79; at the folk 32 to 63), by `met.sh`, read once by `met.py`:

- **A with kind T having met this crowd on 100 evenings, less A,** in the mean of the three. Ahead by 2.5 errors: it is a way to climb, and it goes to the free machines. The same without caution is the repeat.
- **A with kind T having met only the other two crowds, less A,** and at the folk all three. That is what happens when strangers come. Behind by 2.5 errors in the mean of the three, or at the folk: it does harm, and nobody should field it like this.
- None of the people met sits at a table that counts. What is learned comes only from moves and shown cards, seen from our chair.

## Is the tilt the missing word? (written 07:50 UTC, before its first counted hand)

`tilt=X` gives every correction a second number: how much more, or less, than its model a player looks at the cards. X is its usual size, 0 is off (the default, and no agent's name can hold the word). On practice cards one evening shows nothing clear (16 sessions, `tilt=1`: +16 ± 26 at `formula`, +1 ± 15 at `amateur`). So the question is asked where data isn't short:

- **Played** on the ladder's cards, sessions 0 to 31, by `tilt.sh`: rung 3 (four kinds, no caution) with `tilt=1`, and the same after 2,000 watched hands. Without the tilt those hands brought +12 ± 8. Read once by `tilt.py`.
- **With 2,000 hands the tilt brings 2.5 errors or more** in the mean of the three: the word is right, and one evening of one player is too short for it. Then the five at a table have to learn it together. **After one evening too:** it can be fielded as it is, and goes to the exam's form next.
- **Neither:** the tilt isn't what is missing, and the numbers have to come from outside the evening.
