SEARCH REVIEW 1: the new leaf values are right and nothing peeks. Four things throw away what search should win: the turn's shortcut, too few draws, the file's stacks after a foreign bet, and stops that are too loose. All four are cheap to mend before the first counted hand. Then the plan needs a reading rule and the attackers

**News, 01:30 UTC, for whoever picks the turn's setting now:** the rule in `programs/settings_rule.md` ("at most 0.5% worse than the full solve on 20 turns, `search quality --checks a`") **can't see what the turn's shortcut costs.** That check plays every setting against one solved opponent who stays as they are, and so never uses what a setting leaves
open. On six lab turns the finer shortcut is 0.0 behind the full solve there, and 0.8 ± 0.2 behind when the opponent may answer. Section 8 has the table and what to do. (At 01:20 I wrote that even `48/16/c200` with the loose stop would pass. That was one turn. On six it fails.)

**The full page, 00:59 UTC.** It replaces the warnings of 23:40 and 00:17.

By the independent reviewer, 26 December 2026. State of the branch: `9105f4edc`, 00:29 UTC. $0. ± is one standard error. "Gives up" is what a perfect opponent wins from the play, in % of the pot. My lab file has 20 card groups, the plan's have 60 and 200.

**In one sentence:** the idea is sound, the code does what it says, and the plan now asks the right question with the right bot in the seat; but as it stands today the searcher plays with its brake on.

## 1. What to mend, the worst first

| # | Fault | How much | Mend |
| --- | --- | --- | --- |
| 1 | **The turn's shortcut** (`live-turn=`) stops at the river card. It costs a good part of what search repairs on the turn | `48/16/c200` gives up 2.7 ± 0.3, the turn solved to the end 0.6 ± 0.0, the file 8.9 ± 1.5 | Solve the turn to its end if the clock allows (4.4 s on 4 cores here). If not, `48/16/s60` or finer **with the finer stop of fault 4**. Practice hands will show what each adds to your 0.6 s a hand |
| 2 | **Too few draws** (`98/2/c200`). You took this out at 23:50 after my first warning. It belongs in the crate's page, the tests and the default too | 5.6 ± 0.7 against 2.5 ± 0.4 for `98/8/s60`, in the same time | About 70 draws a cell or more. Table in section 3 |
| 3 | **After a foreign bet size the leaf plays with the file's stacks**, not the real ones | 0.6 ± 0.1 on 16 flops with a foreign size. 0.9 ± 0.1 where the depth is off by more than half. Section 4 says how often that is | `review/real_chips.patch`. It costs no time. A sketch: tried with equal stacks only |
| 4 | **The solves stop too soon.** The turn stops at 2% of the pot, the flop at 1%. That was right when a turn took 20 s. The shortcut takes 0.2 s | A stop at 0.4% on the turn wins back 0.7 ± 0.1 for 0.15 s. A stop at 0.3% on the flop wins back 0.3 ± 0.05 at each of four settings, for under 0.1 s | A stop by name (`stop=`). Today no name can say it |
| 5 | **No reading rule yet, and no attacker** in the plan | | Section 5 |
| 6 | **Seconds by kind of pot.** Limped pots have six to eleven times as many ends as reraised ones | One flop each: `98/8/s60` takes 0.4 s in a reraised pot, 1.3 s in a raised one, **4.3 s** in a limped one. `490/8/s200` 1.5, 5.7 and **14.4 s** | The rule "at most 1.5 s a flop" should name the limped pot. Report half, 95 of 100, 99 of 100 and the slowest, not a mean. Your 1.3 s a decision on one core of a free machine, with `big-tree` itself, is very good news, but it is a mean among copies |
| 7 | A leaf whose betting the file can't follow is **checked down in silence** | 0.2 to 1.4 of 100 leaves on our file. On the outside bot's file nobody has counted | Print the count in every row. The solver already has it (`equity_leaves`) |
| 8 | "All partners" can't be asked for by name: `0` is refused | small | Let `0` through, the code can do it |

## 2. What is right

- **The values.** I wrote a second walk that knows only the rules and the file's strategy. 1.1 million single values on 6 flops: the largest difference is 0.00002 of the pot. The table over all 2,352 turns and rivers is the plain mean of them, to 0.0013 (that is the three made-up draws).
- **No peeking.** I changed the others' hands, the cards to come, and our own hand. Ranges, classes and every table stay the same, bit for bit, on all 6 flops. The draw's seed is made from the open cards alone.
- **Cards that can't be** are left out pair by pair, and every turn card comes equally often.
- **The guess goes in once,** in the solve, not again behind the leaf. Your answer 4.3 is right.
- **The counting** (`exam/thinker`): the formula is right. It needs a file, cards and opponents without memory, and here all three are so. I read it and its tests, I didn't run it.
- Your judge and your candidates draw different cards. I looked, because the same ones would have flattered `490`.

