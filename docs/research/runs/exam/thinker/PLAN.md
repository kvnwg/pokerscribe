# The plan: an exam for a bot that thinks (26 December 2026, a proposal for the owner)

**Status: being rewritten, not for a decision yet (26 December, 02:55 UTC).** The check on our real best file came out against the plan's own condition (rule 9 in `README.md`: the "known bad" bot wins there, by chips too), and the review's first page asks for five changes, all of which are right. What stands below is the draft as the review read it. No rule of the exam has changed. How the way of counting works and what the trial showed: `README.md`.

## In plain words

A bot that thinks is our file plus some moves that it changes. We let it play, and each time it changes a move, the hand is played on from there about a thousand times both ways with the quick file. The differences, added up, are on average exactly what the thinking wins. That needs 20 to 50 times fewer hands than today's way, so a thinking bot can sit an exam **as strict as a file's** for **about $4 to $10, attackers not yet included**. Today's exam could only be strict with it for hundreds of dollars.

**I recommend it, if the check on the real file comes out as it must.**

## What one exam costs

Both tests together. "Truly better by" means everywhere, among strong files and at the weak tables. The hands are those that let such a bot through 8 times out of 10, the limits and the other seating included. The first price is for 1.58 core seconds of thinking a hand (the old searcher on the old full-size file), the second for 0.6 (full search on `big-tree`, as `claude/search-road-1` measured it).

| The bot is truly better by | Hands at each of the 7 tables with one seat of it | Core hours a table | Hands at each of the 4 tables with five of it | Core hours a table | Everything: core hours | Dollars |
| --- | --- | --- | --- | --- | --- | --- |
| 1 bb/100 | 93,000 | 20 | 56,000 | 61 | 387 | $14.14, or $5.37 |
| 2 bb/100 | 24,000 | 5.3 | 24,000 | 26 | 143 | $5.21, or $1.98 |
| 3 bb/100 | 13,000 | 2.9 | 13,000 | 14 | 78 | $2.84, or $1.08 |
| 5 bb/100 | 8,400 | 1.8 | 5,000 | 5.5 | 35 | $1.28, or $0.48 |

- **The 7 tables:** five of `big-tree`, of the small stranger, of our second stranger, of the outside bot; `formula`, `amateur`, `learned`. **The 4 tables:** each of the four strong files alone among five of the new bot. There five seats think, so a hand costs five times as much.
- 64 cores do 387 core hours in 6 hours and 143 in 2.2. A free machine with 4 cores needs about 4 days and 1.5 days.
- The file's own exam (about $2, millions of quick hands) and the machine's start come on top, and the attackers.

**Nobody knows beforehand how good a bot is, so one size is fixed: 100,000 hands a table, 30,000 with five of it.** 285 core hours, **$10.44, or $3.96** at the faster thinking. How many of 100 such bots get through:

| Truly better by, strong files and weak tables | 0 and 0 | 1 and 1 | 2 and 2 | 3 and 3 | 1 and 0 | 2 and 0 | 0 and 2 | 3 and -3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **A. As strict as for a file, everywhere** | 0 | 56 | 93 | 100 | 54 | 91 | **12** | 0 |
| **B. The same, but with five of it at the table the limit stays at 3, as for a searcher today** | 0 | 98 | 100 | 100 | 93 | 97 | **95** | 0 |

**This is a real choice.** With five of it at the table the error is large (0.7 over the four files together), because five seats think and all five bring noise. Under A a good bot is then often refused for noise alone, above all one that helps only against weak players. A plain file doesn't have that trouble: it plays millions of hands there. Three times the hands at those tables would cost $21.68 and still let only 37 of 100 through at "0 and 2".

**I recommend B.** The other seating can only refuse, never adopt. What passes between a strong file and the bot is measured first at the tables with one seat of it, with a small error and the narrow limit; the other seating is the second look at nearly the same thing. The price of B: a bot that loses between 0.75 and 3 only when five of it sit together could get through. The figure would stand on the page.

## The attackers, when the bot in all five seats thinks

