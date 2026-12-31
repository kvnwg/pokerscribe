# Sixteen different players in kind T, in place of six

**The plan was written on 31 December 2026, 12:13 UTC, before any card was dealt that counts.** $0, offline, our own programs only. It adopts nothing: what passes may go along in a next whole bot, and that bot's own exam decides.

**Like you're five.** Our bot has a small club of make-believe players in its head. When it meets somebody, it asks: who in my club plays like you? One corner of the club, called T, has sixteen chairs. We looked closely, and most of the sixteen are the same player in the same coat. So for that corner it is as if only six chairs were taken. We now put sixteen really different make-believe players there, and look whether the bot wins more.

## What is wrong with T today (step 1, done)

T holds 8 types learned from hands at small stakes and 8 from bigger ones (`types-small.bin`, `types-big.bin`). `examples/apart.rs` asks all of them about the same 48,308 decisions, so that a spot counts as often as it comes up (`results/step1.txt`). Of 100 moves, two of them would make so many otherwise:

| | Mean of all pairs | The most alike pair | To the nearest other one, mean | Different players of 16 |
| --- | --- | --- | --- | --- |
| **T today** | 6.4 | **0.05** | 1.6 | **7** |
| T drawn (the new one) | 13.5 | 2.7 | 4.4 | 16 |
| D today, 16 recorded people | 15.0 | 2.6 | 5.5 | 16 |
| D as `doubles=small` | 13.2 | 3.0 | 4.9 | 16 |

- "Different" means at least one move of 100 away from everybody counted before.
- **In each file the numbers 0, 1, 2, 4, 5 and 7 are one player** (0.05 to 1.2 moves of 100 apart). Number 3 (a careful raiser, 4 away) and number 6 (a caller, 7 away) are others. That makes three players a file, and the seventh of the table is the bigger stakes' number 7, a hair over the line.
- Over all spots and hands alike, seldom ones too, the six differ in 0.0 to 0.2 moves of 100, and the other two in 1.1 to 2.7. That is what the manager had found.
- The audit's two other files of types (the "odd" ones) have fallen together in the same way, so it is the fit and not a slip in one file.

**Two things to keep in mind.** T's types are averages of many people and stand in the middle. D's people are the most unusual ones of a crowd. With the new T there are 32 unusual ones and nobody in the middle. And the new T thinks with D's network, so T and D are no longer two different ways to learn from hands. Both could cost something, and the tables below would show it.

## What is built

The word **`types=drawn`**, off unless a name asks for it (`Trial::drawn_types`, `tests/drawn_types.rs`): kind T holds 16 people drawn from the smooth distribution that `doubles=small` draws from ([`../smooth_d/README.md`](../smooth_d/README.md)). They are the 16 most different of 283, drawn once with seed 1,322,101, fixed here before anybody looked at them. **It isn't drawn again if it turns out badly.** Nobody of them sits in D, with or without `doubles=small`. The exam's kit refuses the word until this page says that it passed.

## Step 2: bits a decision (about an hour)

How well do the four kinds together foretell what a player does, with the old T and with the new one, on the same moves (`bits.sh`, `bits.py`, 120 sessions for each of five kinds of weak player, read once)?

- **Passes if the average of the four kinds loses less than 0.010 bits more than today, with 2.5 errors on top.** It is the smooth D's bar, about 2 bb/100 by a rough rate. It only keeps out what does clear harm.
- Told beside it, deciding nothing: the same with `doubles=small`, T alone, and the three other kinds with no T at all.
- A practice evening of 24 sessions a kind comes first, on its own cards. It shows whether the reading works, and chooses nothing.
- The models are asked as they are. The council also corrects them towards what a player did (`pull=`), which makes models more alike. Only step 3 has that in it.

## Step 3: chips (the long one)

Our best bot's council with the new T against the same with the old one: the same cards, the same players, 300 hands a session (`free.sh`, `play.sh`, `read.py`). It is `next`'s council word for word, with its file and mend, but **without its planning** (`ahead=`, `trust=`), which takes five times as long. The thinking isn't in it either.

| | What is played | Passes if |
| --- | --- | --- |
| Weak tables | `formula`, `amateur`, `learned`, the folk's open people, `gut`: 1,008 sessions each | **1. The average of the five wins: more than 2.5 errors above 0.** 2. No kind is behind by more than 2.5 errors |
| Strong strangers | Five copies of `small` or of `second`, 1,008 sessions each | 3. The difference less 2.5 errors stays above -0.5 bb/100. 4. The council is open there in at most 1.1 times as many hands as with the old T |

- **`learned` and the folk are shown apart**, whatever the average says. They decide nothing by themselves: one kind has an error of about 1.
- **All four rules, or the word stays off.** Level is not enough here: today's T does no known harm, and a change that wins nothing isn't worth a new part.
- **What it can see:** the smooth D's swap had an error of 0.49 over the five weak kinds. If this one is alike, a true win of 1 bb/100 is found with a chance of about 0.3, one of 1.5 with 0.7 and one of 2 with 0.94.
- **Read once,** when all 63 rounds are there, and only if every weak kind has at least 900 sessions. `read.py` prints no figure before that. One practice round comes first, on its own cards, for the time and the spread.
- **Time:** the kit cuts everything into 63 rounds of 7 blocks of 16 sessions. The practice round says how long a block takes; from the first try I expect 4 to 5 minutes, so **about 30 hours on this one machine, or 16 shares of about two hours**.

## What this may cost, and what isn't seen here

| Choice | Possible cost | Who would notice |
| --- | --- | --- |
| Nobody in the middle of the crowd any more | Not known | Step 2, step 3 |
| T and D share one network and its mistakes | Not known. A player whom the network gets wrong has two kinds against him, not one | Step 3 at `formula`, `amateur` and `gut`, who don't come from it |
| Asking T takes longer: a network in place of a table | The try: 40 milliseconds a move against 31 | Step 3 prints it |
| Played without the planning and the thinking | A win could be larger or smaller with them | The next whole bot's exam |
| Somebody who knows the crowd and pretends to be one of it | Not measured here | The attackers' part of that exam |

## Seeds, 1,322,101 to 1,322,120

| Seeds | What for |
| --- | --- |
| 1,322,101 | The crowd |
| 102 | Step 1's hands |
| 103, 104 | Bits, practice and counted |
| 105 | Chips, practice |
| 106 to 110 | Chips, counted, the five weak kinds in the order formula, amateur, learned, folk, `gut` |
| 111 | Chips, counted, strong strangers |
| 112 to 117 | Held |
| 118 to 120 | Trying programs out, never counted |

Weak players come from the open ranges only, on evenings that nobody has played: the exam's tuning seed 1,316,671 (`gut` too) and the folk's open people of 1,317,859, all from session 300,000 on. The folk's sealed people and the held-out tables play nowhere.
