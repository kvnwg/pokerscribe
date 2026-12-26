# The plan: an exam for our best bot when it thinks (26 December 2026, a proposal for the owner)

**Status: fourth draft, not for a decision yet.** The review is whole (`REVIEW.md` on `claude/exam-thinker-review-1`): **go, with changes.** Its points are in below, each with its answer at the end. Still open, all named there: a small lean of the program must be ruled out (rule 12 in `README.md`, playing), the noise on `big-tree` itself (after 09:00 UTC), and three things that others deliver. No rule of the exam has changed. How the counting works and what the trial showed: `README.md`.

## In plain words

Our best bot is a file with a council on top. We want to know if it gets better when it also **thinks** at the table. Thinking takes about a second a hand, so millions of hands as in today's exam would cost hundreds of dollars.

The way out: wherever the thinking bot does something else than its file, we play both moves out many times with the quick file and add up the differences. On average that is exactly what the thinking wins, and most of the luck is gone.

**What it takes:** about 600 core hours. That is $0 on free machines: **about 16 hours on ten of them, 11 on fifteen, 8 on twenty**, or about $23 on a rented one. Such an exam lets a bot through 99 times in 100 if thinking truly makes it 1 bb/100 better everywhere, 92 times if it is 1 better among strong players only, and about once in 10,000 if thinking adds nothing.

**What it can't see: hidden holes.** Our hole finder (BR6) trains against a file and can't play against a bot that thinks. The review took a book with some lines crossed out, called it "a thinker", and by these rules it won its prize. So the page of every such exam says it in its first lines, and the owner decides with open eyes.

**What went wrong on the way.** The first draft said: a bot we know to be bad must lose at one table, or the plan falls. It was played and **it won** there, in plain chips too. So the counting told the truth and my example was wrong. The draft fell by its own words. Then I asked for an example that is bad in plain chips first, and only after that for the exam to refuse it. That was played too: it lost 4.2 ± 0.6 in chips, and on fresh cards the new way refused it, at -3.5 ± 0.3. At one of the weak tables it loses 10.8 ± 0.4, so it can't get through a whole exam.

## What is asked

**Is our best bot with search better than our best bot without it?** Both sit in the same seat on the same cards: `big-tree` with today's council, once with search under it, once without. Search plays a hand wherever the council would do as the file does.

- **The win is the thinking's alone.** Both bots have the same file and the same council, so nothing that the file has won can count for the thinking.
- **If search sits on the plain file, without the council,** it can't be adopted at all: today's best has the council, and that alone is worth 12.77 ± 0.53 at the weak tables. Such a run answers another question, "does thinking help the file?". It may choose a setting, never a bot.
- **A bot with a new file and search at once** isn't asked here either. The new file sits today's exam first, by itself.

## How noisy it is, and what it takes

Measured on a lab file, not guessed: council with search minus council, 6,000 hands a table, small pots looked at less often, as the exam would do. "Spread" is how far one dealt hand is off, in big blinds. Smaller is better, and half the spread needs a quarter of the hands.

| Five of | Spread, everybody's possible hands averaged | Spread, only the bot's own averaged | Used below | Core seconds a dealt hand |
| --- | --- | --- | --- | --- |
| Our lab stranger | **1.34** | 2.58 | 1.3 | 0.24 |
| `formula` | 1.46 | **2.59** | 2.6 | 0.27 |
| `amateur` | 3.65 | **4.14** | 3.7 | 0.26 |
| `learned` | 0.94 | **1.96** | 2.1 | 0.24 |
| Copies of the file | not played with the council | | 1.7 | |

- **Bold is the way the exam would use.** At the weak tables it's the worse one, for a reason given under "What would change".
- **"Used below"** puts these rows together with those of search alone (`README.md`). At `amateur` a single hand made 80% of the noise in this row, so its own figure is shaky.
- **The time below is 0.6 to 0.7 core seconds a hand,** more than in the table: the search that we would judge thinks about 1.7 times as long as the lab's, and the real file is bigger. The first practice of the real pair on `big-tree` fits it (1.6 seconds of thinking a hand if no hand is skipped, and skipping saves four fifths).
- These rows say how noisy the counting is. They're far too short to say who is better.

`python3 sizes.py` gives this. Eleven tables, each played twice on fresh cards; `amateur`, the noisiest, gets twice the hands. The last columns say how many of 100 such bots get through.

