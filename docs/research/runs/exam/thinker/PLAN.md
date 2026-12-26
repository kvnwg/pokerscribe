# The plan: an exam for our best bot when it thinks (26 December 2026, a proposal for the owner)

**Status, 26 December, 09:05 UTC: the owner said yes at 08:46 UTC** ("lets do it", to the question whether this exam may start if all checks pass; recorded by the manager in 9b9aba998, together with the judging seeds). **What was asked is the fourth draft below, confirmed by the review** (`REVIEW.md` on `claude/exam-thinker-review-1`, "The last look"). None of the nine lines has changed since; line 5 says one word more plainly. The programs have practised on `big-tree` without an error, a small lean of the counting is ruled out, search's own code agrees with plain chips, and one of the two attackers finds hidden holes in `big-tree` at the limit proposed here. **Still open, all named below:** the noise on `big-tree` itself (after 09:00 UTC, the rule for it stands), the searcher that the deciding test names, the reading of tiny bets (its own yes or no), the test against somebody who fools the council's notes, a longer row about those notes (rule 14b), and what others deliver. No judging hand is played. `kit/README.md` says what still has to be filled in before the first one. How the counting works and what the trial showed: `README.md`.

## In plain words

Our best bot is a file with a council on top. We want to know if it gets better when it also **thinks** at the table. Thinking takes about a second a hand, so millions of hands as in today's exam would cost hundreds of dollars.

The way out: wherever the thinking bot does something else than its file, we play both moves out many times with the quick file and add up the differences. On average that is exactly what the thinking wins, and most of the luck is gone.

**What it takes** for a bot that thinks on every street: about 930 core hours. That is $0 on free machines: **about 24 hours on ten of them, 16 on fifteen, 12 on twenty**, or about $34 on a rented one. (The draft that the owner saw said 640 and 17, 11 and 9: the second practice came out a third slower, and the hours now stand on the slower machine.) A bot that thinks on the river alone needs far less, see "The hours". Such an exam lets a bot through 99 times in 100 if thinking truly makes it 1 bb/100 better everywhere, 92 times if it is 1 better among strong players only, and about once in 10,000 if thinking adds nothing. These are the tables alone. The two attackers can still refuse it, by bad luck 4 times in 100 (fcpa6) and 18 times (wide-T) if they win just as much from it as from today's best. In the lab both won far less ("The attackers").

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
- **The times below are `big-tree`'s own,** from the kit's practice on 26 December (four sessions a part, two machines, the slower one counts): 0.8 core seconds a hand at the tables, 1.2 where one stranger sits alone, 1.0 for fcpa6 and 6 to 8 for wide-T. They are rounded up, and `cut` is in them. The search that we would judge thinks about 1.7 times as long as the lab's, and the real file is bigger.
- These rows say how noisy the counting is. They're far too short to say who is better.

`python3 sizes.py` gives this. Eleven tables, each played twice on fresh cards; `amateur`, the noisiest, gets twice the hands. The last columns say how many of 100 such bots get through.

| Hands a table and test | Error of one test: strong files, weak tables | Core hours at the tables | Rented | Thinking adds 0 | 1 everywhere | **1 among strong players only** | 2 among strong players only | 1 among strong, 0.5 worse at weak tables | 2 at weak tables only |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 50,000 | 0.32, 0.63 | 313 | $11 | 0 | 52 | **22** | 38 | 7 | 40 |
| 75,000 | 0.26, 0.52 | 470 | $17 | 0 | 84 | **57** | 67 | 24 | 76 |
| 100,000 | 0.22, 0.45 | 627 | $23 | 0 | 96 | **82** | 86 | 44 | 93 |
| **125,000 (by the rule below)** | 0.20, 0.40 | 783 | $29 | 0 | 99 | **92** | 94 | 62 | 98 |
| 150,000 | 0.18, 0.37 | 940 | $34 | 0 | 100 | **97** | 97 | 75 | 99 |

### The rule for the size

**Written on 26 December 2026, 04:38 UTC, before anybody has read the noise of `big-tree`.** The newest rows say that thinking under the council won nothing at weak tables, so a good bot may have to win among strong players alone. That case sets the size:

