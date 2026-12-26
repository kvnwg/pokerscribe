# The plan: an exam for our best bot when it thinks (26 December 2026, a proposal for the owner)

**Status: third draft, not for a decision yet.** The point on which the first draft fell is closed: a bot that is bad for certain is refused now, on our real best file. Still open: a small lean of the program must be ruled out (rule 12 in `README.md`, playing), the noise on `big-tree` itself (`claude/one-bot-1`, after 09:00 UTC), and the review's last page. No rule of the exam has changed. How the counting works and what the trial showed: `README.md`.

## In plain words

Our best bot is a file with a council on top. We want to know if it gets better when it also **thinks** at the table. Thinking takes about a second a hand, so millions of hands as in today's exam would cost hundreds of dollars.

The way out: wherever the thinking bot does something else than its file, we play both moves out many times with the quick file and add up the differences. On average that is exactly what the thinking wins, and most of the luck is gone.

**What it takes:** about 500 core hours. That is $0 on ten free machines, **13 hours from the start to the last row** (11 without the two attackers), or about $18 on a rented one. Such an exam lets a bot through 96 times in 100 if thinking truly makes it 1 bb/100 better everywhere, and about once in 10,000 if thinking adds nothing. A half-sized one for about $11 finds a win of 2 as surely, and a win of 1 every second time.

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

`python3 sizes.py` gives this. Eleven tables, each played twice on fresh cards; `amateur`, the noisiest, gets twice the hands.

| Hands a table and test | Error of one test: strong files, weak tables | Core hours | Ten free machines | Rented | Gets through if thinking adds 0 | 1 everywhere | 2 everywhere | 2 at weak tables only | 3 at weak tables only |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 50,000 | 0.32, 0.63 | 211 | 5 hours | $8 | 0 of 100 | 52 | 100 | 40 | 69 |
| 75,000 | 0.26, 0.52 | 317 | 8 hours | $12 | 0 | 84 | 100 | 76 | 91 |
| **100,000 (my choice)** | 0.22, 0.45 | 422 | 11 hours | $15 | 0 | **96** | 100 | 93 | 98 |
| 150,000 | 0.18, 0.37 | 633 | 16 hours | $23 | 0 | 100 | 100 | 99 | 100 |

The attackers come on top: 84 core hours, 2 hours on ten machines, or $3. With building and fetching files, ten machines need 13.3 hours for all of it. These hours are provisional until the kit has practised on `big-tree`.

**Which part on which of ten machines.** All end together, and what needs our own two strangers' files comes last everywhere, so the exam can begin without them: 9.9 hours, then 3.4 more. A part is a table and a test; the numbers are its sessions of 300 hands (20 for the attackers).

| Machine | Hours | Parts, and which of their sessions |
| --- | --- | --- |
| 1 | 13.2 | `bot-1`, `alone-bot-1`, `bot-2` 0 to 23, `second-1` 0 to 267 |
| 2 | 13.2 | `bot-2` 24 to 333, `alone-bot-2`, `check-strong`, `copies-1` 0 to 31, `second-1` 268 to 333, `alone-second-1` 0 to 199 |
| 3 | 13.2 | `copies-1` 32 to 333, `formula-1`, `amateur-1` 0 to 63, `alone-second-1` 200 to 333, `second-2` 0 to 131 |
| 4 | 13.2 | `amateur-1` 64 to 667, `learned-1` 0 to 51, `second-2` 132 to 333, `alone-second-2` 0 to 63 |
| 5 | 13.2 | `learned-1` 52 to 333, `alone-copies-1`, `copies-2` 0 to 103, `alone-second-2` 64 to 327 |
| 6 | 13.2 | `copies-2` 104 to 333, `formula-2`, `amateur-2` 0 to 123, `alone-second-2` 328 to 333, `small-1` 0 to 259 |
| 7 | 13.2 | `amateur-2` 124 to 667, `learned-2` 0 to 111, `small-1` 260 to 333, `alone-small-1` 0 to 191 |
| 8 | 13.2 | `learned-2` 112 to 333, `alone-copies-2`, `fcpa6` 0 to 1031, `alone-small-1` 192 to 333, `small-2` 0 to 123 |
| 9 | 13.2 | `fcpa6` 1032 to 1999, `wide-t` 0 to 451, `small-2` 124 to 333, `alone-small-2` 0 to 59 |
| 10 | 13.3 | `wide-t` 452 to 999, `check-bad`, `check-weak`, `alone-small-2` 60 to 333 |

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

**The choice between A and B in the first draft is gone.** It came from a guess of mine: five seats that think would bring five times the noise. Played, they bring less than one does (0.62 bb a hand against 0.93), because a hand is over for the count when the one stranger folds. So the strict limit holds in both seatings.

## The attackers

fcpa6 and wide-T sit alone against five of the bot, as today. On the lab file both win clearly less from a searching bot than from the plain file: fcpa6 34.7 ± 6.2 less, wide-T 172 ± 27 less.

