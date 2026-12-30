# The yardstick: a bot by Pluribus's published recipe, on our own best file

**29 December 2026: the rematch is read, [`again/RESULTS.md`](again/RESULTS.md).** Our whole new bot is clearly ahead of the yardstick: face to face +2.26 ± 0.24 (on 26 December ours was 1.40 ± 0.57 behind), among strangers +5.07 ± 0.46, at the weak tables +18.70 ± 1.70. Beside the real Pluribus the estimate says about level face to face, more likely ahead among strong strangers, and far ahead at weak tables. Everything below is of 26 and 27 December.

**This is not Pluribus.** The yardstick is our own best file with Pluribus's published recipe of thinking on top. Nobody outside its makers can play against the real one, so what these pages say about it is an estimate with a wide error.

Started on 26 December 2026, 01:08 UTC. $0, free machines. Nothing here adopts a version, changes a gate or starts anything paid. ± is one standard error, wins are bb/100 (big blinds per 100 hands).

**The questions:** how much stronger is our thinking bot, and later the whole bot, than a bot that thinks by Pluribus's published recipe on the same file? And what separates that bot from the real Pluribus?

## In very plain words

- **What is Pluribus?** The first program that beat professionals at a table of six, in 2019. It can't be bought or played. Its makers published how it works, but not the program.
- **What do we do?** We build a second bot that thinks the way that paper describes, and give it **our** best book of learned play. Then our bot and that one play the same cards. Both have the same book, so what is left between them is the way of thinking.
- **It is not Pluribus.** It is a bot by its recipe. On these pages it is called **the yardstick**.
- **Why is that useful?** "Are we stronger than Pluribus?" then falls into two smaller questions. How far are we ahead of the yardstick? That one we can measure. How far is the yardstick from the real one? That one we can only estimate, from what is known.
- **Where will the yardstick be weaker than the real one?** The real one learned its book for 12,400 hours of computing, ours for about 130. It thought for about 20 seconds a hand on 28 processor cores, ours gets a few seconds on one.
- **Where may ours be ahead?** The real one never looked at who it was playing. It played strong and weak players the same way. Our bot has a council that notices weak players and takes more from them. At weak tables that is worth more than anything else we have built.
- **Where may the yardstick beat us?** In pots of three and more, and before the flop after a strange bet size. It thinks there, and our thinking bot doesn't yet. If that shows, it goes on the page like everything else.
- **What do we know now?** All matches are played and read (right below). In one line: **against weaker players our bot should be far ahead of the real one, about 14 big blinds per 100 hands by our estimate. Among the best it is about level, and nobody can say yet which side of level.**

## The last look (27 December, 02:25 UTC)

All rows have the full length that `PLAN.md` wrote down. Read once, by the rule from before the first counted hand. Nothing plays any more.

### In very plain words

- **Our best bot today against the real Pluribus, at a table of weaker players: about 14 more for ours** (roughly 10 to 17). Most of that is the council, which sees who plays badly and takes more. The real one never looked at who it was playing. Our weak players are programs, so against real people the lead is likely smaller.
- **Among strong players who are strangers: about level** (from 2 behind to 4 ahead). We can't say that we are stronger than Pluribus there, and we don't say it.
- **Beside the yardstick, which is measured and not guessed:** our best bot is ahead among strangers by about 3.5, and at weak tables by about 16.
- **Face to face the yardstick is in front.** The older thinker `full` loses to it by 2.9 for each seat, and that is clear now. Our newer one, D, which is in our best bot, was 1.4 behind, and that isn't clear. This counts for bots with the same book as ours. The real Pluribus has another one.
- **Two parts of the recipe lose money in our copy:** thinking in pots of three and more, and thinking before the flop after a strange raise. So we don't lack them. But it may be that we built them less well than the real one's makers did, and then the real one is stronger than our estimate says (last table).

### What was measured: `full` against the yardstick

| Reading rule | Hands | `full` minus the yardstick | The word | At the first look |
| --- | --- | --- | --- | --- |
| 1. Among five of the outside bot, on the same hands | 20,000 | **+1.50 ± 0.88** | Not told apart (-0.3 to +3.3) | +1.07 ± 1.19 |
| 2. Face to face, half of the two rows | 8,000 and 8,000 | **-2.85 ± 0.76** | **Behind** (3.7 errors) | -3.51 ± 1.11 |
| 3. Weak tables, the mean of three kinds, on the same hands | 28,000 | **+4.78 ± 1.12** | **Ahead** (4.3 errors) | +2.69 ± 1.81 |
| 5. Big pots: the yardstick minus itself without them | 20,000 | **-1.20 ± 0.30** | It loses by them (4.0 errors) | -0.80 ± 0.43 |
| 6. The clock, ten times the time | left out | | It failed its practice (section 5) | |

