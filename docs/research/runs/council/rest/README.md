# Where the rest lies: what stands between our council and somebody who knows the weak players' ways ($0, lab file)

**Status, 30 December 2026: THE ANSWER, 08:49 UTC;** `met` (09:01) and what it is worth to B (09:15) read since. The plan stood here before the first counted hand. Nothing here adopts anything. 

**Correction, 11:25 UTC ([PLANNING.md](PLANNING.md)):** the top rung isn't the roof. It knows everybody but plans no further than one move. If it plans ahead, it wins +636 ± 16 instead of +246 ± 10 at the exam's three, and +81 ± 12 instead of +42 ± 9 at the folk. So "at the folk little is left" holds only for somebody who can't plan.

**The rest lies in how these players answer our bets.** Our kinds of model expect the wrong folds, calls and raises, and that costs more than everything else together. Waiting, paying, learning for longer and knowing the right kind are small beside it.

| Step, in the order of size (lab file, 36 sessions a table) | Mean of the exam's three | `formula` | `amateur` | `learned` | `folk`, beside |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1. **What our kinds can't say at all** (of it, how they answer a bet: +106.3 ± 8.2) | **+138.6 ± 11.0** | +282 ± 24 | +120 ± 18 | +14 ± 14 | +64 ± 20 |
| 2. Our caution about the moves | +49.0 ± 6.9 | +90 ± 14 | +23 ± 13 | +34 ± 9 | **-34 ± 12** |
| 3. Waiting and paying (waiting +9.0 ± 4.1, paying +5.6 ± 3.3) | +14.7 ± 4.2 | +8 ± 7 | +13 ± 8 | +23 ± 7 | +3 ± 7 |
| 4. Learning in one evening | +2.8 ± 9.2 | +8 ± 20 | -4 ± 16 | +4 ± 12 | +13 ± 15 |
| 5. The average over the kinds | +1.7 ± 9.4 | -2 ± 19 | +18 ± 17 | -11 ± 11 | -42 ± 16 |
| What we have today, A (`lent`) | +41.6 ± 3.4 | +67 ± 6 | +12 ± 6 | +46 ± 6 | +35 ± 7 |
| All of it, somebody who knows them | +248.3 ± 9.6 | +453 ± 22 | +182 ± 14 | +111 ± 12 | +39 ± 14 |

- **The order is clear at the top:** the first step is 89.6 ± 12.9 ahead of the second. The last two aren't told apart, nor from 0.
- **It counts in the exam's form too,** with purse, gate and caution: with these players' true answers to a bet **B wins +52.0 ± 4.4 more than B** (in chips +38.9 ± 5.9) and A +69.2 ± 5.1 more than A. Either is more than the form wins today.
- **Caution isn't simply a cost.** It costs at the exam's three and it is right at the folk, who are made of real people. Whoever takes it away wins the exam and loses among people. So it isn't the next thing to climb.
- **At the folk little is left:** somebody who knows them, with our caution, wins 14.7 ± 7.8 more than A; at the exam's three 106.5 ± 5.2. So most of the 100 and more is there because the exam's weak players play like nobody we expect, not because our bot reads people badly.
- B (`trim`) stands at +34.0 ± 3.6, A 7.6 ± 3.4 ahead. Chips agree with the priced figures at every rung (+96 ± 8 beside +105, +250 ± 12 beside +248).
- The first word (04:50 UTC, 32 sessions) said the same: +141.9 ± 12.2, then +50.7 ± 7.4. The ladder stood still after its ninth round (04:50) and was read again at 07:58, not at 08:30, because no more rounds could come.

**The climb is read (11:49 UTC, the real file; [climb/README.md](climb/README.md)):** ways 1 and 2 don't go on (-1.6 ± 0.8 and +1.8 ± 0.9). Way 3, a learner for the answers, is worth building: at best +24.2 ± 1.6 more than B, and +17.6 ± 1.6 of that from the crowd's usual answers alone.

## How to climb the big step (a proposal, written 08:37 UTC, changed at 09:04 after `met` was read)

**What is wrong, seen from the outside.** Two of our four kinds, G (invented) and R (amateurs), think that hardly anybody folds on the flop. Everybody does, the open folk too, who are made of real people. Folds of 100 when somebody bets on the flop (a description from 40 tables a crowd that nobody counts, `answers`; the folk by what they really did):

| | Really | G | T | D | R |
| --- | ---: | ---: | ---: | ---: | ---: |
| `formula` | **67** | 34 | 56 | 64 | 40 |
| `amateur` | **65** | 34 | 56 | 63 | 36 |
| `learned` | **59** | 37 | 57 | 64 | 38 |
| `folk` | **56** | 38 | 60 | 68 | 38 |

