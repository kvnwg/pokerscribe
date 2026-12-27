# Our bot looks at real strong players

**Like I'm five:** A very good poker robot, Pluribus, once played 10,000 hands against five of the best people. Somebody wrote every hand down, with all the
cards. We never played against them. But we can sit our bot behind each chair and ask it three things. Do you think these players are bad? (They aren't.) Can
you guess their cards? Can you guess what they do next? If our bot thinks they are bad, one of our sentences is wrong. If it guesses badly, we learn how far
our pretend players are from real ones.

**State, 26 December, 17:55 UTC: all three questions are read, at the real hands and at five tables of ours.** Real strong players aren't copies of us and aren't weak: they stand a good third of the way between. **The outside bot's table is the best copy of them we have:** by all three questions it is as far from us as
Pluribus is. The five others are a bit further. $0, on this machine.

| Question | Answer |
|---|---|
| 1. Does the council take real strong players for weak ones? | **Yes.** It is open against the five professionals in 7.5% of the hands and against Pluribus in 4.3%. But it would play another move at only 1 decision in 180 |
| 2. How well do we guess their cards, and is 20% "any hand" right for them? | **20% is too little.** On the river 35% guesses better, by 6 errors at Pluribus and 18 at the five others. **In chips it lost, so 20% stays:** [DOUBT.md](DOUBT.md). Pluribus's cards are as hard for us to guess as the outside bot's, the five others' a little harder |
| 3. How well does our file foresee their moves? | It gives Pluribus's real kind of move 58% and the others' 52%, where it expects 88%. Pluribus is about as far from our file as the outside bot, the five others further |

## Question 1: yes, it opens against them

**In plain words: our council looks at some of the best players in the world and thinks "beginner" now and then.** It then still plays nearly every move as our file does.
So the sentence "it does nothing among strong players" is wrong, but "it does little" is right.

Share of hands in which the council is open against somebody, 92 sessions, 10,000 hands, all six chairs. The line was 3%:

| Against | It sees cards turned up | It sees every showdown |
| --- | ---: | ---: |
| Pluribus | 4.31% ± 1.09, on the line | **7.09% ± 1.20, above** |
| The five others together | **7.47% ± 1.09, above** | **10.51% ± 1.09, above** |
| Decisions at which it is open | 2.61% ± 1.09, on the line | 3.95% ± 1.09, on the line |

(The errors here are the rule's, never under 1.09. Counted by days they are 0.2 to 1.2.)

Beside it, without a rule:

| | It sees cards turned up | It sees every showdown |
| --- | ---: | ---: |
| Decisions at which another move could come out | 0.56% ± 0.05 (1 in 180) | 0.83% ± 0.07 (1 in 120) |
| The chance of another move, over all 91,356 decisions | 0.25% ± 0.03 (1 in 400) | 0.39% ± 0.04 (1 in 260) |
| Their play alone says "surely unlike us": Pluribus | 8.9% ± 2.2 | 13.8% ± 2.8 |
| The same, the five others | 15.5% ± 1.1 | 20.7% ± 1.4 |
| Left in an account at the end (it starts at 7.5), Pluribus | 8.3 ± 1.0 | 8.1 ± 1.0 |
| The same, the five others | 6.0 ± 0.3 | 5.8 ± 0.3 |

| Gave away by the council's book, less what they won by better moves, big blinds in 100 hands of a player | Cards turned up | Every showdown |
| --- | ---: | ---: |
| Pluribus | +1.39 ± 1.01 | +1.62 ± 1.00 |
| The five others | -0.58 ± 0.38 | -0.52 ± 0.44 |

- **It opens early and stays about level.** Against the five: 6.6% in hands 1 to 50, 8.5% to 100, 8.2% to 150, 5.8% later (cards turned up). With every showdown seen it grows: 8.9, 10.9,
  11.9, 16.9%.
- **What lets it in:** the play of a real strong player sometimes looks more like one of our models of weak players than like our file. By that alone the council would be open twice
  as often. The account shuts about half of it, but not at once, for everybody starts with a credit of 7.5 big blinds.
- **They don't pay for it.** By the council's own book the five gave away nothing, and Pluribus nothing that is clear of luck.
- **What it costs in chips isn't known.** These hands can't say it. It can't be much: the council's move differs from the file's about once in 400 decisions, and an account that isn't
  refilled runs out.
- **A check:** at all 1,673 showdowns our rule for who has to show agrees with the cards that were turned up. All 10,000 hands end with the stacks that were written down.

**Beside our own tables** (sessions of the same lengths, 10,000 hands each, the council behind our file's chair, cards turned up; in brackets with every showdown seen):

| Table | The council is open against a player | Their play alone says "surely unlike us" | Another move could come out | They gave away, big blinds in 100 hands |
| --- | ---: | ---: | ---: | ---: |
| Five copies of our file | 0.04% (0.03%) | 0.04% | 0.03% of decisions | +0.14 ± 0.10 |
| **Pluribus** | **4.3% (7.1%)** | 8.9% | **0.56%** for all six | +1.39 ± 1.01 |
| **The five others** | **7.5% (10.5%)** | 15.5% | | -0.58 ± 0.38 |
| The outside bot | 4.2% (5.4%) | 7.9% | 0.30% | -0.85 ± 0.35 |
| Learned from real people | 51.9% (55.2%) | 68.2% | 5.1% | +4.42 ± 0.92 |
| Formula | 71.2% (75.4%) | 82.0% | 7.8% | +7.18 ± 1.09 |
| Amateur | 72.6% (74.9%) | 86.3% | 7.1% | +10.55 ± 1.63 |

So against real strong players the council is open about a tenth as often as at a weak table, and it moves about a tenth as much. **It treats Pluribus as it treats the outside bot** (4.3% and 4.2%), and there we know the price in chips: next to nothing (`../exam/next/RESULTS.md`).

## Question 2: 20% "any hand" is too little for them

**In plain words: when a real strong player reaches the last card, we guess their hand less than twice as well as somebody who guesses nothing.** Our thinker says "one time in five they have
just anything". Against these players it would guess better if it said "one time in three".

Bits by which the guess beats "any hand" (1 bit: twice as likely), by the share of "any hand" in it, on the same spots. In brackets the errors ahead of 20%:

| | Spots | 0% | 5% | 10% | **20% (today)** | **35%** | 50% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **River, Pluribus** | 813 | -1.00 | 0.39 | 0.62 | 0.81 ± 0.08 | **0.91 (+5.8)** | 0.90 (+2.9) |
| **River, the five others** | 4,259 | -1.41 | 0.15 | 0.42 | 0.65 ± 0.04 | **0.77 (+18)** | **0.78 (+11)** |
| Turn, Pluribus | 1,137 | -0.25 | 0.66 | 0.81 | 0.92 ± 0.06 | 0.94 (+1.8) | 0.88 |
| Turn, the five others | 5,881 | -0.76 | 0.38 | 0.57 | 0.72 ± 0.03 | 0.79 (+13) | 0.76 (+3.6) |
| Flop, Pluribus | 1,576 | 0.63 | 1.06 | 1.11 | 1.12 ± 0.04 | 1.05 | 0.92 |
| Flop, the five others | 7,894 | -0.08 | 0.67 | 0.79 | 0.86 ± 0.02 | 0.85 | 0.77 |

- **By the rule 35% is a candidate,** at both, and 50% at the five others. The gain is 0.09 and 0.13 bits. It was then tried in chips on fresh cards, and lost: -0.17 ± 0.03 at the two strangers ([DOUBT.md](DOUBT.md)). A better guess needn't win more.
- **The doubt should grow with the hand.** On the flop 20% is right, on the turn a little more, on the river 35% to 50%. Every move we read wrong adds to the error.
- **Never no doubt at all.** Without it the guess is worse than "any hand" on the river: it is sure of the wrong hands.
- **The council's guess** (its models by what it believes of them), where it is open and sees the cards turned up: ahead of 20% on the river at the five others by **+0.48 ± 0.13** bits
  (309 spots, 3.6 errors), with 20% on top +0.39 ± 0.13 (3.0). At Pluribus +0.57 ± 0.58 on 25 spots, which says nothing. Turn and flop: no difference by 3 errors. By the rule it is a
  candidate too. In chips at weak tables it has been tried (`../council_river/`): +0.41 ± 0.06 for a thinker that `known` has since beaten.

**Beside our own tables** (river, 2,800 to 4,400 guesses each; the errors are 0.02 to 0.06):

| Whose hands | 5% | 20% (today) | 35% | 50% | Promised less brought, at 5% |
| --- | ---: | ---: | ---: | ---: | ---: |
| Copies of our file | 2.97 | 2.78 | 2.55 | 2.27 | -0.31 |
| **Pluribus** | 0.39 | 0.81 | **0.91** | 0.90 | 2.24 |
| **The five others** | 0.15 | 0.65 | 0.77 | **0.78** | 2.42 |
| The outside bot | 0.59 | 0.97 | **1.04** | 1.00 | 2.04 |
| Formula | -1.20 | -0.31 | 0.01 | 0.17 | 4.02 |
| Amateur | -0.98 | -0.14 | 0.16 | 0.30 | 4.05 |
| Learned from real people | -1.62 | -0.56 | -0.17 | 0.04 | 4.59 |

- **A better guess isn't more chips, and here there is a warning.** At all three weak tables 35% and 50% guess better too. But in chips, with `known=0.01`, a change of the share was worth
  nothing there: 5% was level with 20% (`../strong_guess/`), and under the council a little behind at one table (-0.23 ± 0.04, `../council_river/`). At the outside bot's table *less* doubt won
  (+0.26 ± 0.06). So I expect little from 35% in chips. More than 20% has not been tried with `known`.
- **The outside bot's row looks like Pluribus's** (its river has 4,829 spots, 35% ahead of 20% by +0.069 ± 0.006). So whoever tunes the share on the outside bot tunes it on a fair copy of Pluribus, and on somebody a little easier to guess than the five others. And it is the plainest warning of all: at this very table
  35% guesses better, and the lab's chips liked 5%.

## Question 3: our file is much too sure of what they do

Chances our file gave to the kind of move really made (fold or check, call, raise), with the hand really held. Bits, 0 is perfect; the percentage is the same said as a chance (the
geometric mean):

| | Decisions | It gave the real move | It expects, if they played as it does | Missing |
| --- | ---: | ---: | ---: | ---: |
| **Pluribus, all streets** | 15,169 | -0.78 (58%) | -0.19 (88%) | **0.594 ± 0.019** |
| Before the flop | 10,299 | -0.49 (71%) | -0.11 | 0.376 ± 0.018 |
| Flop | 2,317 | -1.33 (40%) | -0.38 | 0.952 ± 0.056 |
| Turn | 1,513 | -1.51 (35%) | -0.33 | 1.179 ± 0.077 |
| River | 1,040 | -1.43 (37%) | -0.33 | 1.107 ± 0.088 |
| **The five others, all streets** | 76,187 | -0.95 (52%) | -0.19 (88%) | **0.757 ± 0.009** |
| Before the flop | 51,401 | -0.78 (58%) | -0.11 | 0.670 ± 0.011 |
| Flop | 11,760 | -1.22 (43%) | -0.35 | 0.871 ± 0.024 |
| Turn | 7,681 | -1.37 (39%) | -0.34 | 1.034 ± 0.032 |
| River | 5,345 | -1.29 (41%) | -0.34 | 0.950 ± 0.036 |

With the size of a raise as well, 1.02 bits are missing at both (± 0.02 and 0.01).

- **Pluribus is nearer to our file than the professionals are,** and that comes from before the flop alone. After it Pluribus is a
  little further, if anything (turn 1.7 errors, river 1.7).
- **This is no school report.** Two strong players can both be right and do different things. It says how far our file is from being able to read them.

**Beside our own tables,** bits missing at a decision, all streets (errors 0.002 to 0.019):

| Copies of our file | The outside bot | **Pluribus** | **The five others** | Amateur | Formula | Learned from real people |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.00 | 0.55 | **0.59** | **0.76** | 1.82 | 1.90 | 2.08 |

- **The real strong players stand between a copy of ours and our weak players,** a good third of the way. **By the rule Pluribus is about as far from our file as the outside bot** (2.1 errors apart, 2.5 needed), **the five others are further** (17 errors).
  So the outside bot's table is the best copy of them that we have, and where a rule weighs our tables, that one should count for real strong players.

## What is looked at

- **The hands:** `data/pluribus` of the public set uoftcprg/phh-dataset (MIT licence): 10,000 hands in 92 sessions on 67 days, six players, 100 big blinds deep,
  every card known. `programs/hands.py` turns them into one line a hand. All 10,000 are played again by our rules, and the stacks at the end must come out as written (split pots
  to less than a chip, for the dataset cuts chips in two).
- **No names.** Player 0 is Pluribus, 1 to 5 are the others by their chair. Every figure is for Pluribus or for the five others together. The hands and the rows stay on
  this machine; only tables come here.
- **These are observations.** What a strong player did is no label of good play. Nothing learns from these hands, and no version is chosen by them alone.
- **Our bot:** the file is big-tree with `never-all-in+near-all-in+tiny-first`, the council word for word the one in `../council/FROZEN_TINY_FIRST.md` (price 0.06, credit 7.5).
  **`patch=` is left out** (`../council/FROZEN_BIG_RAISES.md`), for its file isn't on this machine. It only changes answers to very big raises before the flop.
- **The council sits behind all six chairs in turn**, keeps its notes over a session's hands in their order and begins anew at the next. It sees what a player there sees.
  There are two versions: *turned up* (only cards really shown at a showdown) and *all seen* (every hand at a showdown, as at our own tables).
- **Beside them, tables of ours** with sessions of the same 92 lengths, our file in chair 0 and the council behind it: five copies of our file, five outside bots, and
  the three weak kinds. Their seeds are below.

## The rules, written before the first figure

Each figure is read once. Errors: question 1 by days (two sessions of a day are one), questions 2 and 3 by hands.

**1. Does it take them for weak?** Three figures: the share of hands in which the council is open against Pluribus, the same against the five others, and the share of
decisions at which it is open. Each in both versions, so six. The line is 3%.
- **Yes** if one of the six less 1.645 errors is above 3%. Then the sentence "it does nothing among strong players" is wrong.
- **No** if all six plus 1.645 errors are below 3%.
- **On the line** otherwise.
- An error is never taken smaller than one session in 92 (1.1%), so that "it never happened" isn't read as "it can't happen".
- Beside it, without a rule: how often another move would come out, how often a player's play alone says "surely unlike us", what the accounts hold, what the players
  gave away by the council's book, and all of it by part of the session.
- Six figures have more than one chance to say "yes" by luck: up to about 1 in 10 if the truth is right on the line.

**2. How well do we guess their cards?** At the start of each street in a pot of two, both players' hands are guessed as the thinker does. The score is in bits: how much
more likely the guess made the real hand than "any hand" does (1 bit is twice, 2 bits four times). The river counts; turn and flop stand beside it.
- **Another share** (0, 5, 10, 35 or 50%) is better than 20% if its score is higher by 3 errors on the same rivers. The same for **the council's guess** (its models by
  what it believes of them, alone and with 20% of any hand) where it is open. What is better becomes a candidate and is tried in chips on fresh cards, nothing more.
- **How far they are from our file:** the bits our reading promises less the bits it brings, at 5% "any hand". *Nearer* or *further* than the outside bot if the two differ
  by 2.5 errors, *about as far* otherwise.

**3. How well does our file foresee their moves?** The chance it gave to the kind of move really made (fold or check, call, raise), with the hand really held, in
bits, by street. 0 is perfect. Beside it the same with the size of a raise (small, middle, large, very large).
- **How far:** the bits that the file expects to miss less the ones it misses. Again nearer, further or about as far as the outside bot, by 2.5 errors, over all streets.
- **Of two files** one foresees better if it is ahead by 3 errors over all streets. `five` gets the same figures when it is there.
- A chance below 1 in 1,000 counts as 1 in 1,000, and a hand below 1 in a million as that. Otherwise one odd hand decides.

## What 10,000 hands can and can't show

- **Questions 2 and 3 are sharp.** By the practice hands there are about 1,500 rivers in pots of two and 80,000 decisions. A share that is better by 0.04 bits, or a file by 0.05, is found.
- **Question 1 is blunter.** The sessions last 3 to 292 hands, 109 on average. Our exams last 300. A council that opens only late is seen seldom.
- **It is one robot of 2019 and one circle of professionals**, all with 100 big blinds, who knew whom they were playing. It isn't "all strong players".
- **Nothing here is measured in chips.** A better guess of the cards needn't win more.

## Seeds

| | |
| --- | --- |
| 1,319,495 | Practice, never counted |
| 1,319,501 | The cards of the table with five copies of our file |
| 1,319,502 | Five outside bots |
| 1,319,518 | The outside bot straying, practice for [DOUBT.md](DOUBT.md), never counted |
| 1,319,503, 1,319,504, 1,319,505 | Formula, amateur, learned; the players come from the tuning range (1,316,700, tables 0 to 91) |

The manager gave them out of the block "one-bot" on 26 December, 15:30 UTC, before their use. The real hands need none.

## Checks

- `engine/crates/exam/src/recorded.rs`, eight tests (`tests/recorded.rs`): a hand comes back as it was written; the rule for who shows; nobody behind a chair sees a
  hidden card (hands with other hidden cards give the same notes); the scored guess with 20% is the thinker's own guess, hand for hand; a file foresees its own moves as
  well as it expects.
- A player who throws the cards away unseen is new in the engine (`View::with_mucked`). The arena's own matches never do it, so nothing changes there.
- Practice on 160 hands of each: among copies the council never opens. Against the formula's players it is open in about 70% of the hands.

## How to run it

```
python3 -I programs/hands.py PHH_DATASET real.jsonl
real_strong look --hands real.jsonl --over over:streets=river@blueprint:FILE --council council:FILE&... --foresee blueprint:FILE > real_look.jsonl
python3 -I programs/read.py 1 DIR        # one question at a time
```
