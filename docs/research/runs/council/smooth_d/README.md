# A smooth D: people nobody ever was, in place of 283 rows

**The plan was written on 30 December 2026, before any card was dealt for it.** $0, offline, our own programs only.

**Step 1 is passed by both shapes (12:50 UTC):** the made-up crowd lies like the recorded one, and it plays like it. The largest difference in ten habits is 0.8 points, and 2 were allowed. **Step 2 is passed too (15:03 UTC), with the small shape:** the made-up people foretell what players do as well as the 283 rows, and 21 figures are enough. What is left is step 3, the chips. Nothing is adopted.

**Changed at 12:40 UTC, before anything was read, after the manager's answer:** step 3 is a screen and adopts nothing. What passes goes along in the next whole bot, and that bot's own exam, with its usual bars, takes it or not. So step 3 is read once instead of twice, and nobody's bar is stretched. The rows leave only when our best bot no longer reads them.

**Like you're five.** Our bot has a little book about how people play. One chapter, called D, has a line for each of 283 real people. No names stand there, but each line is still about one single person, and we don't want to keep that. So we look at all the lines together and write down only the shape of the crowd: how careful people are as a rule, and how much they differ. Then we make up new people who fit into that crowd. After that the old lines can go. First we have to show that the bot plays as well with the made-up people as with the old lines.

## What is in the file today

- `engine/crates/council/data/doubles.bin` holds one small network for everybody and 283 rows: six style numbers, and how many hands that person played.
- **The council uses 16 of the rows, always the same ones:** first whoever played most, then always the one furthest from those already in (by the first five numbers). So what speaks in our bot today are the most unusual people of the crowd.
- Everything else in the file was learned from all of them together and stays as it is.

## Which distribution

I tried the shapes by leaving out a tenth of the people at a time and asking how well the others foretell them (`look.py`, `look.txt`; only sums over people are ever printed). Three of the six numbers are lopsided, so they are made even by a logarithm first ("bent").

| Shape | Figures to keep | Bits a person more than one bell with one thread | People behind each bell |
| --- | --- | --- | --- |
| **One bell, one thread, bent (the small one)** | 21 | 0 | 283 |
| One bell, full, bent | 30 | +0.06 ± 0.06 | 283 |
| Two bells, each number by itself, bent | 28 | +0.14 ± 0.11 | 115 and 168 |
| **Two bells, full, bent (the large one)** | 58 | **+1.08 ± 0.13** | 105 and 178 |
| Two bells, full, not bent | 55 | -0.17 ± 0.68 | 23 and 260: not allowed |
| Three bells, full, bent | 86 | +1.50 ± 0.28 | 8, 137 and 138: not allowed |

"One thread" means that one hidden number pulls all six along, each by its own strength. "Not allowed" is the folk's rule: at least 100 people behind every bell.

- **Two shapes go on, and no others: the small one and the large one.** The large one is clearly better at foretelling people. The small one keeps the fewest figures. Step 2 below chooses, by a rule that is fixed here.
- **How much somebody played isn't kept.** It hardly goes together with the style (0.26 of a spread at most), and today it only picks the first of the 16.
- **Figures are kept with two decimals.** That costs 0.035 bits a person.
- **Nobody lies further than three spreads from the middle of their bell, in any number.** The limit comes from the curve. The smallest and largest row are never used, because each of those is one person.

**One thing gets lost, on purpose.** The sixth number has a long tail, and ten people make 71% of its variance. No bell with 100 people behind it can hold that. The 16 of today differ there by 0.34, drawn ones by 0.07 to 0.19. I expect little from it: one spread of that number moves the network about a fifth as much as one of the first number. The chips below will say.

## How the 16 are drawn

1. Draw 283 new people from the distribution, with one fixed seed. As many as there are today, because the furthest 16 of a larger crowd stand further apart.
2. The first is the one nearest the middle of the crowd. The next 15 are picked as today, always the one furthest from those already in.
3. **The same 16 in every evening.** Kinds G and R are drawn once from a fixed seed too, and a council with a fixed `salt=` needs that. A new crowd every evening would be another question.
4. The seed is 1,321,581, fixed here before any crowd of it was looked at. **It is not drawn again if it turns out badly.**
5. The logarithm and the exponential are `folknet`'s own, so every machine draws the same people. A test holds one number for the 16.

In the program it is a word, `doubles=large` or `doubles=small`, off unless a name asks for it (`engine/crates/council`, `Trial::smooth`; the figures of both shapes in `data/styles.txt`, `tests/smooth.rs`). It isn't in the exam's list of words yet: what step 3 lets through is put there.

