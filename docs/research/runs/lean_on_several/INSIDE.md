# THE BRAKE INSIDE THE THINKING: hold the rare moves back before we think, not after

**Rests since 1 January 2027, 02:30 UTC, before any of its hands was played.** [BRAKE.md](BRAKE.md) found that the thinking needs no brake at all once it leans, and that it wins more with more trust. By the rule below the way that wins more goes on, and at half the trust none of this page's ways can win as much. [FREE.md](FREE.md) plays the brake inside once, at three quarters of trust; if it is better there than no brake, this page comes back. Way i (the brake inside without leaning) is only for a bot that doesn't lean. Everything below stands as it was written.

**Plan, 31 December 2026, committed before the first counted hand.** $0, free machines. It adopts nothing.

**Like you're five.** On the last card our bot thinks out a whole plan: "with these cards I bet, with those I sometimes bluff". An old rule then crosses out every move that its book almost never makes. But the plan was made with those moves in it. Cross out the bluffs afterwards and the rest no longer fits: now everybody who knows us knows that a bet is never a bluff. The new way tells the bot **first** which moves it may not make. Then it makes the best plan it can without them.

**Where the idea comes from.** The reader of our thinking in the review of 31 December (`../review_2026_12_31/readers/search.md`, 1b). It stands on none of our pages before. `anchor=` is something else: a price on leaving the book for both players, which also believes that he stays near our book. This one binds only us, and he stays free.

**What is sure and what isn't.** Without leaning (way i) the solve finds the least open play among all that keep to the allowed moves, for the hands we guess. Today's cut play is one of those, so the new way can't be more open than today's by more than the solve's own error. With leaning (g and h) that is no theorem: such a solve looks for what is best against somebody who follows the files half of the time. There it has to be measured, and so it has where our guess of the hands is wrong.

**First looks, not counted:**

| Less the same with the brake after the solve | The enemy who knows everything wins | We win |
| --- | ---: | ---: |
| A made-up river (120 of them) | 92 to 96% of the hole is closed | level |
| Our solver's own test spots, moves taken away at random | 0.69 instead of 0.78 of the pot, on the turn 0.73 instead of 0.85 | |
| Real file, five copies of it around, 1,750 hands: today's thinking | **-12.7 ± 2.5** | -0.9 ± 0.3 |
| The same, leaning 0.5 on our own file | **-13.8 ± 2.8** | -0.03 ± 0.19 |
| Real file, five strangers around (`other`, a practice file), 750 hands: today's thinking | **-12.5 ± 2.1** | +0.8 ± 1.2 |
| The same, leaning 0.5 on our own file | **-12.8 ± 2.3** | +0.4 ± 1.0 |

At the stranger's the inside form was 3.3 ± 2.9 ahead of having no brake at all, and equally safe. That is a look at 55 rivers: nothing speaks against it, and nothing is shown.

## The word

`inside=river` beside `known=` in an `over:` name. Off unless named, and then every older name plays as before to the last bit. It holds back what `only=`, `at=` and `unless=lost` leave to the brake, on the river alone. This test plays the river alone, with the program of commit ff4562c81. (Since 1 January 2027 the flop's and the turn's solver has it too, `inside=turn+river` and `inside=flop+turn+river`; nothing of that is played before the river has its answer.)

## What is played

The same 60,000 hands as in [BRAKE.md](BRAKE.md), so that the ways can be held against each other river by river: the river alone, pots of two, our best bot's file with its mend, five of the outside bot, of `second`, of `small` around it. `SET=inside bash brake.sh ...`.

| Way | |
| --- | --- |
| today | today's thinking, the brake after the solve |
| a | lean 0.5 on our own file and the four advisers, the brake after the solve: the river of the pieces' exam |
| **g** | **the same with the brake inside** |
| h | the same with the brake inside, for bets and raises alone (`only=raises`) |
| i | today's thinking, without leaning, with the brake inside |

Seeds 1,322,921 to 923 as there. Practice: 1,322,956.

## The rule

E is what the enemy who knows everything wins from us (with his real hands), W what we win from who really sits there; both at the three tables together, each counted alike, g and h less way a, i less today. e is one standard error. The lines are those of BRAKE.md:

- **YES:** E is at least 5 less, by 3 errors, **and** W - 2e is over -0.3, **and** at no single table W + 2e is under -0.5.
- **NO:** W + 2e is under -0.3, or E isn't at least 2 less.
- **Between:** 40,000 fresh hands a table more, and the same lines over all 60,000. No third time.
- **If ways of both tests pass** (b, c or d there; g or h here), the one with the higher W goes on, and among those within one error of each other the one with the lower E (`brake_read.py DIR both DIR2`). i counts only for the bot that doesn't lean: it goes on if tonight's exam fails.
- **After a yes:** the three weak kinds with the council in front (at most 0.5 behind); whole evenings at the four strong tables; then an exam. The flop and the turn are built meanwhile.

**What I expect (the manager):** E 8 to 14 less, W between -0.3 and +0.3. **What it can't say:** nothing about the flop and the turn, three or more in, or somebody who only watches us and doesn't know the file.

## Who plays what

After tonight's exam, on its machines: twelve blocks of 5,000 hands, about 24 core hours, each a line in [the queue](../queue/jobs.txt) (`RIVERS_...`). Before its first hand every machine plays the same 100 practice hands and goes on only if their sum is the one in the list (f385bcae...). Rows as `TABLE-FIRSTHAND.jsonl` in `inside_rows/`. `brake_read.py DIR inside noise` prints the errors alone and may be run at any time; `brake_read.py DIR inside` reads once, when every block is there.