| Hands a table and test | Error of one test: strong files, weak tables | Core hours at the tables | Rented | Thinking adds 0 | 1 everywhere | **1 among strong players only** | 2 among strong players only | 1 among strong, 0.5 worse at weak tables | 2 at weak tables only |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 50,000 | 0.32, 0.63 | 211 | $8 | 0 | 52 | **22** | 38 | 7 | 40 |
| 75,000 | 0.26, 0.52 | 317 | $12 | 0 | 84 | **57** | 67 | 24 | 76 |
| 100,000 | 0.22, 0.45 | 422 | $15 | 0 | 96 | **82** | 86 | 44 | 93 |
| **125,000 (by the rule below)** | 0.20, 0.40 | 528 | $19 | 0 | 99 | **92** | 94 | 62 | 98 |
| 150,000 | 0.18, 0.37 | 633 | $23 | 0 | 100 | **97** | 97 | 75 | 99 |

### The rule for the size

**Written on 26 December 2026, 04:38 UTC, before anybody has read the noise of `big-tree`.** The newest rows say that thinking under the council won nothing at weak tables, so a good bot may have to win among strong players alone. That case sets the size:

1. **The size is the smallest step of 25,000 hands a table and test at which a bot that is truly 1 better among strong players, and level at the weak tables, gets through 90 times in 100** (`python3 sizes.py smallest`). By the lab's noise that is 125,000.
2. **Which noise.** At each table the larger of two spreads: the lab's (above) and `big-tree`'s own, with small pots looked at less often, by the way of averaging that the exam uses. `big-tree`'s come from `claude/one-bot-1` (the three weak tables) and `claude/search-road-1` (strong ones). A table that nobody played on `big-tree` gets the lab's spread, times what `big-tree`'s were larger on average at the tables of its kind that were played, never less than once.
3. **It is worked out once, before the first judging hand, and then it is fixed.** Nobody plays on "until the error is small": that would stop just when a big hand is still missing.
4. **If the rule asks for more than 200,000,** the owner is asked again, because of the hours. If the noise is a third larger at every table, that happens: 225,000 hands.
5. **Never under 50,000.** In short runs luck passes more often than the bell curve says (the review: once in 3,400 exams at 2,500 hands a table).

### The hours

From one command on each machine to the last row, with building and fetching files, and with the attackers (84 core hours):

| Free machines | Everything | Without our own two strangers' files, then their parts |
| --- | --- | --- |
| 10 | 16.0 hours | 11.9, then 4.1 |
| 15 | 10.8 | 8.2, then 2.6 |
| 20 | 8.3 | 6.2, then 2.1 |

All machines end together, and what needs our own strangers' files comes last on each, so the exam can begin without them. Who plays what: `kit/README.md`, or `python3 kit/kit.py machines 15`. **These hours are provisional** until the kit has practised on `big-tree`.

In plain chips each strong table would need about 3.8 million hands for the same error instead of 100,000, and the bot would have to think in all of them.

## The rule

As strict as for a plain file today, and nothing is softer:

| | Today, for a bot that searches | Here |
| --- | --- | --- |
| A clear win | 2.5 errors in test 1 and 2.5 again in test 2, on fresh cards; among strong files also 2 errors against the strangers, both tests together | The same |
| No weak kind clearly worse than | 3 | **2**, as for a plain file |
| Strong files, and the strangers alone, not worse than | 3 | **0.75**, as for a plain file |
| One strong file alone among five of it wins no more than | 3 | **0.75**, as for a plain file |
| fcpa6 and wide-T win no more than from the fixed file R+ plus | 10 and 20 | The same |

All of it with the error counted against the bot, against today's best and against R+. What today's best wins more than R+ is known from the exam of 25 December and is added with its error (`kit/settings.json`, "known"), so R+ needn't play again.

**A second try.** A bot sits once. It may sit again only if the bot was changed or a fault was found in the exam, always on fresh cards, and the page names every try. Why: a bot that is truly 0.5 better passes about 27 times in 100 (at 125,000 hands). Three tries would make that 61.

**Which bots may sit here.** Only those whose play can't be written down as a file. If it can, the bot sits as a file, with BR6.

**The choice between A and B in the first draft is gone.** It came from a guess of mine: five seats that think would bring five times the noise. Played, they bring less than one does (0.62 bb a hand against 0.93), because a hand is over for the count when the one stranger folds. So the strict limit holds in both seatings.

## The attackers