**What the drawn 16 look like already**, 300 crowds of the large shape against today's: of 26 figures (how far apart they stand, middle and spread of every number, for the 16 and for all), 24 lie inside the middle 95% of the drawn crowds. The two outside are the sixth number's. With the small shape 20 of 26 do.

## What has to be shown before the rows may go

In this order. Each step is read once, and a step that fails stops the rest. **All three only decide whether the smooth D goes along in the next whole bot.** That bot's exam is the repeat on fresh cards, and then the owner says the word.

### 1. The same crowd in numbers (minutes, `examples/crowd.rs`)

The 26 figures above for the crowd of seed 1,321,581, each beside the middle 95% of 2,000 crowds of the same shape. **Passes if at least 20 of the 26 lie inside.** That only guards against a freak draw: of 200 crowds tried, 199 (large shape) and 200 (small one) had 20 or more inside. All 26 would be too much to ask, since only about one crowd in four has them. That today's rows fit the large shape is known already (above), so it is no test any more.

Then their habits, the drawn 283 against the 283 rows, at tables of the plain file: how often they play a hand, raise before the flop, bet, and fold to a bet on each street. **Passes if every average lies within 2 points.** The spreads are told beside it and decide nothing. Both parts are asked of both shapes, and one that fails is out.

**What came out** (read once, 12:46 and 12:50 UTC; `results/`):

| | Large | Small | Asked |
| --- | --- | --- | --- |
| Figures of the crowd inside the middle 95% | 25 of 26 | 24 of 26 | 20 |
| Largest difference of ten habits, in points | 0.6 | 0.8 | 2 |
| | **passed** | **passed** | |

| Percent, 900,000 hands of each crowd's people beside the plain file | Rows | Large | Small |
| --- | --- | --- | --- |
| Plays a hand | 23.0 | 23.5 | 23.3 |
| Raises before the flop | 15.3 | 15.1 | 15.2 |
| Folds to a raise before the flop | 79.7 | 79.1 | 79.3 |
| Bets the flop, the turn, the river if it may | 41.7, 37.3, 34.3 | 41.7, 37.3, 34.9 | 41.5, 37.0, 34.2 |
| Folds to a bet on the flop, the turn, the river | 58.9, 53.5, 60.1 | 58.5, 53.3, 59.8 | 59.0, 53.3, 59.4 |
| Raises a bet after the flop | 9.6 | 9.5 | 9.5 |

How far people differ from each other is alike too (`results/step1_habits.txt`), only a little less among the drawn ones in their raises. Against 2,000 crowds instead of the 300 above, today's rows lie inside for 23 (large) and 20 (small) of the 26.

### 2. Bits a decision (`bits.sh`, `bits.py`)

`examples/bits.rs`, the same moves of the same players, with the old D and with the new ones in one run. Players: formula, amateur, learned, the folk's open people, `gut`. 40 sessions a kind for practice, 120 counted, the bits after 30 to 300 hands, by the pot, as in `../reading/`.

- **The figure:** the bits the average of all four kinds loses with the new D, less those with the old one. D by itself is told beside it.
- **The bar: that difference plus 2.5 errors stays under 0.010 bits, over the five kinds together.** From `../reading/README.md`: 0.13 bits were worth about 27 bb/100 with the usual caution, so 0.010 bits are about 2 bb/100, the most we allow in step 3 as well. That is a rough rate, since fewer bits don't always bring more chips.
- **The choice of the shape, on the practice evenings only:** the small one, if it loses at most 0.003 bits more than the large one. Otherwise the large one. Only the chosen one is read on the counted evenings.
- Three more crowds of the chosen shape (seeds 1,321,582 to 584) are told beside it, to show how much hangs on the draw. They decide nothing.

**The practice evenings chose the small shape** (14:04 UTC, 40 sessions a kind, `results/step2_practice.txt`). It loses 0.0001 ± 0.0004 bits more than the large one, and 0.003 were allowed. The large one was better at foretelling the rows themselves, but nothing of that is left at the table. More bits lost than with the rows, by the average of the four kinds:

| | Formula | Amateur | Learned | Folk | `gut` | All alike |
| --- | --- | --- | --- | --- | --- | --- |
| Large | +0.0028 ± 0.0010 | +0.0010 ± 0.0008 | -0.0007 ± 0.0010 | -0.0007 ± 0.0011 | -0.0002 ± 0.0015 | +0.0004 ± 0.0005 |
| **Small** | +0.0011 ± 0.0012 | +0.0012 ± 0.0009 | +0.0002 ± 0.0010 | +0.0013 ± 0.0011 | -0.0012 ± 0.0013 | **+0.0005 ± 0.0005** |

