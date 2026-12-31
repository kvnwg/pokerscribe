# A smooth D: people nobody ever was, in place of 283 rows

**The plan was written on 30 December 2026, before any card was dealt for it.** $0, offline, our own programs only.

**Step 1 is passed by both shapes (12:50 UTC):** the made-up crowd lies like the recorded one, and it plays like it. The largest difference in ten habits is 0.8 points, and 2 were allowed. **Step 2 is passed too (15:03 UTC), with the small shape:** the made-up people foretell what players do as well as the 283 rows, and 21 figures are enough. **Step 3 is passed too (read once, 31 December 2026, 07:12 UTC):** over 5,040 sessions at weak tables the bot with the made-up people is 0.60 ± 0.49 bb/100 ahead of the one with the rows, and among strong strangers it plays the same (+0.05 ± 0.07). So the smooth D goes along in the next whole bot, and that bot's own exam decides. **The word for it, `doubles=small`, stands on `main`'s code since 31 December 2026, 08:50 UTC, off unless a name asks for it.** Nothing is adopted, and the rows are still there.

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

In the program it is a word, `doubles=large` or `doubles=small`, off unless a name asks for it (`engine/crates/council`, `Trial::smooth`; the figures of both shapes in `data/styles.txt`, `tests/smooth.rs`). The exam's list of words has it since step 3 was passed, with `small` as the only value.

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

**What came out: passed, all four rules** (read once, 31 December 2026, 07:12 UTC, all 441 blocks, `results/step3.txt`). 1,008 sessions of 300 hands at each table, bb/100, priced:

| | New D less the rows | Hands in which the council is open, new and old | Asked |
| --- | --- | --- | --- |
| `formula` | +0.19 ± 1.00 | 81.2% and 81.4% | not behind by more than 2.5 errors |
| `amateur` | +0.01 ± 0.94 | 77.8% and 78.1% | the same |
| `learned` | +1.03 ± 0.72 | 63.3% and 63.4% | the same |
| Folk | +0.95 ± 1.02 | 74.7% and 74.5% | the same |
| `gut` | +0.84 ± 1.63 | 79.0% and 79.6% | the same |
| **The five weak kinds** | **+0.60 ± 0.49**, less 2.5 errors -0.63 | 75.2% and 75.4% | above -2.0 |
| Five copies of `small`, of `second` | +0.11 ± 0.11, -0.01 ± 0.09 | 0.45% and 0.46%, 0.16% and 0.17% | |
| **Strangers, both** | **+0.05 ± 0.07**, less 2.5 errors -0.13 | 0.96 times as often | above -0.5, and 1.1 times at most |

- **No kind of weak player is behind,** and the bot opens to them as often as before. The +0.60 is no gain that we may claim: it is 1.2 errors, and in plain chips it is +0.03 ± 0.71.
- **What this doesn't say:** it was played with B (`trim-rise-0.02`) without the thinking and without the new words of our best bot since 31 December (`door`, `fits`, `shout`, `ahead`, `trust`). Those let the council speak more often, so D speaks more often too. The crowd was tried in no trick of somebody who knows it either. The next whole bot's exam plays both.

### If it fails

- Step 1 or 2 fails for both shapes: the rows can't be replaced this way. No third shape is tried on the same evenings.
- Step 3 or the exam fails: the word stays off. Then there is a choice for Kevin that no figure can make: take D's rows out anyway and pay what was measured, or keep them.
- Another way would then be single people from `people.bin` (kind P) in D's place. That file already keeps only a distribution. It is another question with another plan.

## What has to change, so that the rows go and the 21 numbers come

**The first part is done (31 December 2026). The second waits for the next whole bot's exam and the owner's yes to a bot that no longer reads the rows.**