fcpa6 and wide-T sit alone against five of the bot, as today. On the lab file both win clearly less from a searching bot than from the plain file: fcpa6 34.7 ± 6.2 less, wide-T 172 ± 27 less.

| | Hands | Error that search adds | He passes his limit half the time if he truly wins this much more than from the file | Core hours |
| --- | --- | --- | --- | --- |
| fcpa6 | 40,000 | 2.1 | 3.9 | 17 |
| wide-T | 20,000 | 7.5 | 1.1 | 67 |

- **wide-T is dear and rough.** 20,000 hands are enough only because I expect him to win *less* from a bot that searches, as he did on this lab file and on a practice file of `claude/many-cores-1` (308 ± 48 less in 480 hands). If the first figures on `big-tree` don't show that, he needs 40,000, and the exam 67 core hours more. This is fixed before the first judging hand.

- **fcpa6 plays the fixed file's first round, in both halves of his figure.** Before the flop he plays a file, in today's exam R+. The instrument had let him play `big-tree`'s, so the two figures that are added were of two different men (the review found it). It can be told now (`--his`), with tests. It needs R+ cut down to its first round, 28 MB, which the manager has to deliver. On the review's lab file the two men were 2.0 ± 1.7 apart.
- He knows the bot's chances with every hand, its thinking included, so he plays otherwise than against the file. Both kinds of changes are counted, the bot's and his.
- He meets the council without notes, as today. "Passed the attackers" stays a sentence about these two attackers and the file with search.
- **Somebody who fools the council's notes is a test of its own,** for today's council too. With search under it, that test has to be played again before this bot can be adopted. `claude/one-bot-1` has it ready with a rule of its own (`runs/one_bot/README.md`, "Safety"), and a free machine plays it. Its answer stands beside the exam's page. It isn't in the hours above.

## What would change in the exam's rules

Each line needs the owner's yes. **All of it is for bots that think. Nothing changes for a plain file.** Lines 7 to 9 came with the review, and each makes the exam stricter or its page plainer.

| | Today | New |
| --- | --- | --- |
| **1. What decides** | Chips alone | The changed moves, played out both ways. The chips stand beside them on the page |
| **2. The limits** | 3 everywhere for a searcher | A plain file's: 2 and 0.75. Stricter |
| **3. The size** | An error of 1.25 a test is enough for a searcher | Fixed beforehand, by the table above |
| **4. Small pots** | Every hand counts once | A hand with less than 20 big blinds in the pot at the flop is looked at less often and then counts more. The average stays the same |
| **5. R+** | Plays along | Its distance to today's best is taken from the exam of 25 December |
| **6. A bot with a clock** | Not said | Refused: it must think a fixed number of rounds, or the same exam gives other moves on another machine. **And the bot that plays is the bot that was judged:** no way out "after so many seconds", at the table neither. With one it is another bot, and sits again |
| **7. Who sits here** | Not said | A bot whose play can be written down as a file sits as a file, with BR6 |
| **8. A second try** | Not said | Only if the bot was changed or a fault was found, on fresh cards. The page names every try |
| **9. Hidden holes** | Not said | A file with known holes (`cut`) sits every exam beside the bot, as if it were a thinker. If no table refuses it, the page begins with "nobody has looked for hidden holes in this bot" |

**One change of the first draft is taken back:** the exam needn't look into the weak players' own chances (the first draft asked for that). The judging players stay as closed as today. The price is more noise at the weak tables, and it's in the sizes above. With their books open, `formula` and `learned` would need a third of the hands, `amateur` two thirds.

**What stays:** the strong files, strangers among them; the three kinds of weak players, new ones every 300 hands; the attackers' limits; each judging seed used once; BR6 not for a searcher; adoption only on the owner's word.

**The exam checks itself every time, and says nothing if one of these fails:**

1. The file under a second name reads exactly 0.
2. The bot, asked about all its hands at once, says the same for its own hand as at the table.
3. A bot that is bad for certain is refused: the quick thinker at the `amateur` table, a million hands.
4. That quick bot's changed moves agree with its plain chips within 3 errors, there, among strong files and at a second weak table, a million hands each.
5. 4,800 hands of two tables are played twice, on two machines, and every figure comes out the same to the last digit.

**And one look that decides nothing, but opens the page: `cut`.** `big-tree` without its moves under 10%, under the council, on the bot's own cards at every table, held against the bot's own limits. It costs less than a tenth of the time. The two attackers aren't asked about it, to save the hours; in the earlier exams they let the fixed file's `cut` pass.