1. **The size is the smallest step of 25,000 hands a table and test at which a bot that is truly 1 better among strong players, and level at the weak tables, gets through 90 times in 100** (`python3 sizes.py smallest`). By the lab's noise that is 125,000.
2. **Which noise.** At each table the larger of two spreads: the lab's (above) and `big-tree`'s own, with small pots looked at less often, by the way of averaging that the exam uses. `big-tree`'s come from `claude/one-bot-1` (the three weak tables) and `claude/search-road-1` (strong ones). A table that nobody played on `big-tree` gets the lab's spread, times what `big-tree`'s were larger on average at the tables of its kind that were played, never less than once. If none of its kind was played (nobody plays the other seating), the average over all tables that were. (`python3 sizes.py smallest formula=... second=...` works it out; this sentence and the program were added at 05:10 UTC, still before any of that noise was read.)
3. **It is worked out once, before the first judging hand, and then it is fixed.** Nobody plays on "until the error is small": that would stop just when a big hand is still missing.
4. **If the rule asks for more than 200,000,** the owner is asked again, because of the hours. If the noise is a third larger at every table, that happens: 225,000 hands.
5. **Never under 50,000.** In short runs luck passes more often than the bell curve says (the review: once in 3,400 exams at 2,500 hands a table).

### The hours

From one command on each machine to the last row, with building and fetching files, and with the attackers (118 core hours), for a bot that thinks on every street, planned with the slower of two practice machines (26 December, 09:10 UTC):

| Free machines | Everything | Without our own two strangers' files, then their parts |
| --- | --- | --- |
| 10 | 23.3 hours | 15.9, then 7.4 |
| 15 | 15.7 | 10.8, then 4.9 |
| 20 | 11.9 | 8.3, then 3.6 |

**A bot that thinks on the river alone (`C`) takes a tenth of the core hours:** 2.8 hours on 11 machines, and nothing else about the exam changes. Its size follows from its own noise by the same rule and is never under 50,000 (`kit/README.md`, "Why 50,000 for `C`").

**The row beside the exam** (people who bet the least, below) isn't in this table. It comes after everything else: 0.7 hours more on ten machines, 0.4 on fifteen and twenty. The verdict doesn't wait for it.

All machines end together, and what needs our own strangers' files comes last on each, so the exam can begin without them. Who plays what: `kit/README.md`, or `python3 kit/kit.py machines 15`. The attackers sit before those parts, so they are never what falls off if the time runs out.

In plain chips each strong table would need about 3.8 million hands for the same error instead of 100,000, and the bot would have to think in all of them.

## The rule

As strict as for a plain file today, and nothing is softer:

| | Today, for a bot that searches | Here |
| --- | --- | --- |
| A clear win | 2.5 errors in test 1 and 2.5 again in test 2, on fresh cards; among strong files also 2 errors against the strangers, both tests together | The same |
| No weak kind clearly worse than | 3 | **2**, as for a plain file |
| Strong files, and the strangers alone, not worse than | 3 | **0.75**, as for a plain file |
| One strong file alone among five of it wins no more than | 3 | **0.75**, as for a plain file |
| wide-T wins no more than from the fixed file R+ plus | 20 | The same |
| fcpa6 wins no more than | 10 more than from the fixed file R+ | **5 more than from today's best.** Stricter, see "The attackers" |

All of it with the error counted against the bot, against today's best and against R+. What today's best wins more than R+ is known from the exam of 25 December and is added with its error (`kit/settings.json`, "known"), so R+ needn't play again.

**A second try.** A bot sits once. It may sit again only if the bot was changed or a fault was found in the exam, always on fresh cards, and the page names every try. Why: a bot that is truly 0.5 better passes about 27 times in 100 (at 125,000 hands). Three tries would make that 61.

**Reading in two steps, if our own strangers' files come late** (written on 26 December 2026, 10:46 UTC, four minutes after the machines had been started and before anybody had opened a row). First, once, a page without the parts of our own two strangers. It begins with "not the last word". It can say no for good, "ready to adopt, strangers missing" at best, or "still open". The strangers' parts are played whatever it says. Then the whole page once, with every row, by the rule above and nothing else: that page alone is the verdict. So the first page can refuse a bot early and can't let one through. When it says what: `kit/README.md`, "How it is read at the end".

**Which bots may sit here.** Only those whose play can't be written down as a file. If it can, the bot sits as a file, with BR6.

**The choice between A and B in the first draft is gone.** It came from a guess of mine: five seats that think would bring five times the noise. Played, they bring less than one does (0.62 bb a hand against 0.93), because a hand is over for the count when the one stranger folds. So the strict limit holds in both seatings.

## The attackers

