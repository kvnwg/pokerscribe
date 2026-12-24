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