**First, the word (it changes no move of any bot that doesn't say it):**

1. **Done:** the commit 716a246f0 stands on `main` of 31 December (fd0f6d12f), as one commit. The doubles were made faster there since, so four files clashed (`src/doubles.rs`, `src/agent.rs`, `examples/players/seeds.rs`, `tools/exam/make_config.py`), all in lists or beside each other. They were joined by hand.
2. **Done:** `doubles` is in the exam's `NEW_COUNCIL_MORE`, with `small` as the only value. `large`, `rows` and anything else are refused.
3. The next whole bot's name says `doubles=small`. Its exam is the repeat on fresh cards.

**What was checked on `main`'s code:**

| Question | Answer |
| --- | --- |
| Does a bot without the word play as before? | Yes. `main`'s own program and the joined one played B and the council of `next` on the same cards, 4 sessions of 200 hands each: five `formula` players, five of the folk's open people, and a mixed table. The results and the lists of moves in which they leave the plain file (498, 288 and 57 rows) are the same to the byte |
| With the word, is it the D that passed step 3? | Yes. One counted block of step 3, 16 sessions with `gut`, played again with the program on `main`'s code: the results with the rows and with the word are the same to the byte as the counted ones |
| Does the whole best bot open with the word, as the play table opens it? | Yes, with the thinking and its mend. It answers a spot that is put to it, and it played 200 hands with two weak players and three strong strangers: 331 moves, none against the rules |
| Do the exam's words and the engine's agree? | Yes, by the test that compares the two lists |
| The tests | The council's all pass (182 tests), and so do those of the play table and the exam (146). Two older ones on each side are left out as always. One new test plays the best bot with the word at the play table as in the exam, another reads its name and finds that only the doubles differ |

**How often `next` with the word plays another move than `next`: in 10.7% of its moves,** about one in nine, or in 18% of the hands. That is at tables of five weak players, told that it sits alone, the council without the thinking. `next` played, and the one with the word sat in the same chair, heard the same hands and said what it would do. 8 sessions of 300 hands a kind, seed 1,321,596:

| | Moves of `next` | The word moves otherwise | The plain file moves otherwise |
| --- | --- | --- | --- |
| `formula` | 4,502 | 10.6% | 22.2% |
| `amateur` | 4,628 | 11.1% | 23.9% |
| `learned` | 4,190 | 10.4% | 18.3% |
| **All** | **13,320** | **10.7%** | **21.6%** |

- That is more than I expected: half as often as the whole council changes the plain file. Two thirds of it is before the flop (979 of 1,424).
- **It says nothing about better or worse.** Step 3 did that for B, and there the two came out level. For `next` itself, with its new words, only the next whole bot's exam will say it.
- The program is `examples/chair_look.rs` of the play table, mode `beside`.

**Then, after that exam and the owner's yes, the rows go everywhere, in one commit:**

| Where | What happens |
| --- | --- |
| `engine/crates/council/data/doubles.bin` | The network and the bet sizes stay byte for byte. The 283 rows are cut off: the number of people becomes 0 |
| `engine/crates/council/data/styles.txt` | Only the small shape stays, 21 figures. `large` goes, and so do the seeds of the three other crowds |
| `src/models.rs`, `files()` | The 16 doubles are the most unlike of the 283 people drawn with seed 1,321,581, for every council. `with_smooth` and the places behind the 16 go |
| `src/doubles.rs` | `from_bytes` refuses a file with a row a person. `unlike` goes, `furthest` does its work |
| `src/agent.rs`, the word `doubles=` | `small` stays as a word that changes nothing, so that the bot's name still reads. **`rows` and a name without the word are refused**, or an old name would quietly play another bot |
| The audit's `programs/pops/doubles-{big,small}-{even,odd}2.bin`, four files (`big-even2` is the same file as the council's) | The same cut. The two odd ones (148 and 245 people) get a small shape of their own, by the same rule of 100 people a bell, before their rows go |
| `examples/players/own.rs` (our own practice players, from the two odd files) | Its table of doubles, letter D, draws its people from those two shapes. Its figures from before and after can't be put side by side. **The exam's weak tables aren't touched:** none of their kinds reads these files |
| `tools/council/job.py`, `make_config.py`, `prototype/spots.py`, `council_full_size/council.json`, the audit's `x24` scripts | They read the four files with their rows. They are finished runs: each gets a line that says from which commit it can be played again. No new form of them |
| `tests/port.rs` and `tests/data/full-*.txt`, `tests/draws.rs`, `tests/shy.rs`, `tests/smooth.rs` | Whatever holds D's exact moves is made again. The comparison with the prototype move for move ends for councils with a D, since the prototype has the rows |
| A new test | No file of the crate and none of the audit's four has a row a person: the number of people in them is 0, and each file is exactly as long as its network and its bet sizes |
| `data/README.md` | Says what is in there now |
| `look.py`, `examples/crowd.rs` here | Can't run any more without the rows. `look.txt` and `results/` stay |

**The name of our best bot changes with its data.** Until the owner has said yes to a bot with the smooth D, the frozen one keeps the old file. Afterwards the older bots can only be played from a commit before the change.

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
| 596 | How often `next` with the word moves otherwise, and the whole bot's 200 hands |
| 597 to 617 | Held |
| 618 to 620 | Trying programs out, never counted |

Weak players come from the open ranges only: the exam's tuning seed 1,316,671 from session 200,000 on (`gut` too), the folk's open people of 1,317,859 from 180,000 on. The folk's sealed people and the held-out tables play nowhere.

`look.py` drew its crowds with the program's plain seed 5, before these were given out. It dealt no cards.

## Where it stands

- **The word stands on `main`'s code of 31 December, and its tests pass.** It is off unless a name asks for it.
- **Step 1 is passed by both shapes, step 2 by the small one.**
- **Step 3 is passed as well** (31 December 2026, 07:12 UTC): all 441 blocks came from 16 shares on as many machines, no block came in two forms, and every form had the names and the 300 hands that the plan asks for. It was read once.
- **What is next:** the next whole bot's exam with the word in its name. The rows go only after that and the owner's yes. See "What has to change" above.
- **The kit was mended at 18:53 UTC, for shares that go on after another job.** Such a branch holds this kit's commit in its history, but the other job's programs on its tip. The old `free.sh` stopped there with "the programs here aren't those of ...", and in a new container it wouldn't have found its rows. Now it takes its programs back and finds the rows in the history. Tried against a local copy of the repository with a stand-in for the poker program: the old kit stops, the mended one finds the 3 blocks of before and plays only the 4 that are missing. **What plays is the same:** the engine, the forms, the shape and the cards are untouched, so the blocks of before count.
- Also new: `free.sh pause` lets the block that plays end, pushes and stops. The last headline says "ALL ITS ROWS ARE THERE" only when the share is whole.
- **For the reading:** `gather.sh FOLDER` takes each share's newest pack from the branches' history and shows only how many blocks there are; then `python3 read.py FOLDER/blocks`.
- **A share is about 100 minutes.** A block took 3 minutes 42 seconds with the machine to itself (one block), and about 5 with tests beside it.
- The practice evening of step 3 was never played: it was stopped after 90 seconds for the evening's checks, and the counted shares began meanwhile on the manager's word. So nothing told us beforehand whether the sizes are enough. They were: the errors came out as planned, 0.49 at the weak tables and 0.07 among strangers.
- The council's full tests with the smooth D in it all pass (18:36 UTC, 36 groups, 152 tests; 2 older ones are left out as always, they want a strategy file).
