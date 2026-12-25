# How much is left at weak tables: the plan

Written on 24 December 2026, before the first counted hand. $0: one free container.

## What is asked

Our bot is a strategy file with the council on top (`engine/crates/council/README.md`). At the exam's three weak kinds the safer council adds about 10 bb/100. How much more could be won there, and which part of the council leaves it?

## Who plays

All arms play the same cards with the same dice, in the same seat, against the same five weak players. The plain file plays too. Everything is counted as bb/100 more than the plain file.

The order is fixed. Each step changes one thing.

| Step | Arm | What it knows and does | Words for `room` |
| --- | --- | --- | --- |
| 1 | the truth | The models are the very five who sit there: their strategies, never their cards. No agreement, no error taken off, no hedge, no gate | `see=truth&margin=0&hedge=0` |
| 2 | the right maker, other people | 200 others from the same maker. Notes find out who fits, 12 are asked | `see=maker&margin=0&hedge=0` |
| 3 | our four kinds, their average | The council's own models and notes. The average of the four kinds decides | `salt=1&home=seat&agree=off&margin=0&hedge=0&gate=off` |
| 4 | all four must agree | The kind that gains least decides | `salt=1&home=seat&margin=0&hedge=0&gate=off` |
| 5 | one standard error off each | | `salt=1&home=seat&hedge=0&gate=off` |
| 6 | the hedge of 0.3 | A part of the decision goes to copies of our own file | `salt=1&home=seat&gate=off` |
| 7 | the gate | Only against players who are surely not our file. **This is the frozen council** | `salt=1&home=seat` |
| 8 | the account | Only against players who have paid. **This is the safer council** | `salt=1&home=seat&pays=0.06&credit=7.5` |

Three arms stand beside the steps:

| Arm | What it shows | Words |
| --- | --- | --- |
| the truth, 8 times the deals | How much the luck of few deals costs somebody who knows everything | `see=truth&margin=0&hedge=0&deals=8` |
| the truth, one error off, hedge 0.3 | What our caution costs somebody who knows everything | `see=truth&margin=1&hedge=0.3` |
| one pot for all kinds, 4 times the deals | A first try at the next change: no agreement between kinds, every model weighs what the notes say, whatever its kind. With one error off, the hedge and the gate | `salt=1&home=seat&pool=on&deals=4` |

Arms 1 and 2 are **measuring tools, never bots**. They have no name outside the measuring program, and they may never sit an exam. They can only open tuning tables.

**The ceiling is that of today's way of deciding**, not of poker: the same reading of hands, the same few candidate moves, the same simple plans for the rest of the hand.

## How it is counted

- **Priced** decides. Each time an arm leaves the file's move, both moves are played out 60 times against the very players at the table. It is right only against players who don't remember, and none of these do. The chips won stand beside it.
- Sessions of 300 hands. The session is the unit of every error. "Together" is the plain average of the three kinds.
- Learning: the same figures for hands 1 to 30, 31 to 100 and 101 to 300.
- Where: the priced moves added up by street and by kind of move. A hand counts as good if it beats 60% of all hands on that board.

## Files, tables, cards

**Two lab files**, our own tree (`six-lean`), by the new trainer: 60 card groups, 128 hands a deal, 30 million rounds. They differ only in the luck of their training. All steps run on the first. Question 1 and its two side arms run again on the second, on the same tables and cards.

| What | Tables | Cards | Sessions |
| --- | --- | --- | --- |
| formula, amateur, learned: arms 1 and "one error off" | 1,316,608 | 1,317,731, 1,317,732, 1,317,733 | 480 a kind |
| the same: arms 2 to 8 and the one pot | the same | the same, the first ones | 160 a kind |
| the same: 8 times the deals | the same | the same, the first ones | 160 a kind |
| the second file: arm 1 and "one error off" | the same | the same | 480 a kind |
| very loose players: arms 1, 2, 3, 7, 8 and the one pot | 1,316,654 | 1,317,734 | 160 |

**Very loose players** are the exam's own amateurs, drawn until all five see a flop with at least half of their hands and pay up to 29% of the pot or more with a small pair (about 1 amateur in 24 does). The audit's loose amateurs are not made again.

Seeds are in `../../../seeds.json` as `council-room`: trainings 1,317,721 and 1,317,722, the 200 others 1,317,723, trials 1,317,724 (tables 1,316,605, never counted), counted cards 1,317,731 to 1,317,734, the rest for follow-ups. No held-out table and no judging seed: the program refuses them.

