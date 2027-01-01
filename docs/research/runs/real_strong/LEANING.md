# Do real strong players play like our books?

**Read once, 1 January 2027, 02:08 UTC: THE BOOKS HAVE GROUND.** At the best people whose cards we know, the mean of our five files foretells the last-card moves better than our own thinking does: +0.050 ± 0.006 on the mark below, eight errors. But by much less than at our robots (0.12 to 0.16), and about as much as at a robot that thinks (0.040). The answer stands under [What came out](#what-came-out).

**Plan, 1 January 2027, 00:33 UTC, committed before the first figure.** $0, one machine. It changes no bot, and nothing learns from these hands.

**Like you're five.** Our new trick guesses that a strong player moves a bit like our books would, and wins from that guess. Among strong robots it works. But those robots learned poker almost as ours did, so of course they move like our books. Do the best people in the world do so too? We have 10,000 hands that they really played, with all the cards. So we look: who guesses their last-card moves better, our books, or our own thinking?

## What is compared

Leaning (`../lean_on_several/`, `../strong_map/OWN_LEAN.md`) takes the other one with chance 0.5 for one of our five files, and else for somebody who does what hurts us most. Without it he is always the second one. So leaning pays where the books foresee him better than the thinking does. For every move on the river in a pot of two, with the hand that was really held, two pictures:

- **B, the books:** the mean of the chances that the five files give to each kind of move (check or fold, call, bet or raise): our best bot's own with its mend, `near`, `elder`, `other`, `coarse` ([ADVISERS.md](../strong_map/ADVISERS.md)).
- **T, the thinking:** the chances with which our own bot would move there with this hand if it sat in his chair and thought the river through, without our brake (`over:streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2`).

Each picture gets a mark for the move that was really made: 1 less the squared distance between its three chances and what happened (1 is perfect, a third for everything gives 0.33). **D is B's mark less T's,** the mean over all moves, with its error over the sessions (the days, for the real hands).

| Table | Why |
| --- | --- |
| **the real hands:** Pluribus, and the five professionals | the question |
| five of the outside bot, of `second`, of `small`, each 10,000 hands in sessions as long as the real ones | here we know what leaning wins on the river: +1.20, +1.12 and +2.18 bb/100 at 0.5 (OWN_LEAN.md) |
| five of `second` who think the river through | the same people as in test E5 ([THINKING_STRANGER.md](../lean_on_several/THINKING_STRANGER.md)); does D see them as it should? |

## The rule

Over all moves of Pluribus and the five professionals together:

- **The books have ground** if D is over 0 by 2 errors.
- **They have none** if D is under 0 by 2 errors. Then every page that gives leaning's gain has to say "against bots that learned as ours did".
- **Not decided** in between; the figure and its error are said.

Where the real players' D lies between those of our tables is shown beside it, and how big the gain could be there is a guess from that, never a figure of its own.

**What I expect (the manager):** D near 0 at the real players, over 0 at `second`, `small` and the outside bot, under 0 at those who think.

**What it can't say:** what leaning wins from real players in chips. And these people sat with five others like them, not with our bot.

## What came out

The manager's guess was wrong: I had expected nothing at the real players.

| Table | River moves | Books | Thinking | D | nothing to answer | a bet to answer |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **all real players** | 5,991 | 0.664 | 0.614 | **+0.050 ± 0.006** | +0.058 ± 0.008 | +0.032 ± 0.011 |
| the five professionals | 5,021 | 0.666 | 0.610 | +0.057 ± 0.007 | +0.068 ± 0.009 | +0.031 ± 0.013 |
| Pluribus | 970 | 0.652 | 0.636 | +0.016 ± 0.017 | +0.007 ± 0.020 | +0.037 ± 0.031 |
| `second`, who thinks | 5,077 | 0.620 | 0.580 | +0.040 ± 0.008 | +0.053 ± 0.010 | +0.009 ± 0.012 |
| `second` | 5,078 | 0.690 | 0.569 | +0.122 ± 0.009 | +0.137 ± 0.010 | +0.087 ± 0.013 |
| the outside bot | 5,677 | 0.735 | 0.602 | +0.133 ± 0.008 | +0.143 ± 0.010 | +0.109 ± 0.011 |
| `small` | 4,305 | 0.702 | 0.538 | +0.164 ± 0.008 | +0.164 ± 0.010 | +0.162 ± 0.014 |

- **Demonstrated:** leaning starts from a picture that fits real strong players better than the thinking's. For Pluribus alone that isn't decided.
- **The real players sit beside the robot that thinks, not beside those that don't.** So what leaning wins from people like these is more like the figure of [THINKING_STRANGER.md](../lean_on_several/THINKING_STRANGER.md) (still being played) than like the +1.1 to +2.2 of OWN_LEAN.md. That is a guess from the marks, no figure in chips.
- **It takes several books.** Alone each of the five foretells the real players worse than the thinking does (0.578 to 0.608 against 0.614). Together they are better, partly because a mean of five pictures is smoother than any one. Leaning uses that same mean.

**After the reading, no rule hangs on it** (`programs/leaning_mix.py`): mixed with the thinking, which part of the books foretells best?

| Table | Five books | Our own alone |
| --- | ---: | ---: |
| all real players | 0.65 ± 0.02 | 0.43 ± 0.02 |
| Pluribus | 0.55 ± 0.06 | 0.27 ± 0.05 |
| `second`, who thinks | 0.62 ± 0.02 | 0.42 ± 0.02 |
| `second`, the outside bot, `small` | 0.85, 0.89, 0.97 (± 0.02) | 0.64, 0.71, 0.61 |

The bot of tonight's exam leans by 0.5, which is under all of these. 0.65 would fit the real players; 0.75 and 0.9 ([MORE_LEAN.md](../lean_on_several/MORE_LEAN.md)) fit our robots, and go further than the real players do. The part that foretells best needn't be the part that wins most; the page says so wherever it is used.

## And on the turn?

**Read once, 1 January 2027, 15:51:06 UTC: THE BOOKS HAVE GROUND ON THE TURN TOO,** and more than on the river. D is +0.0824 ± 0.0118 over 2,622 moves of real strong players (the river +0.050 ± 0.006), seven errors over 0.

| Whose moves on the turn, pots of two | Moves | Our thinking | The five books' mean | D | Best part of the books in the mix |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The five professionals** | 2,201 | 0.5539 | 0.6411 | **+0.0873 ± 0.0122** | 0.70 ± 0.03 |
| ... nothing to answer | 1,606 | 0.5408 | 0.6379 | +0.0971 ± 0.0137 | |
| ... a bet to answer | 595 | 0.5891 | 0.6500 | +0.0609 ± 0.0179 | |
| **Pluribus** | 421 | 0.5476 | 0.6041 | **+0.0565 ± 0.0355** | 0.62 ± 0.07 |
| **All real players** | 2,622 | 0.5528 | 0.6352 | **+0.0824 ± 0.0118** | **0.69 ± 0.03** |

- **Three quarters of the trust is about what real strong players are,** not a number that only our test bots like: the mix with 0.65 foretells them at 0.6567, with 0.75 at 0.6561, half and half at 0.6493, our thinking alone at 0.5528. That is the form that passed its whole evenings today ([MORE_TRUST.md](../lean_on_several/MORE_TRUST.md)). Nine tenths would be more than they are.
- **Five books, not one:** our own file alone foretells them at 0.5628 and is best with a part of 0.52.
- **The second question, by its rule above and below:** the thinking's part in the best mix is 0.31 ± 0.03, at least a quarter and far over 0.1. So **reading his turn moves by the books and by our own solve together is tried in chips** at the stranger who thinks, with no loss allowed at those who don't. With leaning it has a natural place: the books' part has the books' hands already, and the part that is nobody we know (a quarter) would get the hands that our own solve of the turn gives him, where today our file gives them.
- **What it can't say:** every third day of the real hands only, pots of two, and no chips. Pluribus alone isn't decided (1.6 errors).

**Plan, 1 January 2027, 02:11 UTC, before the first figure on the turn.** The bot in tonight's exam leans on the turn too. So the same question is asked there, with the same rule, the same tables and the same hands: every move on the turn in a pot of two, B the mean of the five files, T our own thinking on the turn without the brake (`over:streets=turn+river&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2`; *corrected at 04:25 UTC, before any figure: the name said `streets=turn`, which no searcher has, and the first start ended at once at every table*). Only the last table is dealt anew: five of `second` who think the turn through (cards 1,323,125). `STREET=turn leaning.sh`, `leaning.py OUT turn`, read once when all five tables are whole. What I expect: D a little smaller than on the river at every table, still over 0 at the real players.

**What else the same rows say (written 02:13 UTC, before any figure on the turn).** On the river our bot guesses his hand from his moves on the turn, and reads those by our file. Read by our own solve of the turn instead, the guess was no better at strangers who don't think ([strong_guess](../strong_guess/README.md), 26 December). But real strong players sit beside those who do. So: if the thinking's part in the best mix with the five books (`leaning_mix.py OUT turn`) is at least a quarter at the real players, by 2 errors over 0.1, then reading the turn by books and solve together is tried in chips at the stranger who thinks, with no loss allowed at those who don't. Under that the question is closed for good.

**Changed on 1 January 2027, 05:14 UTC, before any figure of the turn was seen:** a session takes 3 to 6 minutes on the one machine that has these hands, and a table has 92. So only the real hands are asked, every third day of them (days 0, 3, 6, ...), and the robots' tables, which neither rule needs, are left out. The errors get 1.7 times as large; at the size of the river's answer that is still five errors.

## And on the flop?

**Read once, 1 January 2027, 17:59:25 UTC: THE BOOKS HAVE GROUND ON THE FLOP, and more than on any later street.** D is +0.1230 ± 0.0101 over 3,846 moves, twelve errors over 0.

| Whose moves on the flop, pots of two | Moves | Our thinking | The five books' mean | D | Best part of the books in the mix |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The five professionals** | 3,238 | 0.5510 | 0.6797 | **+0.1287 ± 0.0105** | 0.83 ± 0.02 |
| ... nothing to answer | 2,286 | 0.5504 | 0.6967 | +0.1463 ± 0.0114 | |
| ... a bet to answer | 952 | 0.5523 | 0.6387 | +0.0865 ± 0.0190 | |
| **Pluribus** | 608 | 0.5729 | 0.6656 | **+0.0927 ± 0.0260** | 0.72 ± 0.06 |
| **All real players** | 3,846 | 0.5544 | 0.6774 | **+0.1230 ± 0.0101** | **0.81 ± 0.02** |

- **So the trust that real strong players deserve** falls from street to street: 0.81 on the flop, 0.69 on the turn, 0.67 on the river. Three quarters everywhere is near all three.
- **By the letter of the rule below nine tenths go on on the flop** (0.81 is at least 0.8, and 3 errors over 0.75). They don't go into the bot that is being tested tonight: its set was on the machines when this was read, 0.75 and 0.9 are about equally far from 0.81, and somebody who knows us by heart wins 7.8 more on the flop from nine tenths ([BY_HAND.md](../lean_on_several/BY_HAND.md), point 4). It becomes a piece of its own after the exam: nine tenths and 0.8 on the flop alone (`lean-share=`), whole evenings straight against three quarters.

**Plan, 1 January 2027, 15:58 UTC, before the first figure on the flop.** [BY_HAND.md](../lean_on_several/BY_HAND.md) asks for it: on the flop nine tenths of the trust win 0.5 more from our test files than three quarters. Are real strong players that much like the books there? The same as on the turn: the real hands alone, every third day, every move on the flop in a pot of two, B the mean of the five files, T our own thinking on the flop without the brake (`streets=flop+river&live=98/16/s60`, its other words as on the turn). `STREET=flop leaning.sh`, then `leaning.py OUT flop` and `leaning_mix.py OUT flop`, once.

- **The books have ground on the flop** by the same rule: D over 0 by 2 errors at all real players together.
- **Nine tenths go on on the flop** only if the books' part in the best mix is at least 0.8, and by 2 errors over 0.75; else three quarters stays the most.
- **If the best part is under 0.6 by 2 errors,** half by hand is held against three quarters once more in the second set's evenings, and the owner hears of it.
- What I expect: D over 0 as on the turn, the best part between 0.6 and 0.75.

## And before the flop?

**Read once, 1 January 2027, 05:11 UTC: THE FRIENDS HAVE GROUND BEFORE THE FLOP,** and more than I expected. D is +0.0122 ± 0.0008 over 61,700 moves of real strong players, fifteen errors over 0.

| Whose moves | Moves | Our own file | The friends | D | Best part of the friends in the mix | What the friends' move wins at this table ([BEFORE.md](../strong_map/BEFORE.md)) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **The five professionals** | 51,401 | 0.8030 | 0.8178 | **+0.0148 ± 0.0009** | 0.75 | |
| **Pluribus** | 10,299 | 0.8738 | 0.8731 | **-0.0007 ± 0.0019** | 0.49 | |
| The outside bot | 51,834 | 0.8593 | 0.8665 | +0.0072 ± 0.0010 | 0.62 | +0.80 ± 0.20 |
| `second` | 51,652 | 0.8789 | 0.8901 | +0.0112 ± 0.0010 | 0.69 | +4.50 ± 0.27 |
| `small` | 51,551 | 0.8247 | 0.8709 | +0.0461 ± 0.0012 | 1.28 | +4.24 ± 0.23 |

- **The five professionals play their first moves more like our friends' mean than like our own file,** by more than the outside bot and `second` do. So the page before the flop is not only a trick against robots that learned as ours did. (A mean of five is also smoother than one file, and the mark likes that; but it is as smooth at Pluribus, and there it wins nothing.)
- **At Pluribus there is nothing to hold on to:** our own file foretells its first moves as well as all five together, and better than anybody else's here.
- Everybody here, the real players and the three robots, calls less and raises more before the flop than all five of our files say: with the real hands 10.3 calls in 100 moves where our file says 12.2, and 17.6 raises where it says 15.1. Why isn't looked at yet (our files limp in the small blind, which most people don't; that may be all of it).