| | Hands | Error that search adds | He passes his limit half the time if he truly wins this much more than from the file | Core hours |
| --- | --- | --- | --- | --- |
| fcpa6 | 40,000 | 2.1 | 3.9 | 17 |
| wide-T | 20,000 | 7.5 | 1.1 | 67 |

- **wide-T is dear and rough.** 20,000 hands are enough only because I expect him to win *less* from a bot that searches, as he did on this lab file and on a practice file of `claude/many-cores-1` (308 ± 48 less in 480 hands). If the first figures on `big-tree` don't show that, he needs 40,000, and the exam 67 core hours more. This is fixed before the first judging hand.

- He knows the bot's chances with every hand, its thinking included, so he plays otherwise than against the file. Both kinds of changes are counted, the bot's and his.
- He meets the council without notes, as today. "Passed the attackers" stays a sentence about these two attackers and the file with search.
- **Somebody who fools the council's notes is a test of its own,** for today's council too. With search under it, that test has to be played again before this bot can be adopted. `claude/one-bot-1` has it ready (`runs/one_bot/README.md`, "Safety"). It isn't in the sizes above.

## What would change in the exam's rules

Each line needs the owner's yes. **All of it is for bots that think. Nothing changes for a plain file.**

| | Today | New |
| --- | --- | --- |
| **1. What decides** | Chips alone | The changed moves, played out both ways. The chips stand beside them on the page |
| **2. The limits** | 3 everywhere for a searcher | A plain file's: 2 and 0.75. Stricter |
| **3. The size** | An error of 1.25 a test is enough for a searcher | Fixed beforehand, by the table above |
| **4. Small pots** | Every hand counts once | A hand with less than 20 big blinds in the pot at the flop is looked at less often and then counts more. The average stays the same |
| **5. R+** | Plays along | Its distance to today's best is taken from the exam of 25 December |
| **6. A bot with a clock** | Not said | Refused: it must think a fixed number of rounds, or the same exam gives other moves on another machine |

**One change of the first draft is taken back:** the exam needn't look into the weak players' own chances (the first draft asked for that). The judging players stay as closed as today. The price is more noise at the weak tables, and it's in the sizes above. With their books open, `formula` and `learned` would need a third of the hands, `amateur` two thirds.

**What stays:** the strong files, strangers among them; the three kinds of weak players, new ones every 300 hands; the attackers' limits; each judging seed used once; BR6 not for a searcher; adoption only on the owner's word.

**The exam checks itself every time, and says nothing if one of these fails:**

1. The file under a second name reads exactly 0.
2. The bot, asked about all its hands at once, says the same for its own hand as at the table.
3. A bot that is bad for certain is refused: the quick thinker at the `amateur` table, a million hands.
4. That quick bot's changed moves agree with its plain chips within 3 errors, there, among strong files and at a second weak table, a million hands each.

## What could still be wrong

1. **OPEN: a small lean of the program.** The rows so far can't rule out 1.5 bb/100. 24 million hands of a quick bot are playing for that (rule 12). A lean of 1 or less may still hide after them.
2. **OPEN: the noise on `big-tree` itself.** The figures above are a lab file's, whose cards are sorted into 10 groups instead of 200. `claude/one-bot-1` plays the real pair at the three weak tables. If its spread is a third larger, the same error takes 1.8 times the hands.
3. **A bug that only real thinking shows.** With real search the chips are too noisy to see a small one. Two rows with quick searchers narrow it (rule 8).
4. **A few big pots carry most of the noise,** the ten largest hands of a row of 5,000 about 70% of it. In a short run the stated error is itself uncertain. The page of an exam names that share.
5. **The council's notes come partly from hands without search,** where a small pot isn't looked at, or where the one stranger among five of the bot has folded. It is the one thing that isn't exact. Search changes few moves and the notes are about the others, so I expect nothing that can be seen, and haven't measured it.
6. **The strangers' limit is read on their average,** as for plain files today. The bad bot lost 3.5 among one kind of stranger and won 3.1 among another. What stopped it for certain was a weak table.
7. **The attackers are no cleverer than today.** An attacker who learns during a session doesn't exist in our exam, for files either.

## The review's first page, answered

`REVIEW.md` on `claude/exam-thinker-review-1`, 26 December, 02:22 and 02:40 UTC. All its points are right.

| Its point | Answer |
| --- | --- |
| 0. Rule 9 was played and failed | Said above and in `README.md`. New rules 10 and 11 were written before their rows were played, and both are met |
| 1. The priced bot can't be adopted, the one that could be isn't priced | This plan is about that bot alone. The council now says its chances for every hand, so its own hand is averaged, and small pots may be skipped |
| 2. Bad thinking can be adopted on its file's back | Closed: both bots have the same file, and the win is the difference |
| 3. No choice between A and B is needed | Dropped, as measured by part 3 of the trial too |
| 4. Hands and thinking time belong to one setting | The sizes above take both from the same rows, small pots skipped |
| 5. A lean of 1 must be ruled out | Rule 12, 24 million hands, playing |

## What I need

Not yet a yes. When the open points are closed: a yes or no to the six lines, a word on who plays it (free machines or a rented one), and the judging seeds. Nothing paid starts from here.