fcpa6 and wide-T sit alone against five of the bot, as today. On the lab file both win clearly less from a searching bot than from the plain file: fcpa6 34.7 ± 6.2 less, wide-T 172 ± 27 less.

| | Hands | Error that search adds | A bot from which he wins as much as from today's best passes | From which he wins 10 less | 20 less | Core hours |
| --- | --- | --- | --- | --- | --- | --- |
| fcpa6 | 100,000 | 1.3 | 96 times in 100 | 100 | 100 | 29 |
| wide-T | 40,000 | 5.3 | 82 | 100 | 100 | 89 |

- **wide-T is dear and rough, so he gets 40,000 hands.** With 20,000, a bot from which he wins exactly as much as from today's best would fall 44 times in 100 by bad luck. The first drafts left 20,000 and a promise to double them if he didn't win *less* on `big-tree`. That is settled now, before anything is played: he costs 6 to 8 core seconds a hand, not the 12 I had guessed. That he wins less from search is so on this lab file and on a practice file of `claude/many-cores-1` (308 ± 48 less in 480 hands); on `big-tree` nobody knows.
- **fcpa6 is held against today's best, at 5 instead of 10.** Today's rule asks how much more he wins than from R+. For that we would have to add what he won more from today's best than from R+ on 25 December (-1.21 ± 2.88), and the review found two faults in that figure. He played another first round there (R+'s, while here he plays `big-tree`'s), and he was read early, after a quarter of his deals, because he looked harmless: such a figure can be up to 4.4 too friendly. R+ itself isn't on any free machine. So the figure isn't used. The bot passes him only if he wins **at most 5 more from it than from today's best**, the error counted against the bot as before. That is 10, less the 5 by which the old figure may be wrong. In both halves he plays the same first round.
- **He gets 100,000 hands instead of 40,000,** because the line is closer now. With 40,000, a bot from which he wins exactly as much as from today's best would fall 38 times in 100 by bad luck, with 100,000 four times. It costs 17 core hours more.
- He knows the bot's chances with every hand, its thinking included, so he plays otherwise than against the file. Both kinds of changes are counted, the bot's and his.
- He meets the council without notes, as today. "Passed the attackers" stays a sentence about these two attackers and the file with search.
- **Somebody who fools the council's notes is a test of its own,** for today's council too. With search under it, that test has to be played again before this bot can be adopted. `claude/one-bot-1` has it ready with a rule of its own (`runs/one_bot/README.md`, "Safety"), and a free machine plays it. Its answer stands near the top of the exam's page, and until it is played the page says "not played yet" there. It isn't in the hours above.

## What would change in the exam's rules

Each line needs the owner's yes. **All of it is for bots that think. Nothing changes for a plain file.** Lines 7 to 9 came with the review, and each makes the exam stricter or its page plainer.

| | Today | New |
| --- | --- | --- |
| **1. What decides** | Chips alone | The changed moves, played out both ways. The chips stand beside them on the page |
| **2. The limits** | 3 everywhere for a searcher | A plain file's: 2 and 0.75. Stricter |
| **3. The size** | An error of 1.25 a test is enough for a searcher | Fixed beforehand, by the table above |
| **4. Small pots** | Every hand counts once | A hand with less than 20 big blinds in the pot at the flop is looked at less often and then counts more. The average stays the same |
| **5. R+** | Plays along | Its distance to today's best is taken from the exam of 25 December. **fcpa6's isn't, it can't be trusted: his limit is 5 more than from today's best, instead of 10 more than from R+.** Stricter. "Today's best" in this line always means the plain file under the thinking bot, also when a thinking bot has been adopted one day: otherwise the limit would creep |
| **6. A bot with a clock** | Not said | Refused: it must think a fixed number of rounds, or the same exam gives other moves on another machine. **And the bot that plays is the bot that was judged:** no way out "after so many seconds", at the table neither. With one it is another bot, and sits again |
| **7. Who sits here** | Not said | A bot whose play can be written down as a file sits as a file, with BR6 |
| **8. A second try** | Not said | Only if the bot was changed or a fault was found, on fresh cards. The page names every try |
| **9. Hidden holes** | Not said | A file with known holes (`cut`) sits every exam beside the bot, as if it were a thinker. If no table refuses it, the page begins with "nobody has looked for hidden holes in this bot" |

**One change of the first draft is taken back:** the exam needn't look into the weak players' own chances (the first draft asked for that). The judging players stay as closed as today. The price is more noise at the weak tables, and it's in the sizes above. With their books open, `formula` and `learned` would need a third of the hands, `amateur` two thirds.