Every bot over the plain file `big-tree`, at the same tables:

| Table | `full` | The yardstick | `full` minus the yardstick |
| --- | --- | --- | --- |
| Outside bot | +1.84 ± 0.70 | +0.34 ± 0.69 | +1.50 ± 0.88 |
| `formula` | +2.77 ± 1.29 | +0.27 ± 1.68 | +2.50 ± 2.02 |
| `amateur` | -0.45 ± 1.50 | -8.42 ± 1.44 | +7.97 ± 1.84 |
| `learned` | +5.48 ± 1.03 | +1.60 ± 1.80 | +3.88 ± 1.96 |
| Alone among five yardsticks | -3.31 ± 1.19 | | |
| Alone among five of ours | | +2.39 ± 0.96 | |

- **The instrument held.** `odd` is 0 in every row. The plain chips lie within 1.6 errors of the forks, but 2.9 for `full` at `formula`, just inside the limit of 3.
- **The new hands alone say the same** (seen afterwards): strangers +1.95 ± 1.32, face to face -2.38 ± 1.04, weak tables +5.60 ± 1.39. So the loss face to face wasn't only the bad second half of the first look.
- **Why we lose face to face** was looked at on 26 December ("Why ours loses to a relative" below): most likely our guess of the others' hands.
- **D, the newer thinker, on the same hands** (the extra line of 11:56 UTC, outside the rule): **+3.34 ± 0.82** over the yardstick among the outside bot (20,000 hands, 4.1 errors), +5.50 ± 2.09 at the weak tables (15,000 hands).

### From there to the real one: the estimate

By section 5. The real one minus the yardstick stays a sum of guesses: +2.40 ± 1.27. The first four lines are the rule, for `full`. The others are sums made after the opening, with figures measured elsewhere.

| Ours minus the real one | Figure | Two errors to either side | The word |
| --- | --- | --- | --- |
| Among strong strangers, `full` | -0.90 ± 1.55 | -4.0 to +2.2 | About level |
| Face to face as relatives, `full` | -5.25 ± 1.48 | -8.2 to -2.3 | Behind |
| Weak tables, `full` alone | +2.38 ± 1.70 | -1.0 to +5.8 | About level |
| Weak tables, `full` with the council added | +15.15 ± 1.78 | +11.6 to +18.7 | Ours ahead |
| **Our best bot today, among strong strangers** | **+1.11 ± 1.48** | -1.8 to +4.1 | **About level** |
| **Our best bot today, weak tables** | **+13.88 ± 1.70** | +10.5 to +17.3 | **Ours ahead** |
| D face to face as relatives | -3.80 ± 1.39 | -6.6 to -1.0 | Behind |