**What follows:** the page is built and tested as planned. What it wins from real people can't be read off here; no figure in chips is claimed.

**Plan, 1 January 2027, 05:11 UTC, before the first figure.** The biggest first figure of all is the friends' advice before the flop: +3.18 ± 0.14 bb/100, one move at a time, at three tables of strangers ([`../strong_map/BEFORE.md`](../strong_map/BEFORE.md)); a page with their advice is being made ([`../book/REAL.md`](../book/REAL.md)). The strangers learned as our files did. So the same question once more, with the rows that are there already (they hold every move on every street):

- **B, the friends:** the mean of the five files. **O, our own file alone,** which is how our bot reads everybody before the flop today (nobody thinks there).
- The same mark, over every move before the flop with the hand that was really held. **D is B's mark less O's.**
- **The friends have ground before the flop** if D is over 0 by 2 errors at all real players together; **they have none** if it is under 0 by 2 errors; else not decided. If they have none, the page isn't made into a part of the bot without a new reason.
- Beside it, as looks: the same at the three strangers, Pluribus and the five professionals apart, by what is faced, and the part of the friends in the best mix with our own file. The real players' D as a part of the strangers' says roughly how much of the gain to expect from people like them.

I expect ground, but less than half of the strangers'. [`programs/leaning_before.py`](programs/leaning_before.py) reads it, once.

## Programs

`real_strong look --hands FILE --foresee ...` (`engine/crates/exam/examples/real_strong.rs`; since today a thinking bot may be named there too, and the rows hold the three chances, how many are in and whether there is a bet to answer), `real_strong deal` for our tables (cards 1,323,121 to 1,323,124), `programs/leaning.sh`, `programs/leaning.py`, and after the reading `programs/leaning_mix.py`. The hands and the rows stay on this machine; only tables come here.