**What stays:** the strong files, strangers among them; the three kinds of weak players, new ones every 300 hands; wide-T's limit; each judging seed used once; BR6 not for a searcher; adoption only on the owner's word.

**The exam checks itself every time, and says nothing if one of these fails:**

1. The file under a second name reads exactly 0.
2. The bot, asked about all its hands at once, says the same for its own hand as at the table.
3. A bot that is bad for certain is refused: the quick thinker at the `amateur` table, a million hands.
4. That quick bot's changed moves agree with its plain chips within 3 errors, there, among strong files and at a second weak table, a million hands each.
5. 4,800 hands of two tables are played twice, on two machines, and every figure comes out the same to the last digit.

**Two looks decide nothing, but stand at the top of the page. The first is `cut`.** `big-tree` without its moves under 10%, under the council, on the bot's own cards at every table, held against the bot's own limits. It costs less than a tenth of the time. The two attackers were asked about it once, on `big-tree` and at full length (rule 15 in `README.md`, read at 07:11 UTC). **fcpa6 finds the holes: he wins 4.68 ± 0.77 more from `cut` than from today's best, and his limit of 5, error included, refuses it.** The limit he has today, 10, would have let it pass. wide-T finds nothing in it, +1.48 ± 4.20 more than from R+, as from the whole file (+1.20 ± 4.19). An attacker counts as having found the holes only if he wins more by two errors, not if his figure is merely rough.