**The counted evenings: passed** (read once, 15:03 UTC, 120 sessions a kind, `results/step2_counted.txt`). The average of the four kinds loses **0.0004 ± 0.0003 bits** more than with the rows. With 2.5 errors that is 0.0011, and 0.010 were allowed.

| More bits lost than with the rows | Formula | Amateur | Learned | Folk | `gut` | All alike |
| --- | --- | --- | --- | --- | --- | --- |
| **The crowd that would go into the bot** | +0.0013 ± 0.0005 | +0.0013 ± 0.0005 | +0.0000 ± 0.0006 | -0.0004 ± 0.0006 | -0.0003 ± 0.0007 | **+0.0004 ± 0.0003** |
| Another draw, 1,321,582 | +0.0020 ± 0.0006 | -0.0005 ± 0.0005 | -0.0001 ± 0.0005 | +0.0026 ± 0.0008 | +0.0055 ± 0.0010 | +0.0019 ± 0.0003 |
| Another draw, 1,321,583 | +0.0033 ± 0.0008 | -0.0024 ± 0.0006 | +0.0000 ± 0.0007 | +0.0037 ± 0.0008 | +0.0074 ± 0.0011 | +0.0024 ± 0.0004 |
| Another draw, 1,321,584 | +0.0018 ± 0.0007 | +0.0002 ± 0.0005 | +0.0007 ± 0.0007 | +0.0022 ± 0.0008 | +0.0080 ± 0.0013 | +0.0026 ± 0.0004 |

- **Our seed was a good draw.** The three others lose 0.002 to 0.003 bits, clearly more than the rows but still far inside the bar. By the rough rate above that is about half a big blind in 100 hands. The seed was fixed before anybody looked, so this isn't a choice after the fact. But whoever draws a new crowd one day should expect the others' figures, not ours.
- **The rows were no lucky charm either:** 16 people whom nobody ever was do nearly the same work.

### 3. Chips, a screen (the long one: `free.sh`, `play.sh`, `read.py`)

B with the new D against B with the old one, the same cards, the same players. B is `trim-rise-0.02`, or the form our best bot has by then. **Passes if the difference less 2.5 errors stays above -2.0 bb/100 at the weak tables and above -0.5 among strangers.** This is no promotion and doesn't use the no-worse bar of 29 November, which stays what it is: for changes that save memory or time.

| | What is played | Passes if |
| --- | --- | --- |
| Weak tables | Five kinds, 1,000 sessions of 300 hands each | The average of the five passes the bar, and no kind is behind by more than 2.5 errors |
| Strong strangers | Five copies of `small` or of `second`, at least 1,000 sessions each. The practice evening says whether that is enough | The difference less 2.5 errors stays above -0.5 bb/100, and the council is open there in at most 1.1 times as many hands as with the old D |

**Why 5,000 sessions:** two forms of the council differed by about 37 bb/100 a session before (`../people/README.md`: ± 2.1 over 320 sessions). That gives an error of about 0.5.

- If the new D is exactly as good, the weak tables pass with a chance of about 0.91.
- If it is 0.5 worse, with 0.64. If it is 1 worse, with 0.28. If it is 2 worse, with less than 0.01.
- One kind alone has an error of about 1.2, so a loss of 3 at a single kind is caught only about half the time. Five such looks at a D that is just as good give a false alarm in about 3 of 100.

**Time:** more than I first wrote (9 hours). The false draws, the same program with the same number of forms, take about 3 minutes for 16 sessions. So the weak tables take about 16 hours on one machine. The kit cuts everything into 63 rounds of 7 blocks, 4 rounds (28 blocks) to a share of about 100 minutes: **16 shares**, on any number of machines, one after the other or side by side. It waits for idle machines: the exams of today come first.

**Read once,** when all shares have said that they are done, and only if every weak kind has at least 900 sessions. `read.py` prints no figure before that.

### If it fails

- Step 1 or 2 fails for both shapes: the rows can't be replaced this way. No third shape is tried on the same evenings.
- Step 3 or the exam fails: the word stays off. Then there is a choice for Kevin that no figure can make: take D's rows out anyway and pay what was measured, or keep them.
- Another way would then be single people from `people.bin` (kind P) in D's place. That file already keeps only a distribution. It is another question with another plan.