## Errors and time

Earlier runs of the council spread by about 20 bb/100 a session. With 480 sessions a step costs an error of about 0.9 at the three kinds together. Arms 1 and 2 leave the file far more often, so their spread may be twice that: about 1.0 for arm 1 with 1,440 sessions, and up to 1.8 for the steps from 1 to 2 and from 2 to 3. If those two steps come out smaller than 3 of their errors, they get more sessions on the cards that follow.

A session of all arms takes about 40 s of one core. The steps take about 80 minutes on four cores, the rest about 30, the trainings about 45 each. **The runs go in blocks of 40 sessions a kind. If time runs out, they stop after a whole block. The clock decides that, never the figures.**

B0 at the very loose table comes last, and only if it takes less than 20 minutes.

## What each answer would mean

| If this step costs most | Then the next change is |
| --- | --- |
| 1 to 2, other people | Learn each player faster: more models, or a model that is fitted to the notes |
| 2 to 3, our four kinds | Better models: closer to how weak players really differ |
| 3 to 4, agreement | Weigh the kinds by how well they foretold the player, instead of asking all four |
| 4 to 5, one error off | More deals for each decision |
| 5 to 6, the hedge | A smaller hedge once a player is surely not our file |
| 6 to 7, the gate | Open earlier |
| 7 to 8, the account | A credit that grows with what a player has paid |
| none: even arm 1 is near the safer council | The way of deciding is the limit: more candidate moves, better plans for the rest of the hand |

A step can also be a gain: caution helps somebody whose models are wrong. The gate and the account are there for safety, not for winning. A change to them must be weighed against somebody who holds our file, knows the rule and fakes weakness (the bar: 5 bb/100 over a session; the safer council stands at 1.6 ± 0.9).

The one pot is read as a hint and never as a new version. A version needs its own plan, a freeze, the faker's test and an exam.

## Changed on the way (25 December 2026, 00:58 UTC)

Written after the first 40 sessions a kind were read, and before anything below was played.

**Fewer sessions.** The steps take three times as long as I thought: about 26 ms a move for a council and not 10, and the second training runs beside them. The arms also spread more than I guessed: 60 to 90 bb/100 a session for the first three steps. So the
aim of 1 bb/100 for each step can't be met today. The first four steps are 18 to 108 bb/100 with errors of 3 to 10, which is enough to put them in order. The order of play is now: 80 sessions a kind for the steps, the three arms below, the very loose table, the second
file. More sessions follow for as long as the clock allows.

**Three arms more.** The one pot read +46 ± 4 where the frozen council read +15 ± 3. But it changes two things at once, the pot and four times the deals, and it has no account. So:

| Arm | What it shows | Words |
| --- | --- | --- |
| the one pot with the account | What the change would be worth to the safer council | `salt=1&home=seat&pays=0.06&credit=7.5&pool=on&deals=4` |
| the one pot, the usual deals | Whether it is the pot or the deals | `salt=1&home=seat&pool=on` |
| the one pot without any caution | What the error taken off, the hedge and the gate cost it | `salt=1&home=seat&margin=0&hedge=0&gate=off&pool=on&deals=4` |

They play the same sessions as the steps: 40 a kind at first, 80 if there is time. The one with the account sits at the very loose table too.

**B0** played 1,600 sessions at the very loose table instead of 160, because it needs less than a second for one. The plain file played the same 1,600.

## Is the pot only good at players it knows? (25 December 2026, 01:15 UTC)

Asked by the manager after the first +46, and written before any of it plays. **The doubt:** the pot may win because its models come from the same workshops as the test players. The formula players are close to our invented ones (G), the amateurs to our
amateurs (R), the learned ones to our learned types and doubles (T and D). "All four must agree" was there against exactly that.

**The question in one sentence: how much of the pot's win is left when the pot has never seen the maker?**

| Test | Where | Arms | Sessions |
| --- | --- | --- | --- |
| 1. The related kind taken away | formula tables without G (`kinds=TDR`), amateur tables without R (`kinds=GTD`), learned tables without T and D (`kinds=GR`) | the one pot (4 times the deals, one error off, hedge, gate) and the frozen council, both with the same kinds taken away | the same as the steps, 40 a kind |
| 2. The blind kind | the `gut` players (`engine/crates/gut`), written by somebody who never saw the council. Tables 1,316,655, cards 1,317,735 | the frozen council, the safer one, the one pot, the one pot with the account. All four kinds of model | 80 |

