# A learner for the answers: how will this player answer our bet? ($0)

**Status, 30 December 2026, 19:22 UTC: step 2 is read and FAILS, and the learner stops here. With the learner's half of the say B wins 2.0 ± 1.4 bb/100 less at the exam's three kinds (+5 was asked); at the folk (-1.3 ± 2.7) and among strangers (+0.1 ± 0.3) nothing is lost and nothing won. Step 1 had passed (+0.078 ± 0.002 bits an answer; +0.023 ± 0.003 at the folk): guessing the answers a little better didn't win a chip.** Nothing here adopts anything.

**Like you're five.** Our robot dares other kids: "I bet you five sweets." What will they do: give up, stay in, or dare back? Our robot's four picture books guess this badly. So we build a little helper who does only this. She has watched hundreds of made-up kids of many sorts, so she starts with a good first guess. Then she watches the five kids at the table: first what they all do alike, then what is special about each.

**Where it comes from.** Three quarters of what our council can't say about weak players is how they answer a bet (`../rest/README.md`). Somebody who knows how such a crowd usually answers wins B (`trim`) another +17.6 ± 1.6 bb/100 at the exam's three kinds, in our types' words +24.2 ± 1.6, and with everybody's own answers +44.8 ± 1.7 (`../rest/climb/README.md`). Moving how often our models fold didn't do it (-1.6 ± 0.8, +1.8 ± 0.9): **it matters with what and at what price they fold.**

## What is built

**One small formula for one player's answer** to a bet after the flop, or to a raise before it. Two questions: does he stay in? If so, does he raise? Each is a sum of a few things times this player's own numbers, turned into a chance (a logistic formula):

| What it sees | Why |
| --- | --- |
| How good the hand is: its place among all hands on this board, bent in the middle; a draw; what an amateur calls it (a pair, top pair, more) | With what they fold. A crowd made by a formula looks at the place, amateurs at the name of the hand |
| **The price** and the size of the bet, and place times price | At what price they fold. The size is a word here; our council only hears "raise" |
| Street, players left, how big the pot is, whether he has already put money in | The shifts |

**What it starts with (the prior):** the numbers of many made-up players of many crowds, fitted from hands where we know the cards: the mean, how unlike two crowds are, and how unlike two players of one crowd are.

**What it learns tonight:** all five together. What the five have in common moves everybody's numbers, the rest is each one's own. So a new player starts where the other four stand. A player who may well be a copy of our own file has no say in what the table has in common. Entering the pot, answering and raising are three separate scores, tied together only as far as they went together among the made-up players.

**A hand nobody showed** counts for every hand he could have had, by the range that the council's types give him, as today.

**The interface with planning ahead** (`../rest/PLANNING_BUILD.md`): none is needed. The learner sits inside the models that the council asks. Whoever plays a hand out asks a model for its move, and against a bet it moves by the learner's numbers. A plan that "asks the council again" gets them the same way.

## Step 1: bits (minutes)

**The figure:** bits an answer. How much better does the learner foretell what a player does against a bet (after the flop) or a raise (before it), given the hand he really held, than B's models (four kinds of equal say, 64 of each fitted with `pull=1:1:0.03`, the best 12 asked)? One session of 300 + 60 hands: both learn from the first hands only as anybody at the table could, and foretell the last 60. The mean over what they know after 10, 30, 100 and 300 hands. The reader is `../reading/bits.py`'s, with its floors.

**Whoever is foretold is of a kind it never met.** The six practice crowds are our own makers G, T, D and R, the folk's open people, and `gut`. For each, the prior comes from the others only, without its relatives (T and D both come from recorded hands; the wide crowds below are G's formula). For help, twenty and more **wide crowds** are invented: players by G's formula, but each crowd has a middle of its own, drawn from much wider bounds than G's. They are never foretold.

The exam's three kinds are neither in the prior nor in this step at all.

**How it is read.** The form of the formula is chosen on one set of players and cards. Then once on fresh ones, 40 sessions a crowd:

- **It goes on** if the learner is ahead by **0.03 bits an answer** in the mean of the six crowds, by 2.5 errors, and isn't behind at the folk.
- Else it stops here, and the page says why.
- Shown beside it: after the flop alone; the move without the cards; the prior alone with nothing learned; and only the table's common part.

### The form that is counted (fixed 12:49 UTC, before the first counted hand)

Chosen on 24 sessions a crowd of the choosing players, after two mistakes in the program and five settings of the first guess:

- **The learner has half of the say, the council's models the other half.** On the choosing players that was ahead of the council's models alone at every one of the six crowds. The learner alone was better in the mean of our makers and not at the folk.
- **A hidden hand counts by the player's own numbers over all his moves in the hand,** not by the types' range as the plan said. With the types' ranges the learner got worse the longer it watched. For that it also has a formula for betting and for entering, so it is a small model of the whole player.
- **The first guess is tight:** the wide crowds count together as one crowd, and both spreads are 0.6 of what the made-up players had. Looser guesses were much worse.
- **The council's models are asked without the crowd's relatives** (no G for the G players, neither T nor D for either of them, no R for R), because the learner hasn't met them either. The plan forgot that our own makers' relatives sit in the council. The comparison with all four kinds stands beside it, and there the learner alone loses at our own makers. At the folk and at `gut` both are the same.
- **One word was taken out after 12:49 UTC, at about 13:03, before any counted hand was read:** "the raiser was us". The hands that the engine plays out in its head don't say who "us" is, so the learner that plays can't use it. The formula has 69 numbers a player without it.

**The rule's figure** is the council's models with the learner's half less the same models alone; the learner alone stands beside it. The bar stays: 0.03 bits an answer in the mean of the six by 2.5 errors, and not behind at the folk.

**What this can't show:** bits aren't blinds. A big bet that comes up seldom counts for little here and for much at the table. That is step 2's.

### Step 1's answer (read once, 13:21 UTC): it passes

40 sessions a crowd, players and cards that nobody had met (`reading-bits.txt`). Bits an answer, ahead is +:

| | G | T | D | R | folk | `gut` | Mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **The council without the crowd's relatives, with the learner's half (the rule's figure)** | +0.050 | +0.137 | +0.109 | +0.091 | +0.023 ± 0.003 | +0.055 ± 0.004 | **+0.078 ± 0.002** |
| The learner alone against the same models | +0.052 | +0.144 | +0.116 | +0.139 | -0.006 ± 0.005 | +0.044 ± 0.006 | +0.082 ± 0.003 |
| The whole council with the learner's half | -0.007 | -0.002 | +0.020 | -0.021 | +0.023 | +0.055 | +0.011 ± 0.001 |
| How far the truth is ahead of the models, for size | 0.37 | 0.33 | 0.20 | 0.65 | 0.22 | not known | |

- **The bar is met,** and the choosing players had said the same (+0.077 to +0.080).
- **The two crowds that look most like the exam's say less: +0.023 and +0.055, +0.039 in the mean.** Only there is nobody's relative left out, so only there is it the council as it plays. The four big figures are at our own makers, with a council that lacks a book it really has. Where it has the book, the learner adds nothing (third row).
- **The learner alone is no better than the council at the folk.** Together they are, because they are wrong about different things.
- It pays most where it should: in pots of 15 big blinds and more the learner alone is ahead by 0.132 ± 0.009. The least it knows is after 10 hands: at the folk and `gut` it is behind there (-0.027 ± 0.008, -0.018 ± 0.010), and ahead from about 100 hands on.
- **How much of what is missing it finds:** about a tenth at the folk. The +17.6 to +44.8 bb/100 of the climb belong to somebody who knows the answers, so the most to hope for here is a small part of them.

## Step 2: does it win? (only if step 1 passes)

`room`, on cards nobody has played: B with the learner less B, priced, at `formula`, `amateur`, `learned`, `gut` and the folk's open people, and with two weak players among three strong strangers. The learner's prior then comes from all six practice crowds but `gut`, so `gut` stays a stranger; the folk's people of these tables aren't among those it practised on.

- **Worth going on:** +5 bb/100 in the mean of the exam's three, by 2.5 errors, and not behind at the folk by more than one error.
- **How "+5 by 2.5 errors" is read:** the figure itself is +5 or more, and it is at least 2.5 of its errors above nothing.

**Written at 13:37 UTC, before the first hand of step 2** (`step2.sh`, read by `step2.py`):

- **Two forms on the same cards and dice:** B, and B with `answers=0.5`. Our lab file (`five`'s tree, 60 card groups, one hour), not the real one.
- **Five weak ones:** 25 rounds of 8 sessions of 300 hands at each of the five kinds, 200 sessions a kind, people and cards that nobody has played (sessions from 100,000 on; cards 1,321,391 to 395). By the closed corrections' tables that gives an error of about 1.8 in the mean of three.
- **Two weak ones among three strong strangers:** at the exam's three kinds, with either of two strangers' files (the tree of `../alone/among_strangers/`, 10 and 40 card groups), 10 rounds of 10 sessions each, 600 sessions together (cards 1,321,396 to 398). **The rule: the mean of the six tables isn't behind B by more than one error.**
- **It passes only if all three hold:** +5 at the three, not behind at the folk, not behind among strangers. `gut` is shown and has no say. The first guess has never met `gut` or the exam's three; it has met other people of the folk.
- Read once, when every table is there. Practice on cards 1,321,388 and 389 only shows that it runs and how long it takes.
- **Nothing that sits an exam may have met the exam's own crowds.** The prior here never has.

**Not in this plan:** what a cheat could teach it. It learns from what players show, so it can be taught. The strikes come before any exam.

### Step 2's answer (read once, 19:21 UTC, when every table was there): it fails

`reading-step2.txt`; the rows are `rows-step2.tar.xz` (unpack, then `python3 step2.py FOLDER`). bb/100, B with the learner's half less B, the same cards and dice:

| | formula | amateur | learned | **The exam's three** | folk | `gut` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Priced (the rule's figure)** | -7.0 ± 2.6 | -3.3 ± 2.7 | +4.4 ± 2.1 | **-2.0 ± 1.4** | -1.3 ± 2.7 | +3.5 ± 4.0 |
| The chips | -8.4 ± 3.3 | -1.8 ± 3.7 | +3.6 ± 3.5 | | +2.8 ± 3.9 | -2.4 ± 5.6 |
| For size: B over the plain file, priced | +53.7 ± 3.5 | +24.0 ± 2.7 | +33.8 ± 2.2 | | +37.7 ± 3.5 | +77.5 ± 5.0 |

| The rule | What came out | |
| --- | --- | --- |
| +5 or more at the exam's three, by 2.5 errors | -2.0 ± 1.4 | **fails** |
| Not behind at the folk by more than one error | -1.3 ± 2.7 | holds |
| Not behind among strangers (six tables) by more than one error | +0.1 ± 0.3 | holds |

- **This is a clear no to the +5, not a lack of hands:** +5 lies five errors away. Whether the learner is really a little worse or just level isn't settled (1.4 errors).
- **The kinds don't agree:** behind at `formula` by 2.7 errors, ahead at `learned` by 2.1. With five kinds looked at, neither is a finding by itself.
- **It doesn't get better the longer it watches** (looked at after the reading, so no more than a hint). At the exam's three, priced, in hands 1 to 30, 31 to 100 and 101 to 300: -0.7 ± 2.0, -2.9 ± 2.6 and -1.9 ± 2.0 bb/100. If too little learning were the trouble, the last should be the best.
- **Bits were no forecast of blinds.** Step 1 said so beforehand: a big bet that comes up seldom counts for little in bits. It also said that the learner finds only about a tenth of what is missing at the folk, and that with all four kinds in the council the gain was only +0.011 ± 0.001. Why it loses at `formula` isn't known.

**What this doesn't show.** Our lab file played, not the real one. One form was tried at the table, half of the say. The climb's figures (+17.6 to +44.8 for somebody who knows the answers) stand: the answers are worth a lot, but this learner doesn't find the part that pays.

**What follows.** The learner isn't built further and no form of it goes to an exam. Other shares of the say aren't tried on these tables: picking one after this reading would be fishing. `answers=X` stays in the engine as a measurement's word that no agent's name can hold. Whoever tries again should first measure the thing that pays, namely how much our choice of a bet loses for want of the right answer, and not bits an answer. Cards 1,321,399 to 420 are unplayed.

## Choices that may hide something

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| One formula for everybody | A player who does something the formula has no word for | The bits with the true hand, crowd by crowd |
| The prior is one bell curve over crowds of our own | Real crowds may lie far outside | Every crowd is foretold by a prior that never met it; the learner is told how unlike crowds are |
| The range of a hidden hand comes from the types | Wrong ranges teach wrong answers | The same session learned with all cards known, beside it |
| Trained with the plain file in our chair | Our council bets more and bigger | Step 2 plays the council itself |

## Seeds

1,321,381 to 1,321,420 (registered by the manager): 381, 382 and 383 are the made-up players of training, of choosing and of the counted reading; 384, 385 and 386 the cards of the same; 387 the wide crowds; 388 to 390 practice; 391 to 398 step 2's cards; 399 to 420 not played. The folk's open people from the tuning seeds, `gut` from the tuning seeds 1,316,6xx, on table numbers nobody has used. The folk's sealed people are played by nobody.