## When our best bot no longer reads them, the rows go everywhere

That is after the exam and the owner's word, not before.

| Where | What happens |
| --- | --- |
| `engine/crates/council/data/doubles.bin` | Network and bet sizes stay byte for byte. The rows make way for the distribution's figures |
| The audit's `programs/pops/doubles-{big,small}-{even,odd}2.bin`, four files (`big-even2` is the same file as the council's) | The same, each with a fit of its own and the same rule of 100 people |
| `examples/players/own.rs` (our own practice players, from the two odd files) and `tools/council`, which read those files | They draw from the distributions. Old figures made with the rows stay as they were read |
| `tests/data/full-doubles.txt` and the tests that hold D's exact figures | Made again. A test checks that no file of the crate has a row a person |
| `data/README.md` | Says what is in there now |
| `look.py` here | Can't run any more. `look.txt` stays |

**The name of our best bot changes with its data.** Until the owner has said yes to a bot with the smooth D, the frozen one keeps the old file.

**The history of the repository still holds the old rows** after that. Taking them out would mean rewriting it for everybody. That is Kevin's decision, and I don't propose it here.

## What this may cost

| Choice | Possible cost | Who would notice |
| --- | --- | --- |
| The sixth number's long tail is dropped | Expected near 0 | Step 3 |
| The first of the 16 is an ordinary person and no longer the busiest one | Expected near 0 | Steps 2 and 3 |
| One fixed crowd, which may be a poor draw | Not known | Step 2's three other crowds, step 3 |
| The whole change | Up to 2 bb/100 at weak tables could slip through the screen | The next whole bot's exam |

## Seeds, 1,321,581 to 1,321,620

| Seeds | What for |
| --- | --- |
| 1,321,581 | The crowd that would go into the bot |
| 582 to 584 | Three other crowds, only told |
| 585 | The 2,000 crowds of step 1 |
| 586 | Step 1's habits |
| 587, 588 | Bits, practice and counted |
| 589 | Chips, practice: time, size, the strangers' error |
| 590 to 594 | Chips, counted, the five weak kinds in the order formula, amateur, learned, folk, `gut` |
| 595 | Chips, counted, strong strangers |
| 596 to 617 | Held |
| 618 to 620 | Trying programs out, never counted |

Weak players come from the open ranges only: the exam's tuning seed 1,316,671 from session 200,000 on (`gut` too), the folk's open people of 1,317,859 from 180,000 on. The folk's sealed people and the held-out tables play nowhere.

`look.py` drew its crowds with the program's plain seed 5, before these were given out. It dealt no cards.

## Where it stands

- **The program is written and its tests pass**, on `main` of 30 December with the word `draws=real` in it. It is off unless a name asks for it.
- **Step 1 is passed by both shapes, step 2 by the small one.**
- **Step 3 is being played, 65 of its 441 blocks are there** (18:53 UTC, 9 of the 16 shares have begun; shares 1, 4 and 12 to 16 have no rows yet). It stands still while bigger questions go first. Nobody has opened a row.
- **The kit was mended at 18:53 UTC, for shares that go on after another job.** Such a branch holds this kit's commit in its history, but the other job's programs on its tip. The old `free.sh` stopped there with "the programs here aren't those of ...", and in a new container it wouldn't have found its rows. Now it takes its programs back and finds the rows in the history. Tried against a local copy of the repository with a stand-in for the poker program: the old kit stops, the mended one finds the 3 blocks of before and plays only the 4 that are missing. **What plays is the same:** the engine, the forms, the shape and the cards are untouched, so the blocks of before count.
- Also new: `free.sh pause` lets the block that plays end, pushes and stops. The last headline says "ALL ITS ROWS ARE THERE" only when the share is whole.
- **For the reading:** `gather.sh FOLDER` takes each share's newest pack from the branches' history and shows only how many blocks there are; then `python3 read.py FOLDER/blocks`.
- **A share is about 100 minutes.** A block took 3 minutes 42 seconds with the machine to itself (one block), and about 5 with tests beside it.
- The practice evening of step 3 was never played: it was stopped after 90 seconds for the evening's checks, and the counted shares began meanwhile on the manager's word. So nothing told us beforehand whether the sizes are enough. If there are too few sessions, the screen fails by its own rule even for a D that is just as good.
- The council's full tests with the smooth D in it all pass (18:36 UTC, 36 groups, 152 tests; 2 older ones are left out as always, they want a strategy file).