**What counts as what**, both tests read once at these sizes:

- **The pot holds** if it wins more than the frozen council by 2.5 errors in test 1 (three kinds together, both without the related kind) and in test 2.
- **It holds partly** if that is so in one of the two.
- **It doesn't hold** otherwise. Then the +46 was mostly knowing the maker, and I won't propose it.

Beside it: which share of the pot's lead over the frozen council is left without the related kind.

**The blind players have moods**, so what a move is worth depends on how each of them feels at that moment. Every play-out therefore starts from an exact copy of each player as it was, as in the blind check (`../blind/`). The program counts how many of
their moves the copies repeat. It must be all of them. What our moves do to their later mood is only in the chips.

**After this the `gut` kind is no longer blind for a pot.** A plan for a new version would need another fresh kind, or has to say that this one was used.

**Strong strangers:** a real stranger sorts the cards differently, and there is none on this machine. Making one takes about half an hour of all four cores. That isn't cheap tonight, so it stays for the plan of a new version.

**Order:** the three arms with the account and the usual deals first (they were queued), then test 1, then test 2, then more sessions of the steps, the very loose table and the second file. The second file's training is paused while tests 1 and 2 play.

## A second candidate: the average of the four kinds (25 December 2026, 01:22 UTC)

Written after the first three arms with the pot were read (40 sessions a kind), before the two tests above were read, and before anything below plays.

**What came out:** without any caution the pot wins +71 ± 7, the plain average of the four kinds (step 3) +102 ± 6. So weighing by fit isn't what helps. What helps is that the least hopeful kind no longer decides alone. Then the simpler
change is the better candidate: **the average of the four kinds, with everything else as in the council** (one error off, the hedge, the gate).

| Arm | Words |
| --- | --- |
| the average with the usual caution | `salt=1&home=seat&agree=off` |
| the same with the account | `salt=1&home=seat&pays=0.06&credit=7.5&agree=off` |

They play where the pot played: the three kinds, 40 sessions each, and the same without the related kind of model (the first arm only); the blind kind, 80 sessions. **The rule is the one above:** it holds if it wins more than the frozen council by 2.5 errors in both tests, the
one without the related kind and the one at the blind kind.

Two candidates have two chances, so a narrow pass of one of them is worth less. Whichever is proposed must win again on fresh cards, with everything fixed beforehand.

## Which one is proposed, and one confirming run (25 December 2026, 01:56 UTC)

The rule is the manager's. It is written while the average's arms play, before any of their figures were read. The pot's figures were read before.

**Only versions with the account count here**, because only such a version would ever be fielded.

1. **Three arms more**, on the same sessions as test 1, 40 a kind, all without the related kind of model: the safer council, the pot with the account, the average with the account. None of them has played without the related kind yet.
2. **The figure of a candidate** is the plain average of two: what it wins more than the plain file at the three kinds without the related kind, and at the blind kind (80 sessions).
3. **The higher figure is proposed.** If the two are within one error of their paired difference, it is the average of the four kinds, because it is simpler.
4. **One confirming run on fresh cards**, for the winner only: against the safer council, both with the account and both without the related kind. Tables 1,316,609, cards 1,317,736 (formula), 1,317,737 (amateur), 1,317,738 (learned), **160 sessions a kind**,
   which should give an error of about 2 on the lead. **Confirmed** if the winner's lead is above 0 by 2.5 errors, the three kinds together, priced. Read once, when all of it has played.

The confirming run asks only whether the lead is real on fresh cards. It doesn't ask about safety. Somebody who fakes weakness and five strong strangers are another session's tests, and a new blind kind of player comes from one more.

**Order:** the average's two tests, the three arms, the confirming run, and only then the very loose table, the second file and more sessions of the steps.

## The last runs (25 December 2026, 03:00 UTC)

Written after the confirming run was read, and before any figure of the runs below.

1. **The second file, question 1** as planned: the truth, 160 sessions a kind. New beside it: the safer council and the proposed version, all four kinds of model, 40 sessions a kind. So far every figure of the proposed version comes from one file.
2. **The very loose table:** the truth, other people of the same maker, the four kinds without caution, the frozen council, the safer one, and the average without and with the account. The pot's two arms are left out, because it wasn't chosen. **80 sessions instead of 160.**
3. **Not played, because the time is up:** sessions 41 to 80 of the steps at the amateur and learned kinds. So the steps keep their larger errors.

These figures decide nothing. The proposed version was chosen and confirmed before.