And they can't mend it in one evening. To fold as often as the crowd, G's correction on the flop has to move by 1.1 (folk) to 4 (`formula`), but it is pulled back to 0 as if 1 were its usual size (`starts.py`).

| Way | What it is | Why | What we know |
| --- | --- | --- | --- |
| 1. `start=1` (new, off) | The corrections start where each kind would answer bets as often as **the open folk** do. Twelve numbers, none from the exam's crowds | It mends the error above from the first hand, needs no evening, and isn't teaching to the exam | New this morning, **well argued and unproven.** Practice cards, 12 sessions each at `formula` and `amateur` (hints): in the exam's form +8.8 ± 8.9 and -1.9 ± 9.0; without caution -15 ± 26 and -42 ± 29 alone, +38 ± 25 and +13 ± 27 on top of way 2 |
| 2. `pull=1:2:0.03` | Corrections may go twice as far after the flop | The same error, mended by hearing more of the evening | +5.8 ± 1.7 on our own practice makers (`../bold/corrections/README.md`, another session's work); here only beside way 1, since the two may do the same job |
| 3. A learner for the answers alone (not built) | One small model that is asked only this: street, price, the hand and how this player has answered so far. Taught on very many kinds of players of our own making | Everything else that our kinds say is good enough, and whoever knows only the answers wins as much as whoever knows everything | No hour can build it, but an hour can say what it could bring at best: the five's answers in our types' words (`by=words`), and the crowd's mean (`by=mean`), which needs nobody told apart |

- **The ceiling for all three is +52 ± 4 for B and +69 ± 5 for A,** what the form wins more with the true answers. It plays beside them in the test.
- **Taken off the list at 09:02 UTC: a kind T that has met such people on 100 earlier evenings** (`met=`). In the exam's form it isn't shown to bring anything (+4.1 ± 2.6; its section below).
- **Tried and not worth an hour** (practice cards, hints): more invented people who may hardly look at their cards (the word isn't kept), -28 ± 37 at `formula` and -42 ± 23 at `amateur` with kind G alone. Learned this evening from nothing: -23 ± 10 (counted, below).
- **What each would teach us:** if way 1 wins, half of our models were simply made wrong and new ones should be drawn the folk's way. If `by=mean` alone brings half of the ceiling, way 3 can be small: it needs only the usual ways of such a crowd.

**One hour, one command a machine, all of it at once** (`climb.sh`, cards nobody has played, on the real file or the lab's). It builds on B (`trim`), because A is out; `FORM=lent` in front takes A:

```
bash docs/research/runs/council/rest/climb.sh formula FILE CARDS ROOM $(($(date +%s) + 3600))
```

and the same with `amateur`, `learned`, `folk` and `gut`, five machines (the last two play ways 1 and 2 only). ROOM is `cargo build --release -p council --example room` of this branch. `SMALL=1` in front tries it in a minute or two. The rows of all machines in one folder: `python3 climb.py FOLDER`.

**On the free machines, on the real file (the manager, 09:30 UTC, before the first hand of it):** eight shares, one line a machine, 90 minutes, in `climb/free.sh`. Shares 1 to 5 play the form as it is and ways 1 and 2 at `formula`, `amateur`, `learned`, `folk` and `gut` (a round of 8 sessions takes about ten minutes, so about 64 sessions each). Shares 6 to 8 play the three ceilings of way 3 on the very same cards at `formula`, `amateur` and `learned` (about half an hour a round, so about 32 sessions). `climb.py` puts them side by side session by session; tried here with the real file, the two halves and the whole gave the same rows to the last digit. The packs come to `climb/rows/` on the machines' own branches, unread:

```
git fetch -q origin COMMIT && git checkout -q --detach COMMIT && COMMIT=COMMIT MACHINE=1/8 BRANCH=YOUR-OWN-BRANCH bash docs/research/runs/council/rest/climb/free.sh
```

**How it is read (written before its first hand):** once, when the machines stop, whole rounds only, at least 32 sessions a table, else nothing is claimed.

- **Way 1 or 2 goes on** if B with it is ahead of B by 2.5 errors in the mean of `formula`, `amateur` and `learned` (priced), and not behind by more than **one** error at the folk or at `gut` (the manager, 09:30 UTC, before its first hand; it said 2.5). Between two ways that both go on and are less than two errors apart, the lower number is taken.
- **At the folk's table way 1 meets the very people its twelve numbers come from,** so there it can only show harm, not gain. `gut` was written blind and is the fair witness beside the three. The folk's sealed people aren't used here: their twenty seeds are twenty sets of tables of **the same** sealed people, one of which was opened on 30 December (`../sealed/README.md`), and whoever builds on them would have no such people left to ask. A way that goes on meets them once, at its end.
- **Way 3 is worth building** if B with `by=words` or `by=mean` is ahead of B by 10 bb/100 and 2.5 errors. Those two are ceilings: they know the exam's own crowds, and nothing that does may ever sit in the exam.
- Going on means the exam's own road, with the strikes: a braver idea of who folds is also a new thing to fool. Nothing is adopted by this.

**Which steps need the real file:** only waiting, paying and caution (steps 2 and 3 of the table), because the gate, the purse and the price see our file. The other steps are about the players and our models. By the plan's rule 6 caution is among the two biggest, so it should be checked, one table a machine, an hour each:

```
ONLY=file TABLES=formula bash docs/research/runs/council/rest/ladder.sh FILE CARDS ROOM $(($(date +%s) + 3600))
```

and the same with `amateur`, `learned` and `folk`; then `python3 ladder.py FOLDER`. **First the climb, then this:** whatever caution costs, at the folk it is right.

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

**Read once, 09:01 UTC, 48 sessions a table (folk 32): in the exam's form it isn't shown to pay.** Rows on cards nobody had played (`reading-met.txt`):

| Less the same form without it | Mean of the three | `formula` | `amateur` | `learned` | `folk` |
| --- | ---: | ---: | ---: | ---: | ---: |
| **A, having met this very crowd** | **+4.1 ± 2.6** | +9.7 ± 5.6 | +4.1 ± 3.9 | -1.7 ± 3.7 | |
| A, having met only the others | -2.9 ± 2.5 | -3.1 ± 5.9 | -4.0 ± 4.5 | -1.7 ± 1.8 | -6.3 ± 5.5 |
| Without caution, having met this very crowd | +20.2 ± 6.0 | +22.5 ± 11.8 | +28.4 ± 10.9 | +9.7 ± 8.3 | |

- 1.6 errors, the bar was 2.5: by the rule it doesn't go to the free machines. Having met only strangers does no shown harm either.
- **Without caution it repeated on fresh cards** (+20 ± 6 after +21 ± 8), so the knowledge is real. Caution, the gate and the purse let a fifth of it through. Of the true answers they let half through (+69 of +146). Small improvements of our models get lost there; only a large one arrives.

## Is the tilt the missing word? (written 07:50 UTC, before its first counted hand)

**08:36 UTC: paused, unread,** in favour of the runs above. It goes on after them and is read once, when it is whole.

`tilt=X` gives every correction a second number: how much more, or less, than its model a player looks at the cards. X is its usual size, 0 is off (the default, and no agent's name can hold the word). On practice cards one evening shows nothing clear (16 sessions, `tilt=1`: +16 ± 26 at `formula`, +1 ± 15 at `amateur`). So the question is asked where data isn't short:

- **Played** on the ladder's cards, sessions 0 to 31, by `tilt.sh`: rung 3 (four kinds, no caution) with `tilt=1`, and the same after 2,000 watched hands. Without the tilt those hands brought +12 ± 8. Read once by `tilt.py`.
- **With 2,000 hands the tilt brings 2.5 errors or more** in the mean of the three: the word is right, and one evening of one player is too short for it. Then the five at a table have to learn it together. **After one evening too:** it can be fielded as it is, and goes to the exam's form next.
- **Neither:** the tilt isn't what is missing, and the numbers have to come from outside the evening.

## Is there anything to climb for B? (written 09:04 UTC, before its first counted hand)

The ceiling of +69 ± 5 was measured with A. By the manager's own check of this morning (`../../exam/braver/PICK.md`) A is out and B (`trim`) is recommended. B makes no extra bluffs and takes another bet size only where all four models agree, so knowing who folds may be worth much less to it.

- **Played:** B with the five's true answers, on the ladder's cards, sessions 0 to 31 (`careful.sh`), less B there. Read once, when the three tables are whole, by `careful.py`.
- **Under 10 bb/100 in the mean of the three:** the climb isn't worth the machines for B as it is, and that is said on top of the page. **10 or more:** it goes on as proposed, with B.
- A's +69 less B's figure is what B's caution about bluffs and sizes costs on this climb.

**Read once, 09:15 UTC, 32 sessions a table: yes, +52.0 ± 4.4** (`reading-careful.txt`; `formula` +82.5 ± 7.8, `amateur` +50.4 ± 8.7, `learned` +23.1 ± 5.9). Far over 10, so the climb goes on as proposed, with B.

- **In chips it is +38.9 ± 5.9.** The two ways of counting lie 9.8 ± 5.9 apart in this form (1.7 errors), no more than luck over the 35 forms counted here, and the plan's line for a look at the pricing is 2.5. Whoever wants to be careful says 39 to 52.
- What B gives away on this climb by making no extra bluffs and by asking all four about sizes is about a quarter of what A would get (+69 ± 5).