- **Who sits:** the attacker alone against five of the thinking bot, as today. He knows the bot's chances with every hand, its thinking included. So he plays otherwise than against the plain file.
- **What is counted:** both kinds of changes on the way, those of the five seats and his own. Each is played on with the plain file in the five seats and with the attacker who knows the plain file. The sum is what he wins more from the thinking bot than from its file. On small games this is exact to the last digit.
- **How it is judged:** to that is added what he wins more from the file than from the fixed file R+, out of the file's own exam. The total, errors included, must stay **under 10 for fcpa6 and under 20 for wide-T, as today.** The early looks stay.
- **It is the dearest part:** five seats think, he asks the bot about every hand he might face, and his own hand can't be averaged away.
- **OPEN: hands and price.** fcpa6 plays tonight, wide-T on a helper's machine.
- He is no cleverer than today. "Passed the attackers" stays a sentence about these two.

## What would change in the exam's rules

Each line needs the owner's yes. **All of it is for bots that think. Nothing changes for a plain file.**

| | Today | New |
| --- | --- | --- |
| **1. What decides** | Chips alone | The changed moves, played on both ways |
| **2. The limits** | A searcher may be 3 worse at a kind of weak player and 3 among strong files, in both seatings | 2 and 0.75, a file's limits. **Stricter**, because it can be paid now. With five of it at the table: 0.75 (A) or 3 as today (B) |
| **3. The planned error** | 1.25 a test is enough for a searcher | 0.25 to 0.4, by the size above |
| **4. Two steps** | The new bot is held against today's best and R+ on the same cards | First its file against them, as today; then the thinking against its own file. The two are added, errors included |
| **5. A look into the weak players' chances** | Forbidden on the seeds that judge | The counting program may look, the bot never. Without this yes it still works, with about 1.9 times the hands at the weak tables |
| **6. Small pots** | Every hand counts once | A small pot is looked at less often and then counts more. The average stays the same |
| **7. A bot with a clock** | Not said | Refused: it must think a fixed number of rounds, or the same exam gives other moves on another machine |

**What stays:** 2.5 errors in test 1 and again in test 2 on fresh cards; strangers at 2 with both tests together; the same strong files, the same three kinds of weak players, new players every 300 hands; the other seating, which can only refuse; the attackers' limits; R+ as the fixed file; each judging seed used once; BR6 not for a searcher; adoption only on the owner's word.

**The exam checks itself every time, and says nothing if one of these fails:** the file under a second name reads exactly 0; the bot that beats only its copies is refused; the bot broken on purpose is refused; the bot asked about all hands says the same for its own; a quick searcher agrees with its chips within 3 errors.

## What could still be wrong with this way of counting

1. **It hasn't caught the bot that beats only its copies yet. OPEN.** On the lab file that bot wins among strangers too, by the chips as well, because a file with 10 card groups leaves so much to repair. `big-tree` among five of the outside bot is being played (rule 9 in `README.md`, written before the play). It must come out clearly below 0. **If it clearly wins there, this plan falls.**
2. **A bug that only real thinking shows.** The four rows that chips can check sharply use quick bots. With real search the chips are too noisy: four of six such rows are within 1 error, two are about 2 away, on opposite sides. Two rows with quick searchers play tonight to settle it (rule 8).
3. **A few big pots carry most of the noise.** In 5,000 hands the ten largest changes held about 70% of it. In a short run the error itself is then uncertain, and a win can hang on two hands. So the size above shouldn't be cut much, and the page of an exam must name its largest hands.
4. **The prices come from small files.** On `big-tree` one hand may spread more or less than on the lab file. Half or double is possible. The rows of `claude/search-road-1` will say.
5. **Looking less often at small pots** is tested code, but the saving of about half is worked out from hands already played, not yet played itself.
6. **Others who remember.** Nobody at today's tables does. If a council sits there one day, one more term is needed (`README.md`, "Opponents who remember").
7. **Search and council in one bot.** The council remembers and changes moves too, so the question is then "council with search, minus council". Part 4 of the trial shows how noisy that is. **OPEN.**

## What I need

A yes or no to the seven lines of the table, and A or B for the other seating, once the open points are filled in. Nothing paid starts from here.
