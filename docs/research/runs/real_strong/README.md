# Our bot looks at real strong players

**Like I'm five:** A very good poker robot, Pluribus, once played 10,000 hands against five of the best people. Somebody wrote every hand down, with all the
cards. We never played against them. But we can sit our bot behind each chair and ask it three things. Do you think these players are bad? (They aren't.) Can
you guess their cards? Can you guess what they do next? If our bot thinks they are bad, one of our sentences is wrong. If it guesses badly, we learn how far
our pretend players are from real ones.

**State, 26 December, 16:20 UTC: question 1 is read. Its answer is yes, our council takes real strong players for weak ones now and then.** Questions 2 and 3 are next. $0, on
this machine.

| Question | Answer |
|---|---|
| 1. Does the council take real strong players for weak ones? | **Yes.** It is open against the five professionals in 7.5% of the hands and against Pluribus in 4.3%. But it would play another move at only 1 decision in 180 |
| 2. How well do we guess their cards, and is 20% "any hand" right for them? | not read |
| 3. How well does our file foresee their moves? | not read |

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
- The same figures at our own tables come next. They need the seeds asked for below.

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

Practice: 1,319,495 (never counted). The tables of ours need five fresh seeds for the cards, asked for below; the weak players come from the tuning range (1,316,700).
The real hands need none.

**QUESTION to the manager:** may the five tables use 1,319,501 to 1,319,505 of my own block (copies, outside bot, formula, amateur, learned)? They are free. Until the
answer only the real hands are looked at.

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