## 3. How the error falls with the number of drawn cards

Six flops of reraised pots, judged with **every** turn and river and every pair of hands. Error: one hand's value against the other's whole range, in % of the pot.

| Cards drawn, every partner | 49 | 98 | 196 | 490 | 980 |
| --- | --- | --- | --- | --- | --- |
| Error of a value | 3.3 | 2.4 | 1.8 | 1.0 | 0.7 |

**It falls with the square root of the number of cards**, as I expected. Four times the cards, half the error. **But the cards aren't the problem, the partners are.** With 98 cards the error is 2.4 with every partner, 7.4 with 8 and 11.4 with 2.

| Setting | Gives up | Draws a cell, about | Seconds, 4 cores |
| --- | --- | --- | --- |
| The best such leaves allow | 0.3 | all | |
| `490/8/s200` | 1.6 ± 0.1 | 90 | 1.8 |
| `98/32/s200` | 2.0 ± 0.2 | 70 | 1.3 |
| `98/16/s60` | 2.3 ± 0.5 | 400 | 0.6 |
| `98/8/s60` | 2.5 ± 0.4 | 200 | 0.4 |
| `98/8/s100` | 2.7 ± 0.2 | 70 | 0.5 |
| `98/8/c200` | 3.7 ± 0.5 | 18 | 0.7 |
| `98/8/file`, the file's own groups | 4.0 ± 0.4 | | 0.4 |
| **`98/2/c200`** | **5.6 ± 0.7** | 4.5 | 0.5 |
| The file, no search | 9.7 ± 1.7 | | |

- **Pots raised once say the same** (three flops, judged with 490 cards only, so all a little too high): `98/2/c200` 6.4 ± 1.2, `98/8/s60` 2.6 ± 0.3, and with the finer stop `98/8/s60` 2.4 ± 0.4, `98/32/s200` 1.9 ± 0.4, `490/8/s200` 1.4 ± 0.4. The file 13.8 ± 4.0.
- **My pick:** `98/8/s60` with the finer stop where the clock presses, `98/32/s200` or `490/8/s200` with it where it doesn't. Your own rule on the real file has the last word.
- **The best of four noisy values is too high,** as feared: by 0.9% of the pot at `98/2/c200`, by 0.2 at `98/8/s60`, by 0.0 with 490 cards and all partners. So it doesn't "mostly drop out" with two partners (your answer 9.1). With 70 draws a cell or more it does.
- Classes by spread (`s`) or by cards (`c`): no difference at 200. 60 classes of one bad flop gave up 4.5, 200 never more than 2.5.
- **Your judge has a floor.** 490 cards call even the exact values 0.9 ± 0.0, because the judge plays against its own luck too. So all figures on your page are about 0.6 too high. The order of the settings isn't touched.

## 4. The turn, and the leaves after a foreign size

Six turns (reraised pots and pots with a bet on the flop). The judge solves the turn and every river exactly. Then one player's turn play is held fast and all the rest is free. What that player loses is what the setting gives up. This judge doesn't use the leaf model at all, so it is stricter than the flop's.

| On the turn | Gives up | Against the full solve | Seconds, 4 cores |
| --- | --- | --- | --- |
| Solved to the end, stop at 2% (the old way) | 0.6 ± 0.0 | | 4.4 (0.4 to 7.4) |
| `48/400/s200`, stop at 0.4% | 1.1 ± 0.2 | +0.5 ± 0.2 | 1.2 |
| `48/16/s60`, stop at 0.4% | 1.4 ± 0.2 | +0.8 ± 0.2 | 0.3 |
| `48/16/s60`, stop at 2% | 2.1 ± 0.3 | +1.5 ± 0.3 | 0.2 |
| **`48/16/c200`, stop at 2%, the first setting** | **2.7 ± 0.3** | **+2.1 ± 0.3** | 0.3 |
| The file, no search | 8.9 ± 1.5 | +8.3 ± 1.5 | |

- **Your own rule (at most 0.5 worse than the full solve) says no** to every form of the shortcut with a stop at 2%. The finest form sits right on the line.
- About 0.5 is the price of the model itself: it takes both players to go on like the file at the river. In truth the searcher thinks again there. The rest is the stop and the draws, and both can be mended.

**Foreign sizes.** 800 flops of two, 100 at each open table. How many leaves have another depth (stack over pot) in the file's line than in the real hand:

| Table | off by over 10% | by over 25% | by over 50% | no line at all |
| --- | --- | --- | --- | --- |
| Copies of the file | 0 | 0 | 0 | 0 |
| fish247 | 8% | 7% | 5% | 0.2% |
| Stations | 12% | 10% | 4% | 0.2% |
| Nits | 28% | 22% | 8% | 0.2% |
| Lags | 40% | 34% | 13% | 0.6% |
| Mixed | 41% | 37% | 18% | 0.8% |
| Tags | 65% | 53% | 23% | 0.4% |
| Maniacs | 72% | 65% | 29% | 1.4% |

Five of the outside bot raise by foreign sizes in nearly every hand (your answer 2.2). So the row that decides most, `outside`, looks like the lower half of this table, and `copies` can't show it.

What that costs: 16 flops of weaker tables where some leaf is off by over 10%. The same cards, once with the file's chips and once with the real ones, judged with the real ones: **1.9 against 1.3, so 0.6 ± 0.1 for nothing.** On the 9 flops where a leaf is off by over half it is 0.9 ± 0.1. The patch
keeps the file's strategy and makes every bet the same share of the real pot.

**A small game solved to the river.** 24 hands a player, every card to come, four flops. Here nothing is modelled, so it can see what is wrong with the leaf model itself.

| The flop's play | Gives up |
| --- | --- |
| The game's own answer (it should be 0) | 0.5 ± 0.2 |
| Search with the exact leaf values | 1.6 ± 0.4 |
| Search with few draws (`98/8`, each hand by itself) | 2.6 ± 0.5 |
| The file | 7.6 ± 2.4 |

So the leaf model costs about 1.1 ± 0.2 on the flop, and no number of cards wins that back. It still leaves four fifths of the file's loss repaired.

## 5. My nine questions, and what the plan answers

| Question | State |
| --- | --- |
| 1. Strangers at full size | **Asked rightly now.** `big-tree` itself among five of the outside bot. That also answers the river's question at $0. One wish: O learned for 40 minutes, so row `strangers` shows what search wins from a weak stranger. **Only `outside` has a strong one.** If our second full-size stranger (`stranger-2048000000`) can be put into the small form, it should sit in O's place |
| The river's truth test on `big-tree` | **Stranded.** It was to ride along with the council's paid job, and that job was parked at 23:37. The waiting list has it wait for the second file, which won't be trained now. The row `river` answers half of it. The other half, what a perfect guess would win, still needs it. **It can run at $0 now:** `big-tree`'s small form may sit on free machines, and the test is about 6 minutes on 64 cores, so about two hours on 4 |
| 2. Foreign sizes | Before the flop nothing is won: the file plays there, and 73% of `big-tree`'s loss to foreign sizes lies there. After the flop the real size is in the tree. The leaf's stacks: fault 3 |
| 3. Pots of three and more | The file plays them, counted as zero. Honest. Say in the answer how many of 100 flops are left to search at each table |
| 4. Wrong guesses | **Open, and still the likeliest reason to fail.** Nothing in this plan makes the guess better. "Younger on the flop" is a hope. If the flop loses, nobody will know why. The instrument could tell: a searcher that is *told* the others' real chances (as in the river's truth test), priced at the same forks |
| 5. A smart opponent | **Open.** Not in the plan. `fcpa6` and `wide-t` can sit in the new instrument. Do it before anything is paid, not after: they stopped a file in the first exam |
| 6. The council | Open, said so. Our best bot is `big-tree` **with** the council. A win over the plain file isn't yet a win over our best bot |
| 7. Seconds | Answered on the real file: 1.3 s a decision, 0.6 s a hand, one core. Still missing: the slowest ones (fault 6), and what the mends of section 1 add |
| 8. What the exam could see | Good news if the instrument holds: a hand swings by about 1 big blind at the forks, instead of 30 |

**The reading rule I'd write, before the first hand:**

1. `outside` decides alone. **Yes: at least 2.5 errors above zero, and at least +1.** Under +1 it isn't worth the paid part.
2. `strangers` and the three weak tables are brakes: none more than 2 errors below zero.
3. The size comes from the error. At 1 big blind of swing a hand, an error of 0.4 at `outside` needs about 62,000 hands. With fewer, "no" and "not seen" are the same, and the page must say which.
4. If `full` minus `river` isn't above zero, the flop and the turn add nothing, and the project ends there.
5. The split by street is read, but nothing is switched on or off by it in the same test. That would be a new version with a test of its own.

**What I expect:** at `outside` something between -1 and +2, and about one chance in three for a clear yes. At 23:10 I said one in four. The shortcuts can be mended, and `big-tree` itself is in the seat.

## 6. Where I was wrong