**The second: people who bet the least** (added on 26 December, 06:00 UTC, on the manager's word). `claude/people-kind-1` found that five ordinary people who bet one big blind after the flop, whenever they would have checked, turn our file's +21.9 bb/100 into -9.2. No table of any exam of ours has such a player. So they sit beside this one: the folk's open people with that one habit, this bot and today's best on the same cards. **It decides nothing until the owner says otherwise.** It plays 125,000 hands, for an error of about 1 between the two bots. That shows whether thinking closes the hole, about 30 big, or widens it. An error of 0.3, as first asked, would take 1.5 million hands, longer than the whole exam, because one hand spreads far wider at this table (rule 16 in `README.md`). It comes last on every machine, nothing waits for it, and it takes about 60 core hours.

## What could still be wrong

1. **It can't see a hidden hole.** Nothing in this exam stands in for BR6. The review is building a hole finder that plays perfectly against a bot that thinks. When it has passed its own test and has looked at this bot, the page's first line says what it found, instead of "nobody has looked". The review ran `cut` on its lab file: +1.15 ± 0.03 among copies, +1.50 ± 0.04 among strangers, +2.90 ± 0.07 at `amateur`. **No table refuses it. Only an attacker does, and not always the same one:** wide-T on the review's lab file (he won 11.4 ± 3.8 more from it), fcpa6 on `big-tree` (4.68 ± 0.77 more), neither on R+ in the exam's trial, with today's limits. So each finds some holes of this kind and not others, both stay in, and neither is shortened. Thinking can do what `cut` does: play some moves never that the file plays sometimes. The new sharpness makes it easier, because small wins become clear and rare big losses don't.
2. **Closed: a small lean of the program.** 24 million hands of one quick bot at two tables, read once: the changed moves and the plain chips are +0.24 ± 0.23 apart among strangers and -0.14 ± 0.21 at `formula`. A lean of 0.7 or more is ruled out at the first and of 0.6 at the second (rule 12 had asked for 1). If a lean is the same at every table, the review's 12 million hands and all my rows together put it at -0.09 ± 0.10: more than 0.1 in the bot's favour is ruled out, at 2 errors.
3. **OPEN: the noise on `big-tree` itself.** The figures above are a lab file's, whose cards are sorted into 10 groups instead of 200, and 6,000 hands a table: for `amateur`'s 4.1 anything from 2.1 to 6.0 is possible (90 of 100, by the review). If the spread is a third larger, the same error takes 1.8 times the hands. The rule for the size above takes care of it.
4. **A bug that only real thinking shows.** With real search the chips are too noisy to see a small one. Two rows with quick searchers narrow it, and both hold (rule 8): apart by +0.48 ± 2.37 with a twentieth of the thinking, and by -0.66 ± 0.56 in 500,000 hands with thinking on the last card alone.
5. **A few big pots carry most of the noise,** the ten largest hands of a row of 5,000 about 70% of it. In a short run the stated error is itself uncertain. The page of an exam names that share.
6. **The council's notes come partly from hands without search,** where a small pot isn't looked at, or where the one stranger among five of the bot has folded. It is the one thing that isn't exact. Search changes few moves and the notes are about the others. Rule 14 measured it with `cut` in search's place: +0.30 ± 0.29 apart over the three weak tables, no table more than 1.2 errors. **So nothing can be seen, but a lean of up to 0.9 at the weak tables isn't ruled out,** where the limit is 2. A row 4.5 times as long said the same (rule 14b, 18:42 UTC): +0.38 ± 0.29, so up to 1.0 wasn't ruled out. **Rule 14c counts it with a third of the noise, and it holds** (22:42 UTC): +0.10 ± 0.10 over the three, 0.31 at most, 0.75 at the worst table.
7. **The strangers' limit is read on their average,** as for plain files today. The bad bot lost 3.5 among one kind of stranger and won 3.1 among another. What stopped it for certain was a weak table.
8. **The attackers are no cleverer than today.** An attacker who learns during a session doesn't exist in our exam, for files either.

## The review, answered

`REVIEW.md` on `claude/exam-thinker-review-1`, 26 December, 04:20 UTC: **go, with changes.** It took the counting apart, with a small exact game of its own and 12 million hands against plain chips, and couldn't break it. What it still wants before the owner says yes:

| Its point | Answer |
| --- | --- |
| 1. Hidden holes: three lines, and `cut` among the checks | In: lines 7 and 9 of the rules, `cut` at every table of the kit, and the page's first lines come from what became of it (`holes` in `kit/kit.py`, tested) |
| 2. The column "strong players only", and the rule for the size before `big-tree`'s noise is read | In, above. The size goes from 100,000 to 125,000 |
| 3. fcpa6's known figure: another first round, and read early (the review's finding 3, rewritten 04:23 UTC) | Its cure needs R+, which no free machine has. So the figure is out, and the line is stricter: at most 5 more than from today's best, the same first round in both halves ("The attackers"). `--his` stays in the program as an option, with two tests |
| 1b. Do the attackers find hidden holes? | Played on `big-tree` and read (rule 15): **fcpa6 does, 4.68 ± 0.77 more, over his limit of 5 with the error. wide-T doesn't,** +1.48 ± 4.20 |
| (04:45 UTC, its correction) wide-T can catch `cut`: don't shorten him, don't leave him for last | In: he gets 40,000 hands instead of 20,000, and he plays before the strangers' parts |
| 4. A line about a second try | In: line 8 |
| 5. Rule 12's rows and `big-tree`'s own noise | Rule 12 is played and met: +0.24 ± 0.23 and -0.14 ± 0.21 apart. **Open: the noise, after 09:00 UTC** |
| 6. `thinker` among copies of `big-tree`, one short row | Played by `claude/anchored-1` in 300,000 hands, by forks: **+25.16 ± 0.44**. The same bot loses 3.54 ± 0.27 among strangers with coarser cards and 10.81 ± 0.42 at `amateur`. So the exam does refuse a bot that shines among its copies |
| 6. One part played twice, on two machines | In: check 5. On one machine, with one thread against two, it came out the same to the last digit, but that was a dry run of 80 hands a table with 5 changed moves in each |
| 7. The test against somebody who fools the council's notes, with search under it | `claude/one-bot-1` has it ready with its rule. **Open: it has to be played** |
| Smaller: the bot that plays is the bot that was judged | In: line 6 |
| Smaller: fix the hands, never the error | In: point 3 of the rule for the size |
| Smaller: the notes from hands without thinking, measured | Rule 14 in `README.md`: +0.30 ± 0.29 apart. The longer row (14b): +0.38 ± 0.29. The finest one (14c, 22:42 UTC): +0.10 ± 0.10, at most 0.31 over the three and 0.75 at one table. It holds |
| Smaller: needless noise in the chips of a bot that folds before the flop | Mended in the program, with a test. The figures that count never had it |

Its first page (02:22 and 02:40 UTC) was about the first draft. All its points were right, and the third draft closed them: both bots have the same file, the win is the difference, there is no choice between A and B, and hands and thinking time come from the same rows.

## What was needed

A yes or no to the nine lines (yes, 26 December, 08:46 UTC), the judging seeds (registered at 08:48 UTC), and a word on who plays it: free machines, unless the owner says otherwise. Nothing paid starts from here.