## What could still be wrong

1. **It can't see a hidden hole.** Nothing stands in for BR6, and nobody knows a quick replacement. The review ran `cut` on its lab file: +1.15 ± 0.03 among copies, +1.50 ± 0.04 among strangers, +2.90 ± 0.07 at `amateur`, no limit broken, and this kit's judge said "passes". Thinking can do what `cut` does: play some moves never that the file plays sometimes. The new sharpness makes it easier, because small wins become clear and rare big losses don't.
2. **OPEN: a small lean of the program.** The review's 12 million hands and my rows together rule out more than about 0.1 upwards, if it is the same at every table (-0.17 ± 0.13). 24 million hands of one quick bot at two tables are playing (rule 12).
3. **OPEN: the noise on `big-tree` itself.** The figures above are a lab file's, whose cards are sorted into 10 groups instead of 200, and 6,000 hands a table: for `amateur`'s 4.1 anything from 2.1 to 6.0 is possible (90 of 100, by the review). If the spread is a third larger, the same error takes 1.8 times the hands. The rule for the size above takes care of it.
4. **A bug that only real thinking shows.** With real search the chips are too noisy to see a small one. Two rows with quick searchers narrow it (rule 8).
5. **A few big pots carry most of the noise,** the ten largest hands of a row of 5,000 about 70% of it. In a short run the stated error is itself uncertain. The page of an exam names that share.
6. **The council's notes come partly from hands without search,** where a small pot isn't looked at, or where the one stranger among five of the bot has folded. It is the one thing that isn't exact. Search changes few moves and the notes are about the others, so I expect nothing that can be seen. Rule 14 measures it with `cut` in search's place, playing now.
7. **The strangers' limit is read on their average,** as for plain files today. The bad bot lost 3.5 among one kind of stranger and won 3.1 among another. What stopped it for certain was a weak table.
8. **The attackers are no cleverer than today.** An attacker who learns during a session doesn't exist in our exam, for files either.

## The review, answered

`REVIEW.md` on `claude/exam-thinker-review-1`, 26 December, 04:20 UTC: **go, with changes.** It took the counting apart, with a small exact game of its own and 12 million hands against plain chips, and couldn't break it. What it still wants before the owner says yes:

| Its point | Answer |
| --- | --- |
| 1. Hidden holes: three lines, and `cut` among the checks | In: lines 7 and 9 of the rules, `cut` at every table of the kit, and the page's first lines come from what became of it (`holes` in `kit/kit.py`, tested) |
| 2. The column "strong players only", and the rule for the size before `big-tree`'s noise is read | In, above. The size goes from 100,000 to 125,000 |
| 3. fcpa6 with R+'s first round in both halves, with a test | In: `--his`, two tests, and the kit asks for the file. **Open: R+'s first round itself** |
| 4. A line about a second try | In: line 8 |
| 5. Rule 12's rows and `big-tree`'s own noise | **Open.** Rule 12 at about 05:00 UTC, the noise after 09:00 |
| 6. `thinker` among copies of `big-tree`, one short row | Played by `claude/anchored-1` in 300,000 hands, by forks: **+25.16 ± 0.44**. The same bot loses 3.54 ± 0.27 among strangers with coarser cards and 10.81 ± 0.42 at `amateur`. So the exam does refuse a bot that shines among its copies |
| 6. One part played twice, on two machines | In: check 5. On one machine, with one thread against two, it came out the same to the last digit, but that was a dry run of 80 hands a table with 5 changed moves in each |
| 7. The test against somebody who fools the council's notes, with search under it | `claude/one-bot-1` has it ready with its rule. **Open: it has to be played** |
| Smaller: the bot that plays is the bot that was judged | In: line 6 |
| Smaller: fix the hands, never the error | In: point 3 of the rule for the size |
| Smaller: the notes from hands without thinking, measured | Rule 14 in `README.md`, playing |
| Smaller: needless noise in the chips of a bot that folds before the flop | Mended in the program, with a test. The figures that count never had it |

Its first page (02:22 and 02:40 UTC) was about the first draft. All its points were right, and the third draft closed them: both bots have the same file, the win is the difference, there is no choice between A and B, and hands and thinking time come from the same rows.

## What I need

Not yet a yes. When the open points are closed: a yes or no to the nine lines, a word on who plays it (free machines or a rented one), and the judging seeds. Nothing paid starts from here.