- I feared that classes made from the same cards as the values would flatter themselves. They don't: -0.0 ± 0.1 at `98/2/c200`, and nothing to see at `490/8/s200`.
- I feared that reading a foreign size draws a number that hangs on the next card. It hangs on the open cards alone.
- I feared that my own real hand might leak into the play for the hands I don't hold. It doesn't.
- My first warning said 6.7 and 1.9, from two flops. With six it is 5.6 and 2.5. The same way round, less far apart.

## 7. How it was done, and what it can't say

- **Programs:** `review/`. `review_exact.rs` (values, peeking, error, the small game), `review_turn.rs`, `review_money.rs` with `real_chips.patch`, `read.py` for the tables. The rows are beside them (`p1.jsonl` is practice with your own program, for the seconds by kind of pot).
- **Seeds:** 1,318,313 for practice, 1,318,314 for everything counted. I changed the order of my runs four times for lack of time, never after looking at a row of the part that moved. The turn was started again after two turns, because the full solve at your own stop was missing. One run I stopped by mistake (raised pots) and played again with a smaller judge. `review/steps.txt` has it all.
- **"Gives up" is the worst case.** An ordinary stranger wins less from a fault than a perfect one. So these figures say which setting is better, not how many bb/100 it is worth.
- On the flop the judge lets both players go on in one of the file's four versions after the turn card. It can't see what is wrong with that model itself. The small game can. It has only four flops, and its answers are known to about ± 1.
- Another file than yours, 20 card groups, copies of itself at the table, and few flops. The order of the settings was the same on nearly every flop. The sizes may differ on 200 groups.

## 8. A second look, 26 December, 01:20 UTC

State: `681bcdecf`, 01:05 UTC. All eight points of section 1 are taken or answered. What I checked again:

- **The real chips are in, and right.** I wrote a stricter test: after a raise the file doesn't know, drawn pairs of hands are played out move by move on the real hand, by the rules alone, and must give the leaf's value. The helper's version passes (`review/real_chips_test.patch`, ready to add to `tests/live.rs`).
- **The setting on the flop** was judged on 21 flops of `big-tree` itself. The order is the one on my lab file, and the sizes are close: the file 10.3 there and 9.7 here, `98/8/s60` 2.5 and 2.5 (the judges differ a little, see section 3). So my lab file wasn't an odd one out.
- **The turn's rule asks the wrong judge**, see the news at the top.
- **Two rules on two pages.** `README.md`, section 3, still says that search must win at **both** strangers. `PLAN.md` says `outside` decides alone. Mend the page before a row is opened, or somebody can pick the rule afterwards.

**The turn's two judges.** The six lab turns of section 4 again, both questions on the same solves (`review_turn --fixed 1`, rows in `turn_both.jsonl`):

| On the turn, behind the full solve at 2% | The opponent stays as they are (check A) | The opponent may answer |
| --- | --- | --- |
| `48/400/s200`, stop at 0.4% | -0.0 ± 0.0 | +0.5 ± 0.2 |
| `48/16/s60`, stop at 0.4% | +0.0 ± 0.0 | +0.8 ± 0.2 |
| `48/16/s60`, stop at 2% | +0.5 ± 0.0 | +1.5 ± 0.3 |
| `48/16/c200`, stop at 2% | +0.8 ± 0.2 | +2.1 ± 0.3 |
| The file | +1.4 ± 0.2 | +8.3 ± 1.5 |

- Under check A the shortcut passes even with the loose stop. Asked the hard way, only the finest form is near 0.5.
- **Which one is right for strangers? Neither.** A stranger isn't a solver and doesn't adapt within a hand, so the hard question makes the loss too large. A stranger isn't solved play either, so the soft one can hide a loss. The truth lies between, and nobody has measured where.
- **What I'd do tonight:** play the shortcut, because the full solve takes 14 to 31 s a turn on one core and `outside` needs tens of thousands of hands. But write "kept for the clock", not "as good as the full solve". If a second more a turn fits, take all partners and 200 classes (`48/all/s200`).
- **What would settle it:** two arms of `full` on the same practice hands among the outside bot, one with the shortcut and one with the turn solved to its end, priced at the forks. That is the loss in bb/100 against a real stranger. They differ only on turns, so the error should be small. Reckoned, not measured: about one searched turn in ten hands, so 3,000 hands are some 300 full solves, half an hour on 4 cores for these alone.

**The settings on the real file, asked the strict way.** `review/on_big_tree.sh FILE TABLES OUT` does it in one command on any machine that holds the file: six turns with both questions, six flops of reraised pots with every turn and river card, three flops of pots raised once, the plain file beside them. The small form of a file gives the same rows as
the ordinary one. On the lab file, one turn and two flops took about seven minutes on 4 cores that had other work too. **It hasn't run on `big-tree` yet.** I expect no other order: the helper's 21 flops say the same as mine.