- **Our best bot today** is the council and D in one bot, adopted on 26 December. What it wins over the bot that doesn't think is its exam's figure (`../exam/thinker/RESULTS_D.md`: +3.85 ± 0.30 at the outside bot's table, +1.33 ± 0.33 at the weak ones), and the council alone brings +12.77 ± 0.53 at the weak ones. Those two and the yardstick were played on different hands of the same tables, so the errors are added up as if nothing were shared.
- **This is also the answer to row (d),** the whole bot beside the yardstick at weak tables: **+16.3 ± 1.1.** Playing it on the same hands would sharpen that part, but the guesses about the real one carry more error (1.27) than all that was measured (1.14).
- **If our copy is worse than the original in the two parts that lose,** the real one is stronger than the table says. Take those losses away altogether, and our best bot stands at -1.3 ± 1.5 among strong strangers (still about level) and at +12.0 ± 1.7 at weak tables (still far ahead). Nobody knows whether the real one loses there too: part of the loss comes from believing that strangers raise like our own book, and it does the same.
- **What would settle it among strong players:** nothing we can play. The guesses are as large as what was measured. The largest is what its bigger book is worth.

`results/second.txt`, `second-better.txt`, `second-after.txt`, `second-estimate.txt`, `second-estimate-d.txt` and `second-best-bot.txt` are what the programs printed. `rows/second/` holds the new rows. `full`'s own rows are the search match's (`../search_road/rows/`; numbers 700 to 999 from its branch, commit 80952b3d9).

## The first rough answer (26 December, 12:15 UTC), kept as it was

Opened once, by the rule in `PLAN.md` that was written before the first counted hand. The longer stretch was read on 27 December (above) and replaces these figures. Figures in bb/100, "two errors to either side" in brackets.

### In very plain words

- **Our bot against the real Pluribus, at a table of weaker players: about 12 more for ours** (roughly 8 to 16). That is almost all the council's work: it sees who plays badly and takes more. The real one never looked at who it was playing. Our weak players are programs, so for real people the lead is likely smaller.
- **Among strong players: about level** (from 5 behind to 2 ahead for the thinker we asked about, from 2 or 3 behind to 4 ahead for the newer one, D). We can't say that we are stronger than Pluribus there, and we don't say it.
- **Our thinker beside the yardstick, against strangers:** not told apart. Ours won 1.1 ± 1.2 more.
- **Our thinker beside the yardstick, face to face: ours is behind,** by 3.5 ± 1.1 for each seat. That is the bad news, and it goes on the page like everything else. It is a small sample with a warning on it (below). **D, our newer thinker, came closer: 1.4 ± 0.6 behind on 30,100 hands, which our bar calls not told apart.**
- **What the recipe does and ours doesn't, brought nothing here:** thinking in pots of three and more (-0.8 ± 0.4) and before the flop after a strange raise (it lost there). So that isn't what we lack. But it may also mean that we built those two parts less well than the real one's makers did.

### What was measured: ours against the yardstick

| Reading rule | Hands | `full` minus the yardstick | The word |
| --- | --- | --- | --- |
| 1. Among five of the outside bot, on the same hands | 10,200 | **+1.07 ± 1.19** | Not told apart (-1.3 to +3.4) |
| 2. Face to face, half of the two rows | 3,420 and 3,220 | **-3.51 ± 1.11** | **Behind** |
| 3. Weak tables, the mean of three kinds, on the same hands | 8,000 | **+2.69 ± 1.81** | Not told apart (-0.9 to +6.3) |
| 5. Big pots: the yardstick minus itself without them | 10,200 | -0.80 ± 0.43 | Not told apart, and not a gain |
| 6. The clock, ten times the time | left out | | It failed its practice (section 5) |

Every bot over the plain file `big-tree`, at the same tables:

| Table | `full` | The yardstick | `full` minus the yardstick |
| --- | --- | --- | --- |
| Outside bot | +1.21 ± 0.85 | +0.14 ± 0.94 | +1.07 ± 1.19 |
| `formula` | +2.77 ± 1.53 | +4.50 ± 2.67 | -1.73 ± 2.60 |
| `amateur` | -1.41 ± 3.29 | -7.61 ± 2.66 | +6.20 ± 3.68 |
| `learned` | +3.97 ± 1.81 | +0.36 ± 2.55 | +3.61 ± 3.01 |
| Alone among five yardsticks | -4.03 ± 1.69 | | |
| Alone among five of ours | | +2.99 ± 1.45 | |

The instrument held: `odd` is 0 in every row and the plain chips lie within 1.5 errors of the forks.

**The better thinker, D** (`full` held to the moves its book knows, `../anchored/full/README.md`), on the same hands. This line was added to the plan at 11:56 UTC, before the rows were opened, but D's own good result was known then. D minus the yardstick: **+3.34 ± 1.16 among the outside bot** (2.9 errors), at the weak tables +3.33 ± 2.20 (`formula` -5.29 ± 2.53, `amateur` +12.98 ± 5.47, `learned` +2.29 ± 2.70). How D did face to face stands below.

**A weak spot of the yardstick, seen afterwards:** at the outside bot's table its thinking before the flop loses 1.08 ± 0.24 (4.5 errors), and at `formula` and `amateur` more than 3 (at `learned` it wins 3.5 ± 1.9). Without that it would stand at about +1.2 over the file there, level with `full`. Why it loses isn't known. Either the belief that a stranger raises like our own book is wrong, which would hurt the real one too, or our quick solver for these spots is too rough, which wouldn't. In the second case line 1 flatters ours by about 1, and the estimate below for strong players with it.

### What to think of the face-to-face result

- **By the rule it counts:** 3.2 errors where 2.8 were asked. The rule says that line 1 speaks for strangers and line 2 for relatives. The real Pluribus would be a stranger, with another book.
- **A warning, seen afterwards:** the loss sits in the second half of the hands. In the first half ours was level (+0.4 ± 2.0 and, from the other side, the yardstick +0.4 ± 2.0), in the second -9.0 ± 2.7 and +5.5 ± 2.1. The program didn't change: three table numbers from both halves, played again, came out the same to the last digit. So it is chance, in one half or the other, and chance is larger here than the error alone suggests.
- **Where it is lost:** mostly on the river (-3.11 ± 1.48 of the -4.03).
- **A guess at the reason, tested since and wrong:** we thought it was our caution, the 20% we always keep for "could be anything". It isn't. See "Why ours loses to a relative" below.

### D face to face with the yardstick (26 December, 13:45 UTC)

**In very plain words:** D is our newer thinker, the one that never makes a move its book hardly ever makes. It met the yardstick on 30,100 hands. **It loses less than the old one did, but it still doesn't win.** By our own bar the two aren't told apart; the figure leans to the yardstick.

The rule stood in `PLAN.md` ("D face to face") before the first counted hand. Read once. Three machines, 6,540, 11,780 and 11,780 hands.

| Row | Hands | bb/100 | First half | Second half |
| --- | --- | --- | --- | --- |
| One D among five yardsticks | 15,480 | -1.38 ± 0.77 | -2.51 ± 1.19 | -0.24 ± 0.97 |
| One yardstick among five D | 14,620 | +1.43 ± 0.84 | +1.26 ± 1.03 | +1.59 ± 1.33 |
| **D minus the yardstick, half of the two** | 30,100 | **-1.40 ± 0.57** | -1.89 ± 0.79 | -0.91 ± 0.82 |

- **The word: not told apart** (2.5 errors, 2.8 were asked). Two errors to either side: -2.5 to -0.3. All three machines lean the same way (-1.5 ± 1.0, -0.9 ± 0.9, -1.9 ± 1.0), and so do both halves. So if there is a gap, the yardstick is the one in front, by 1 or 2.
- **D is probably better than `full` here:** 2.1 ± 1.2 nearer, 1.7 errors, on other hands. So it isn't shown.
- **The instrument held:** `odd` 0, the chips at most 1.5 errors from the forks.
- **For the estimate:** face to face as relatives, D minus the real one is -3.8 ± 1.4 (-6.6 to -1.0), behind. The line for strong strangers, which is the one that counts for the real Pluribus, stays at +0.9 ± 1.7 for D: about level.

### Why ours loses to a relative (26 December, 14:25 UTC)

**In very plain words:** our thinker guesses what cards the others hold from how they bet, and it believes that they bet by the book. The yardsticks don't: they think for themselves after the flop. When we told our thinker how they really play, most of the loss was gone, in this small sample. When we only took away its caution, nothing changed that we could see. **So what costs us is most likely the wrong guess about the others, not the caution and not the way we think.**

The same cards as before, one habit changed at a time. The rule stood in `PLAN.md` first: a cause is named from 2.5 errors on.

| At the table | What was changed | bb/100 against the row as it was | The word |
| --- | --- | --- | --- |
| `full` among five yardsticks, 3,420 hands (as it was: -4.03 ± 1.69) | Told how the yardsticks really play | +3.48 ± 1.82 | Not named (1.9 errors) |
| The same | Its 20% "could be anything" taken away | -0.57 ± 1.20 | Nothing |
| The same | **Told, against without the 20%:** the guess alone, no caution in either | **+4.05 ± 1.59** | 2.5 errors |
| One yardstick among five of ours, 3,220 hands | It plays the average of its thinking, not the last round | -0.04 ± 0.87 | Nothing |
| D among five yardsticks, 2,080 hands (as it was: -1.82 ± 1.43) | Told | +2.46 ± 2.14 | Not named |
| The same | Without its 20% | +0.91 ± 2.12 | Nothing |

- **How sure is that?** Not very. By the written rule, which holds each change against the row as it was, nothing is named. The third line reaches 2.5 errors; it stood in the reading program before any figure was seen, but not in the rule, and it is one of seven comparisons.
- **It fits what others found:** at the outside bot's table the same wrong guess costs 4.07 ± 0.18 on the river (`../strong_guess/README.md`, a smaller file). So it isn't a weakness against relatives only. It is the same hole, seen from another side.
- **What it is not good for:** nobody tells us how a stranger plays. "Told" is a measure of the prize, not a bot.
- **A rule that is right in both places** (trust the book where the others play by it, doubt it elsewhere) would not help here, because the caution costs nothing here that shows (at most about 2). What would help is a better guess of what they do on the flop and the turn, learned from their play. Five ideas for that were tried on 26 December and none won back much (the same page). We have no sixth to offer from these figures.

`results/why.txt` is what the program printed, `rows/why/` holds the rows.

### From there to the real one: the estimate

By section 5, with nothing changed. The real one minus the yardstick: +2.40 ± 1.27, all of it guesses (its longer training +1.5 ± 1.0, its far longer thinking +0.7 ± 0.7, finer cards +0.2 ± 0.2, the rest 0 ± 0.3).

| Ours minus the real one | Figure | Two errors to either side | The word |
| --- | --- | --- | --- |
| Among strong strangers, `full` | -1.33 ± 1.74 | -4.8 to +2.2 | **About level** |
| Face to face as relatives, `full` | -5.91 ± 1.69 | -9.3 to -2.5 | Behind |
| Weak tables, `full` alone | +0.29 ± 2.21 | -4.1 to +4.7 | About level |
| **Weak tables, with the council added** | **+13.06 ± 2.28** | +8.5 to +17.6 | **Ours ahead** |

Four more sums, made after the opening with figures that were measured elsewhere. They aren't part of the rule:

| Ours minus the real one | Figure | Two errors to either side |
| --- | --- | --- |
| Among strong strangers, today's best bot (council, no thinking) | -2.5 ± 1.6 | -5.7 to +0.6 |
| Among strong strangers, D | +0.9 ± 1.7 | -2.5 to +4.4 |
| Weak tables, today's best bot | +11.3 ± 2.1 | +7.2 to +15.4 |
| Weak tables, council and `full` as measured together (`../one_bot/RESULTS.md`) | +11.8 ± 2.1 | +7.6 to +16.0 |

- **Why 12 and not 13 at the weak tables:** the rule adds the council's gain and the thinker's gain. In one bot they overlap. There the thinker added +0.5 ± 0.5 to the council, not the +1.8 it brings alone.
- **How much is measured and how much is guessed:** at weak tables nearly all of the lead is measured, and the guesses can take away 2.4 ± 1.3 of it. Among strong players the guesses are larger than what was measured, so more hands alone won't settle it.
- **What would move the figure most:** a better figure for the real one's bigger book, the largest of the guesses. The row with ten times the thinking time was meant to help too, but it was left out (section 5).

`results/rough.txt`, `results/better.txt` and `results/estimate.txt` are what the programs printed. `rows/rough/` holds the rows.

## 1. Pluribus's way beside ours

The left column is from the paper and its supplement as our own pages quote them (`../phase8b/README.md`, section 0; `../../STATE_OF_THE_ART.md`). Nobody's code was read or copied.

| Pluribus's documented way | What our engine has today | What is missing for the yardstick | What it may cost or bring |
| --- | --- | --- | --- |
| **The book:** 665 million betting sequences, 413 million of them met in training, 200 card groups a round, 12,400 core hours | `big-tree`: tree `six-mwi`, 200 card groups, 1,438.5 million rounds, 2.0 hours on 64 cores, so about 130 core hours | Nothing: both bots get `big-tree` | The same for both, so it can't show in the match. It counts against us only beside the real one |
| **When it thinks:** at every decision after the flop | `full` thinks in pots of two on the flop, turn and river; in bigger pots it plays the book | Thinking in pots of three and more that gives an answer for every hand at once | In our tests bigger pots brought +0.5 ± 3.9 in the direct match of a coarse file, and +2.32 ± 1.02 on R+. On paper almost nothing among strong files, 5.8 ± 2.4 at tables of callers |
| **Before the flop:** it thinks only after a raise more than one big blind from every size it knows, with four or fewer players left. Else it reads the raise as a known one, by lot | The reading by lot, yes. Thinking, only with two players left and with tables made beforehand | Thinking with three and four left, without tables | The outside bot's whole lead over `big-tree` (1.23 ± 0.10) comes from bet sizes `big-tree` never learned, 73% of it before the flop. A part of that can be won back here |
| **Where it starts:** at the beginning of the betting round, with every hand each player can hold | The same | Nothing | |
| **How deep, two players on the flop:** to the end of the hand | Stops at the turn card, with values worked out on the spot | A flop solved to the end | Unknown. A perfect opponent wins 2.3 ± 0.1% of the pot from our way, 10.3 ± 0.7% from the book |
| **How deep, three and more on the flop:** to the turn card or right after the second raise. Turn and river to the end | The same cut exists in our solver for bigger pots | Nothing in the rule | |
| **At the cut:** every player picks one of four ways to play on: the book, or the book leaning towards folding, calling or raising (times 5) | The same four, both players pick, in pots of two; the bigger pots have it too | Nothing in the rule | Letting only the opponent pick was -11.63 ± 8.87 in our heads-up test |
| **How it solves:** by drawing cards at random, later rounds with 500 card groups made for each flop | Pots of two: every card, exactly. Bigger pots: drawing whole hands, which left most hands with too few looks (-24.0 ± 7.4 before it was repaired) | One solver that draws the cards but carries all hands of a player at once. Later rounds with the book's 200 groups | The 500 fresh groups stay missing: a small minus against the real one |
| **A bet it doesn't know:** added to the tree, and the round is thought through again. Only the hand it really holds keeps its earlier moves | Added and thought through again. All its hands keep their earlier moves | Freezing one hand only | Probably tiny: one hand in about a thousand. We measure it |
| **What it plays:** the last round of the thinking | The average of all rounds. The last one exists as a switch | The last round for the move and the average for the guess about hands, in one bot | Heads-up the last round was -6.37 ± 8.66 against the average: not told apart |
| **What it believes about others' hands:** the book before the first thinking, after that the average of its last thinking | In pots of two always the book, plus 20% "could be anything" | The guess from the last thinking | Unknown. Our own river tests lost 0.6 to 5.2 to wrong guesses |
| **Time:** 1 to 33 s a decision, about 20 s a hand, two processors with 14 cores each | About 4 s for a round it thinks through, on one core | An arm with ten times the time | The match with ten times the time shows it |
| **Learning about opponents:** none, "a fixed strategy that does not adapt" | The council | Nothing: the yardstick has no council | The council is worth +10 to +13 at weak tables, almost nothing among strong ones |

**What Pluribus won**, so that nobody mixes it with our figures: +48 with an error of 25 thousandths of a big blind a hand against five professionals (that is 4.8 ± 2.5 bb/100), and +32 ± 15 (3.2 ± 1.5 bb/100) when one professional sat with five copies of it. Those are wins over people. Ours are wins over programs. They can't be compared number against number.

## 2. The recipe we built (PIR-1.1)

`PIR-1.0` stands in `../../ROADMAP.md`, section 6. This brings it up to date. It is one seat with a name of its own, `yardstick:` (`engine/crates/search/src/yardstick/`). The table says what was built, as of 26 December, 02:55 UTC; the last part of this section says where that differs from what this page planned at 01:16.

| Part | PIR-1.1 |
| --- | --- |
| The book beneath | `big-tree` in its small form (0.99 GB, sha256 05a2ae68...), its 200 card groups, its training. The same file as beneath our bot |
| Table | Six players, 100 big blinds, no rake, stacks full again every hand |
| When it thinks | At every decision after the flop, with any number of players. Before the flop only after another player's raise more than one big blind from every size on the menu, once four or fewer are left |
| Else before the flop | The book. A strange size is read as one of its two neighbours, by the pseudo-harmonic rule, by lot |
| Start | The beginning of the betting round. Before the flop: the first moment at which such a raise has been made and four or fewer are left |
| End | Two players: the flop to the turn card, the turn to the river card, the river to its end, as in our `full` (section 3 says why). Three and more: the flop to the turn card or right after the second raise, the river to its end, and the turn to its end with up to four players, to the river card with five or six. Before the flop: to the flop |
| At the cut | Every player still in picks one of the four ways to play on, the same for all ends he can't tell apart. The rest is played out on drawn cards with the book, in the real chips |
| The solver | Pots of two: the same engine and settings as our `full` (every card, exactly, stop at 0.4% of the pot). Three and more, and before the flop: a new one, linear CFR on drawn boards that carries all hands of a player at once. The round it starts in: every hand by itself. Later rounds: the book's 200 groups. Lines that the others play together less than one time in ten are followed only now and then and then count more, which is right on average and much quicker |
| Bet sizes | In pots of two the same as our `full`. In bigger pots the fixed ladder of `../phase8b/README.md`, 1.4, at most 2,000 decision points |
| A bet that isn't in the tree | Added, and the round is solved again from its start. None of its own earlier moves are kept |
| What it plays | Pots of two: the last iteration, like the real one. Three and more, and before the flop: the average |
| What it believes | Bayes' rule. The book's moves before the first solve, after that the average strategy of the round's last solve. No blind share |
| Opponents | It learns nothing about anybody |
| Clock | Pots of two: until 0.4% of the pot, at most 1,000 iterations. Bigger pots 300, before the flop 200. No clock, so a match repeats digit for digit. The time is reported |

### Where it differs from the real one

| | The real Pluribus | The yardstick | Which way it pushes |
| --- | --- | --- | --- |
| 1 | 12,400 core hours of training, its own hand-picked sizes | About 130 core hours, `six-mwi` | Yardstick weaker |
| 2 | 1 to 33 s on 28 cores | A few seconds on one core; an arm with ten times that | Weaker |
| 3 | 500 card groups for later rounds, made for each flop | The book's 200 | Weaker, a little |
| 4 | After the flop its book is an average of snapshots, kept without the true average | `big-tree` keeps the true average | Slightly stronger, if anything |
| 5 | Its solver for big trees draws every player's cards | Ours draws the board and carries all hands. With three and more players it overlooks that two opponents can't hold the same card | Fewer iterations needed; a small error in bigger pots |
| 6 | The ways to play on are stored as one drawn move each | The book's true shares | Less noise |
| 7 | Stops by the clock | Stops after a fixed number of iterations | None |
| 8 | Thinks to the end of the hand on the flop and turn with two players | To the next card, with values worked out on the spot | At equal time ours is the stronger (section 3). With 28 cores the real one goes deeper |
| 9 | Plays the last iteration everywhere | Only in pots of two. In bigger pots our solver draws cards, and one last iteration there is mostly luck: on small three-player rivers a perfect opponent took between 1 and 13% of the pot from it, 1% from the average | Yardstick stronger than the recipe at our few iterations |
| 10 | Keeps the earlier moves of the hand it holds | Keeps nothing. One hand in about a thousand | None that we could measure |
| 11 | Turn with five or six players: to the end | To the river card | A little weaker, in very rare pots |

### What still differs from our own thinking bot, in one line

What each believes about the others' hands (ours: the book and 20% "could be anything"; the yardstick: the average of its own last thinking), the average against the last round of the thinking, whether pots of three and more and strange raises before the flop are thought through, and no council in either. The solver, the values at the cut and the four ways to play on are the same in pots of two.

### What changed since the first page (01:16 UTC)

- **Pots of two use our own searcher.** The plan was a solver of its own for all pots. On four real flops, with four seconds each, it left a perfect opponent more than twice as much as ours. A yardstick that is weak only because we built it badly would flatter our bot.
- **Big pots play the average**, not the last iteration (row 9 above).
- **Nothing is frozen** (row 10).
- **So what is left between the two bots** is the five habits in `PLAN.md`, "Who plays". In short: the yardstick also thinks in big pots and before the flop; ours guesses more carefully.

## 3. What was decided before the matches

**The flop with two players: to the end, or to the turn card?** To the turn card, with our own searcher. Four real flops from `big-tree` (seed 1,319,123), about four seconds each on one core. The figure is what a perfect opponent wins, in % of the pot, judged on 98 drawn turn and river cards; less is better.

| Way | The average | The last iteration |
| --- | --- | --- |
| The book alone | 11.55 | |
| **Our searcher, to the turn card** (`98/16/s60`) | 2.33 | **2.26** |
| The recipe's solver, to the turn card | 4.10 | 16.94 |
| The recipe's solver, to the end of the hand | 9.76 | 9.92 |

Four flops are few. But the gap between the ways is far larger than the gap between flops, and only the first way fits our clock. In our searcher the last iteration costs nothing, so the yardstick plays it, as the real one does.

**How many iterations in bigger pots:** as many as take the time that our `full` takes for a decision. That is 300 after the flop and 200 before it. How long a solve takes on one core (16 practice hands with strange raises, seed 1,319,125):

| Where | Players | Solves | Mean time |
| --- | --- | --- | --- |
| Before the flop | 2 / 3 / 4 | 3 / 2 / 9 | 0.9 s / 2.7 s / 3.9 s |
| Flop | 2 / 3 | 5 / 1 | 3.9 s / 5.8 s |
| Turn | 2 / 3 | 5 / 1 | 4.7 s / 1.3 s |
| River | 2 | 2 | 0.05 s |

**Is a big pot thought through well enough in that time?** One spot of each kind, against a much longer solve. The figure is how much of a decision's chances lies elsewhere. Two equally long solves differ by about the same, because they draw different cards.

| Spot | A few seconds, as it plays | Two long solves from each other |
| --- | --- | --- |
| Before the flop, three left | 0.19 | 0.18 (400 iterations) |
| Before the flop, four left | 0.17 to 0.21 | 0.18 (150 iterations) |
| Flop, three players | 0.25 | 0.22 (400 iterations) |

So with its few seconds it comes about as near to a long solve as a second long solve does. That is still far from settled: where two moves are worth nearly the same, the shares wander. Three spots only.

## 4. The matches

The plan with its sizes and its reading rule is `PLAN.md`, written before the first counted hand.

| Row | What it asks |
| --- | --- |
| (a) Our `full` and the yardstick on the same hands, among strangers and at the open weak tables, counted at their forks (`../exam/thinker/README.md`) | Which way of thinking wins more over the plain book? |
| (b) One of ours among five yardsticks, and one yardstick among five of ours, the same cards | Who wins when they meet? |
| (c) The yardstick with ten times the time | How much of the gap is only the clock? |
| (d) Later, when council and thinking work in one bot: the whole bot beside it at the weak tables | How much does it bring that ours adapts? |

Never the held-out tables, never the sealed seeds.

## 5. From the yardstick to the real Pluribus: how the estimate will be made

**Written at 03:06 UTC on 26 December, before any row was opened**, so that the results can't bend the guesses. Nobody can play the real one, so this will always be an estimate. It has two halves.

**Ours against the yardstick** is measured: the reading rule in `PLAN.md`.

**The real one against the yardstick** is put together from these steps. Plus means: the real one is stronger. Among strong players, bb/100:

| Step | Guess | What it rests on |
| --- | --- | --- |
| **Its book is bigger and trained longer** | **+1.5 ± 1.0** | 413 million betting sequences against our 19 million, and about as much computing for each, or more. Two things we measured: four times the training was worth 0.75 ± 0.12 among the outside bot, and the outside bot, whose book learned more bet sizes with about 600 core hours, is 1.23 ± 0.10 ahead of ours. Thinking hides a part of a poorer book, so the two aren't simply added |
| **It has far more time** | twice what the row `ten` shows, with twice its error, averaged with the guess below (changed at 18:22 UTC on 26 December, before a hand of the row: `PLAN.md`) | It thought about 20 s a hand on 28 cores, which is over 100 times the work of the yardstick. The row measures the first ten times. The second ten times can hardly bring more than the first |
| **Finer card groups for the later rounds**, made for each flop | +0.2 ± 0.2 | More groups hardly showed in our own tests (200 were kept). A guess |
| **It plays the last round of its thinking in big pots too, and other small differences** | 0 ± 0.3 | Section 2, rows 4 to 11. They push both ways |

**If the row `ten` isn't played yet when the rough figure is made,** the guess for the time is +0.7 ± 0.7, until the row is there. **It won't be there:** on 26 December, 22:24 UTC, it failed its practice by a hair and was left out, before a counted hand. At its real pace it would have weighed 6% beside the guess (`PLAN.md`). So the guess stays. A perfect opponent wins 2.3% of the pot from the yardstick's flop and 11.6% from the book's (section 3), so most of what thinking can mend is mended in the first few seconds. Added at 06:13 UTC, still with no row opened.

**Which measured half counts where:** among strong players it is the row among strangers (reading rule, line 1), with the face-to-face figure beside it. `programs/estimate.py` adds the steps up and does nothing else.

**At tables of weaker players** the same steps count, and one thing on our side is added: the council. On `big-tree` without thinking it brings +12.77 ± 0.53 at our three weak tables (`../exam/next/RESULTS.md`). The real one has nothing like it. Whether that much is left when the council and the thinking work in one bot isn't known until row (d). Our weak tables are programs, and most of them are weaker than people who play for money, so for real people the figure would be smaller. How much smaller nobody has measured.

**What this can't settle:** the real one was measured against professionals, ours never was. Both halves are measured among programs. If the estimate comes out within two of its errors from zero, the page says "about level", whichever sign it has.

## Seeds

Block 1,319,121 to 1,319,160, "pluribus-yardstick", in `docs/research/seeds.json`, registered before the first counted hand.

| Seed | What for |
| --- | --- |
| 1,319,121 | Training of the small practice file (`programs/lab.sh`) |
| 1,319,122 | Clock practice |
| 1,319,123 | The flops of section 3 |
| 1,319,124 | Practice of the matches: spread, `odd`, time |
| 1,319,125 | Clock practice with strange raises, and the three spots of section 3 |
| 1,318,932, 1,318,934 to 936, 1,318,952 | Not ours: the search match's `outside`, its three weak tables, and its practice. The yardstick plays the same hands there, with the manager's word (`PLAN.md`) |
| 1,319,126, 1,319,131 to 1,319,134 | Not used |
| 1,319,135 to 1,319,137 | The other counted rows, one each (`PLAN.md`) |
| 1,319,141, 1,319,142 | D face to face with the yardstick, a row each (`PLAN.md`, "D face to face") |
| 1,319,138 to 1,319,140 | Kept for the whole bot, row (d) |

A clock practice also used a thousand times its seed plus a small number (1,319,122,000 and on, 1,319,125,000 and on). No counted hand comes from there.
