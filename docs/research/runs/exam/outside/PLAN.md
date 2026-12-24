# The next exam: the outside bot's file as a version, and R4 with search on the river

**The question.** Three ideas may beat R4, today's best. The outside bot's file B beat it by 1.41 ± 0.15 bb/100 in the paid match. Our council adds a lot at weak tables, on any file. And R4 may
get better if it thinks on the river. All three meet the same exam on the same cards. **Not launched.** Missing are the owner's words and what the frozen pages still lack ("`settings.json`" below).

**The short answer before any money.** The attackers on B are taken as first read ("The chances").

| | Passes with chance | What stops it |
| --- | --- | --- |
| `b`: B alone | about 1 in 3 | The players learned from recorded hands: B is 1.45 ± 0.58 behind R4 there |
| `b-council`: B with the council | about 3 in 4, or 19 in 20 if its row is read in two steps (decision 4) | Read in one step, 1 exam in 5 stays open, because the council plays too few sessions |
| `r4-river`: R4 with search on the river | about 3 in 4 if it truly wins 1 among strong files, 9 in 10 from 2 on, next to nothing below 0.5 | Before it is paid for, the job looks at R4's own river. If there is less than 1.0 to repair on paper, it isn't played ("The look at R4's river") |

## Needs a decision (the owner)

1. **May B be our base at all?** He is being asked. Until his word stands in `settings.json`, the config refuses to run.
2. **Launch it, with a cap of $5?** Expected with all three and decision 4: about $3.30 to $4.55, 2 hours 10 to 3 hours. Without decision 4: $3.70 to $5.25, so it fits only on quicker cores ("Does it fit").
3. **Is it enough that the attackers never see the council itself?** The same question as in `../council/PLAN.md`, decision 1. With empty notes they meet B alone. Here that has a good
   side: it is just what we want to know about B. The bad side is worse here than on R4: B's file is public, so anybody can have it and practise against it.
4. **May the exam read the council's row in two steps?** Built, and **off until the owner's word stands in `settings.json`** (`owner on two steps`), because it changes how a result is read. The
   manager is for it, and puts it to him with the launch. "Two steps", below.
5. **Which council sits on B?** Prepared is the safer one, "pays first": it acts only against players who have paid for it. It keeps 73% ± 2 of the gain at weak tables (+12.2 instead of +16.6 on a lab file). So it
   costs about 4 bb/100 there, which is over the line of 2, and makes it the owner's choice. It has passed two of its three bars. The third, somebody who fakes weakness, is being played. The other
   council wins more, but somebody who fakes weakness takes 18 from five of them. One line in `settings.json` swaps them.

## What sits it

| What | Setting |
| --- | --- |
| `b` | B alone, read by our own reader. No search |
| `b-council` | The same with our council on top. First choice: the safer one, "pays first" (decision 5) |
| `r4-river` | R4, which searches on the river, and plays its file everywhere else. It needs no leaf tables. In pots of two, or in bigger ones too: the search session's match decides that today |
| Today's best | R4, in the same seat on the same cards. A win is a win over R4 |
| The fixed file | R+, in the same seat too. The attackers are read against it, and **every limit counts against R+ as well** |
| Strong files | R4, our second stranger, the small stranger, and for `r4-river` B as well. Both seatings |
| Weak tables | The three kinds, new players every session. The seven old tables, reported |
| Attackers | fcpa6 100,000 deals, wide-T 22,000. They decide. No BR6 for any of the three |
| The exam's checks on itself | The four known bad files and `twin`, on R+ as always |
| Judging seeds, never used | 1,316,719 (test 1), 1,316,720 (test 2), 1,316,721 (attackers) |

**Each version has a switch of its own, and one left out changes nothing for the others.** The cards belong to the table, not to the version. So everybody who sits at a table sees the same cards,
whoever else sits the exam. A test holds this for every way to leave versions out.

**The safer council is the first choice**, because B's file is public, so anybody can practise against it (the manager). Its page is `council-pays-first.json`, the other one's `council-with-memory.json`. If it
fails its last bar, the second one takes its place or `b-council` says `no`, as the owner decides.

**Nothing of the outside program runs on the rented machine.** The job downloads the file and its card tables, checks both against pinned checksums, and our own reader plays them. The way
through its server isn't needed: our reader gave the server's answer 2.1 million times out of 2.1 million (`../../outside_bot/READER.md`), and is much faster.

**All in one run**, because the start and the exam's checks on itself are paid once. That is about 50 minutes, $1.30.

**The sizes.** The exam wants to know each question to 0.22 in each test. How far a version's result lies from R4's in one session decides how many it takes:

| | One session differs by | Sessions a test: a strong file, a weak kind, the other seating | So each question is known to |
| --- | --- | --- | --- |
| `b` | 55 to 64 bb/100, L4096 39 to 54 | 30,000, 36,000 (learned 144,000), 30,000 | 0.19 to 0.2 |
| `b-council`, one step | the same | 4,000, 1,000, 900, as in the council's own exam | 0.5 among strong files, 1.2 at the weak kinds |
| `b-council`, two steps | 10 to 38 from B | 1,500, 1,000, 300 | 0.24 among strong files, 0.6 at the weak kinds |
| `r4-river` | 20 to 29 in this lab, 17 to 23 in the search session's | 3,000, 5,000, 600 | 0.25 or better, 0.2, and 0.5 at the other seating |

- At the usual sizes B alone would end at "not yet" in 95 of 100 exams. That is why it plays twice as many sessions.
- **R4 with river search: with these sizes a true gain of 1.0 to 1.2 among strong files is found with a chance of 0.8.** With 2,000 sessions a strong file and 4,000 a weak kind it takes 1.25 to 2.0, and saves a quarter of
  an hour. Fewer at the weak kinds is the wrong place to save: with 2,000 there, half of all good versions are refused, because the limit counts the error.
- **Its other seating is the dear one:** five searchers think 15 core seconds a session, one thinks 4. To know it to 0.25 too would cost $1.60 to $2.60 more. It isn't needed: if the search
  wins anything, a strong file alone among five of it loses that. In the lab it was -6.2 ± 3.0 there and +4.0 ± 1.2 in the first seating.

**`settings.json`.** While something it needs is blank, no config is written.

| Line | What goes in | From |
| --- | --- | --- |
| `versions`, `b` | `yes` or `no` | The manager |
| `versions`, `b-council` | The name of its frozen page: `council-pays-first.json`, or `council-with-memory.json`, or `no` | The manager, after decision 5 |
| `versions`, `r4-river` | The name of its frozen page, `river.json`, or `no` | The manager, after tonight's match |
| A council's page | Its options in one line (there already), the commit that froze it, its label, what a faker wins from it, and how | The council's session |
| `river.json` | The same for the search: its options, its speed and how the attackers read it (there already), the commit and its label | The search session |
| `owner on the file` | The owner's word on decision 1. Only if B plays | The owner |
| `no stored answer` | What B does where its file has no answer. It is `its own rule`: the best other answer we found brings 0.14 ± 0.03, too little to matter | Filled in, on the manager's word |
| `owner on memory` | The owner's word on decision 3. Only if the council plays | The owner |
| `owner on two steps` | The owner's word on decision 4. **It may stay blank**: then the council's row is read in one step, with more sessions | The owner |

**To swap or leave out a version is one line.** Its options stand on its page alone, so the two can't disagree. A page with a blank on it is refused, and so is an option that isn't on the list. If tonight's match says
that the river search should search big pots too, its page gets that line instead; it is allowed already. A search with the focus on its own hand is refused: every hand would have a solve of its own, and no attacker could read it.

**Why the council's freeze isn't simply taken over from its own exam.** There it is frozen on R4 (`../../council/FROZEN.md`). On B one thing is different: where B has no stored answer it plays a
simple rule, and the council takes such a player for a weak one. On a small model that opened its gate against 94% of equally good players (`../../outside_bot/COUNCIL_ON_B.md`). The cure changes the
council's code, so it is a new version with a freeze of its own. The freeze must hold the reader's code too, and `prepare.py sources` checks that.

## The look at R4's river

The lab's river search has a coarse file to repair. R4 has 20 times as many card groups, so it may leave little. Nobody can say before R4's file has been asked, and only the rented machine and the owner's Mac have it.

**So the job asks first**, right after the known reading: 400 rivers in pots of two among copies of R4. What does R4's own play give up there, and how much of it does the search repair? That takes a minute or two.

- **The rule, written before any figure of R4: under 1.0 bb/100 on paper, `r4-river` isn't played.** About half of a paper gain has reached the chips so far, and the exam hardly ever sees a half. The lab files say +3.6 ± 0.4 and +2.8 ± 0.2.
- Its time isn't given to anybody else. The other versions meet the same cards and get the same figures, as if it had said `no`. That saves about 90 minutes, $2.25, at the lab's speed.
- The figure and the reason stand on the page. It is no result of the exam.
- **If the look itself breaks, the job stops**, as at any other step. So a fault can't pass for "too little to repair".
- If nobody else sits the exam, the job stops there too.

It was tried with the real program on a lab file. The sum is the search session's own: on their raw file it gives their figure, 3.57 ± 0.43.

## Two steps

**What is asked of the council's row:** is B with the council better than R4? In one step, the council's own few sessions must answer all of it. But B's play differs a lot from R4's, by 58 bb/100 in a session, and
the council's from B's by 10. So nearly all of the doubt is about B, and B alone plays thousands of cheap sessions beside it.

**In two steps:** what the council adds to B, on the council's own sessions, plus what B wins more than R4, on B's many. Every limit, every bar and the two tests stay as they are.

- **The two tests stay apart.** Both steps of test 1 use test 1's cards, and the council's sessions are the first of B's own. If the cards aren't the same, the table counts as missing.
- **The error counts that these sessions are in both steps.** 400 made-up exams from one truth: both ways give the same average, and the error is what it says, also if what the council adds goes with or
  against B's own luck.
- **A council that adds nothing gets B's answer, limit by limit.** Where B alone fails, it fails.
- **What it can't do:** if `b` is left out, there is no second step. Then the settings refuse it.

| | One step | Two steps |
| --- | --- | --- |
| Sessions a test: a strong file, a weak kind, the other seating | 4,000, 1,000, 900 | 1,500, 1,000, 300 |
| Time and price of the council's tables at the lab's speed | 50 minutes, $1.25 | 23 minutes, $0.60 |
| Chance that B with the council passes | 0.76 | 0.96 |

## What a searcher needs that a plain file doesn't

| | A plain file | R4 with search on the river |
| --- | --- | --- |
| BR6 | Decides, for files in our own tree | **Can't run on search.** The two attackers decide |
| The attackers | They read the file's chances for every hand | They must ask the search what it would do with **every** hand it could hold. `search lbr6` does that, one solve for a spot |
| Its time a decision | Nothing to report | Reported beside the verdict, from its frozen page. Never a gate |
| How far it may lose | 0.75 among strong files, 2 at a weak kind | **The same.** The exam's rule would let a searcher lose 3 |

- **Nothing in the exam's rules forbids it.** One rule would have stopped it: two full-size strangers are needed before anybody is adopted, and R4 with search has only one, because R4 is its own
  file. So B sits at its tables as the second one, read by our reader. That needs no server and works even if B itself doesn't sit the exam.
- **It is held to a plain file's limits** (the manager's word, 24 December, before any figure of it existed). The rule's looser ones are for slow searchers that play few sessions, and this one is quick. For
  other searchers the rule stays as it is.
- The council counts as a plain file here, with the strict limits, as in its own exam.

## Who is a stranger to B?

- **R4, our second stranger and the small stranger: all three.** They sort cards differently from B, play another betting tree and come from another trainer. Two of them are full-size, and
  the exam asks for two. The code measures "stranger" against the version's own card tables now, not against R+'s.
- **So question 1 still means something, more than usual.** All its tables are strangers' tables, so "z 2 against the strangers" is already in "z 2.5 against all" and adds nothing.
- **Every table leans towards R4, none towards B.** One is R4's own. The others share its trainer and its betting tree. The mistake that the exam was built against, calling a win among copies strength, can't
  happen to B here. It could only cost B a yes.

**Does the exam need one more outsider before it may adopt B? No.** The one doubt would be this: B bets sizes that aren't in our files' tree. Does it win only because our files misread them? We
have tested that idea once (`../../tree_choice/RESULTS.md`): a file with limps and strangers that didn't know limps. It *lost* 0.51 ± 0.11 there and won 0.68 ± 0.17 among strangers that
knew them. So strange bets didn't help the one who made them.

**What this exam loses without an outside bot in it:**

- It can't say how B does against anybody outside our own files. The page says so beside every verdict.
- Its figure "among strangers" can't be set beside the first exam's, where B itself was at the table.
- After an adoption nothing is lost: B then sits in today's best's chair, and is a stranger to every new file of ours.

## What each verdict means, fixed now

"Passes" means: it clearly beats R4 twice on fresh cards, among strong files or at the weak tables, and breaks no limit against R4 or R+. The owner says yes before anything is switched.

| Who passes | What we then have |
| --- | --- |
| **Nobody** | R4 stays today's best. B stays a stranger in other versions' exams. No second try with other settings on these seeds |
| **Only `b`** | The bot is B alone, and new files are compared with it |
| **Only `b-council`** | The bot is B with the council, and never B alone, because that one didn't pass. New files go on being compared with R4 |
| **`b` and `b-council`** | The bot is B with the council. New files are compared with B alone, file against file |
| **Only `r4-river`** | The bot is R4 with search on the river. We don't need the outside file. New files are compared with R4 alone, and the search goes on top of whoever wins |
| **`b` and `r4-river`** | Two bots beat R4. Until the next step the bot is the one that is ahead on the same cards |
| **`b-council` and `r4-river`** | The same, and never B alone |
| **All three** | The same. B alone is then only the yardstick for new files |

**When two bots beat R4, the next question is a direct one between them**, and then a version with both ideas: B with search on the river. The exam prepares that: `b-council` and `r4-river` keep every
session one by one, on the same cards. The page then prints the difference between them. It decides nothing.

"Not yet" for one of them is no answer, and nothing is switched before everybody has one. If a check of the exam on itself failed, there is no answer about anybody, and the owner hears it first.
`prepare.py result` prints all this.

**Beside every verdict stands what the exam can't see**, printed by the page itself. For B: no bot of somebody else sat here, somebody who fakes weakness didn't either, and "passed the attackers" is a
sentence about B and not about the council.

## The chances

4,000 made-up exams each, through the exam's own reader with this exam's real config and sizes (`chances.py`).

| The truth, with the attackers as first read | Adopted | Refused | Not yet | What stops it | What leaves it open |
| --- | --- | --- | --- | --- | --- |
| B alone, exactly as measured | **0.04** | 0.95 | 0.00 | a weak kind 0.95, fcpa6 0.04 | nothing |
| B alone, over what the weak tables leave open | **0.32** | 0.68 | 0.00 | a weak kind 0.66, fcpa6 0.05 | nothing |
| B with the council, as measured on B at the weak kinds; read in one step | **0.76** | 0.04 | 0.20 | fcpa6 0.04 | the other seating 0.20 |
| The same, but it loses nothing among strong files; read in one step | **0.76** | 0.04 | 0.20 | fcpa6 0.04 | the other seating 0.19 |
| B with the safer council ("pays first"): two thirds of the gain; read in one step | **0.76** | 0.04 | 0.20 | fcpa6 0.04 | the other seating 0.19, a weak kind 0.01 |
| The same, but it loses nothing among strong files; read in one step | **0.76** | 0.04 | 0.20 | fcpa6 0.04 | the other seating 0.19, a weak kind 0.01 |
| B with the council, as measured on B at the weak kinds; **in two steps** | **0.96** | 0.04 | 0.00 | fcpa6 0.04 | nothing |
| The same, but it loses nothing among strong files; **in two steps** | **0.95** | 0.05 | 0.00 | fcpa6 0.05 | nothing |
| B with the safer council ("pays first"): two thirds of the gain; **in two steps** | **0.96** | 0.04 | 0.00 | fcpa6 0.04 | nothing |
| The same, but it loses nothing among strong files; **in two steps** | **0.96** | 0.04 | 0.00 | fcpa6 0.04 | nothing |

- **B alone stands or falls with the learned players** (below).
- **A better answer where nothing is stored doesn't help B.** The best one we found brings 0.14 ± 0.03. To be allowed at the learned players, it must win about 0.25 there.
- **With the council the weak kinds are no risk.** On B itself it wins 14.3 ± 0.9 more there (`../../outside_bot/COUNCIL_ON_B.md`), and on fresh sessions 14.3 ± 1.2 again. The safer council's two thirds of
  that are enough too: it keeps 73%, so about 10 on B. Among strong files nobody has measured either of them on B: the table takes what the first one does on R4.
- **Among strong files nothing is in doubt.** B's lead there, 1.41, is three times what a clear win takes (0.48).

### R4 with search on the river

On paper the search repairs 3.6 ± 0.4 bb/100 of a lab file among strong players. What it brings on R4 is being measured today. The sums, if it loses nothing at the weak kinds, a strong
file alone among five of it loses what it wins, and the attackers win no more from it than from R4:

| It truly wins | Adopted | Refused | Not yet |
| --- | --- | --- | --- |
| +0 | 0.00 | 1.00 | 0.00 |
| +0.5 | 0.07 | 0.93 | 0.00 |
| +1 | 0.73 | 0.27 | 0.00 |
| +1.5 | 0.85 | 0.15 | 0.00 |
| +2 | 0.87 | 0.13 | 0.00 |
| +3 | 0.87 | 0.13 | 0.00 |

- **0.5 is about the least that can pass, by the exam's own bar**: a clear win twice.
- **If something else gets worse, at +2:** 1 lost at every weak kind: 0.16. No gain at all in the other seating: 0.31. The attackers win 5 more: 0.58. 10 more: 0.01.
- **It starts with a handicap that isn't its own.** wide-T already wins 5.3 more from R4 than from R+, R4 is 0.51 behind R+ at the learned players, and the limits count from R+ too. That is 1 refusal in 8.
- An attacker's spread from deal to deal on it is still a guess.

### The learned players: where B alone may be refused

The lab read B 1.45 ± 0.58 behind R4 there. The limit is 2, error included, and it counts against R+ too, which is 0.51 ahead of R4 at that table. **So a true 1.45 is refused in 95 of 100 exams**, whatever is
played: against R+ it is 1.96. About 1.2 behind R4 is the most that can pass. More sessions don't move the limit. They make a wrong "no" rarer. How often B alone is refused for this table:

| Sessions a test, by what B truly is behind R4 | -0.5 | -1.0 | -1.25 | -1.45 | -1.75 |
| --- | --- | --- | --- | --- | --- |
| 18,000 | 0.26 | 0.76 | 0.91 | 0.97 | 0.99 |
| 36,000 | 0.04 | 0.56 | 0.85 | 0.96 | 1.00 |
| 72,000 | 0.00 | 0.29 | 0.75 | 0.96 | 1.00 |
| 144,000 | 0.00 | 0.05 | 0.59 | 0.96 | 1.00 |
| 288,000 | 0.00 | 0.00 | 0.30 | 0.93 | 1.00 |

**So it plays 144,000 sessions there, written down now, before any run.** It costs about 5 cents more than 36,000. If B is truly 1.0 behind, it is refused wrongly in 6% of exams instead of 55%. Over
everything the lab leaves open, B alone passes with chance 0.32 instead of 0.18. **B with the council is never refused for this table** in the sums: it wins about 12 more there.

**What the attackers found on B, a first look** (tuning seeds; `../../outside_bot/ATTACKERS.md`, on its way to main):

- **fcpa6 wins 2.46 ± 1.61 more from B** than from a lab file of ours, 100,000 deals on the same cards. How that lab file stands to R+ nobody knows, and the exam's fcpa6 plays R+ before the flop, not that file. A second reading
  with another play before the flop is running.
- **wide-T wins 138 ± 12 less from B** than from the lab file on the same cards, and about 120 ± 13 less than from R+ on others. That is far from any limit.

If fcpa6 really wins so much more from B than from R+, it lets B through with this chance:

| fcpa6 wins so much more | +0 | +2 | +4 | +5 | +6 | +7 | +8 | +10 | +15 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| It lets B through | 1.00 | 1.00 | 0.94 | 0.82 | 0.63 | 0.39 | 0.20 | 0.03 | 0.00 |

So the first look, if it holds against R+, is no danger to B: fcpa6 stops it in 1 exam of 20.

## Does it fit, how long, what price

`c4a-highcpu-64`, Spot, $1.52 an hour, 128 GB. In memory: 30 GB of our files and 28 GB of B's, shared by all programs. BR6 on the bad files needs 25 GB, later.

All times a hand are the lab's, on a free container. A rented core was 1.6 times as fast in the first exam (`../council/QUESTIONS.md`).

| Step | Core hours | Minutes at the lab's speed | At the speed of the first exam |
| --- | --- | --- | --- |
| Start, build, 28 GB from the outside bot's page, the known reading, the attackers on R4 and R+ | | 15 | 15 |
| The look at R4's river | | 2 | 2 |
| BR6 on R+ and two known bad files | | 30 | 30 |
| The known bad files at the tables | 7 | 7 | 4 |
| `b`: its tables | 10 | 10 | 6 |
| The attackers on B, for `b` and `b-council` together | 6 | 6 | 4 |
| `b-council`: its tables, in two steps (in one step) | 25 (53) | 23 (50) | 15 (31) |
| `r4-river`: its tables | 80 | 75 | 47 |
| The attackers on `r4-river` | 12 | 12 | 7 |

| What sits it | At the lab's speed | At the speed of the first exam |
| --- | --- | --- |
| **All three, the council in two steps (decision 4)** | **3 h 00, $4.55** | **2 h 10, $3.30** |
| All three, in one step | 3 h 27, $5.25: over the cap | 2 h 26, $3.70 |
| `b` and `b-council`, in two steps | 1 h 31, $2.30 | 1 h 14, $1.85 |
| `b` and `r4-river` | 2 h 37, $4.00 | 1 h 55, $2.90 |

- **The council thinks as long on B's file as on ours:** 63 against 63 core seconds for the same 16 sessions, 80 against 80 with five of it at the table. In the lab it took up to twice as long by the clock, only because
  B's 28 GB don't fit into 15 GB of memory. The rented machine has 128.
- **The safer council thinks a little longer:** __PAYS__
- **The river search:** 3.9 core seconds a session for one, 15 for five, 0.26 for a deal of fcpa6 and 0.81 for one of wide-T (the search session's figures; this lab's are 4.1 and 16). The attackers play once in this exam, not once a test.
- **With a yes to decision 4 all three fit under the cap, even at the lab's speed, but only just.** The cap ends the work after about 3 hours, because the machine keeps a quarter of an hour to save and stop. In one step they need cores
  1.2 times as fast as the lab's.
- **If the time ends, the council's sessions among strong files are what is missing.** They are the job's very last tables, after the attackers and BR6. Then `b` and `r4-river` have their answers, `b-council` says "not yet", and
  everything finished stays in the bucket.
- **Leaving out `b` alone would save 10 minutes, 25 cents**, and take the second step away from the council's row. So it stays in.

## The small whole run

__WHOLE__

**R4 with search on the river, how much one session says.** R4 itself doesn't fit here, so a lab file with 10 card groups stood in for it, with the search and without, on the same cards (seed 1,316,639, 240 sessions
a table, 80 in the last line). **Practice, no strength result:** this file is much coarser than R4, so the search has more to repair.

| Against | With search it wins so much more | One session differs by | Core seconds a session |
| --- | --- | --- | --- |
| A strong file of its own kind | +4.3 ± 1.5 | 24 | 3.8 |
| A stranger | +3.6 ± 1.9 | 29 | 4.2 |
| The formula players | -1.6 ± 1.3 | 20 | 3.9 |
| The amateurs | +1.2 ± 1.7 | 26 | 3.7 |
| The learned players | +0.3 ± 1.8 | 28 | 4.8 |
| The strong file alone among five of it | -6.2 ± 3.0 | 27 | 16.0 |

No illegal moves. The search session's own figure among strangers is 23, and 17 to 22 at the weak kinds. The sizes and the chances here take the larger ones.

## Trade-offs

| Choice | What it may cost, in bb/100 | What catches it |
| --- | --- | --- |
| No BR6 on B | **Unknown**, so over the line of 2. In the trial only BR6 found the hole `cut` | fcpa6 and wide-T decide, by the exam's rule for another tree |
| The council's attackers have empty notes | Up to about 18 from five councils, about 4 from one, against somebody who has the file and knows the council. **Over the line of 2.** B's file is public, so anybody can have it | Nothing in the exam. Decision 3 |
| Fewer sessions for the council | Nothing in play. A good council is left open in 1 of 5 exams | The limits count the error. Decision 4 |
| The safer council instead of the other | 4.4 at weak tables on a lab file, about 4 on B. **Over the line of 2** | Decision 5. The exam reads what is left of the gain |
| `r4-river` isn't played if the look says under 1.0 | Up to about 0.5 among strong files, which the exam couldn't see | The look's figure is reported |
| No outside bot at the tables | Unknown, but every table leans towards R4 | Nothing here |
| B can't be trained further | Nothing now | It isn't the exam's question (`../../outside_bot/WHY_AND_WHAT_NOW.md`) |

**Coverage.** Three strong files with one menu that isn't B's, weak players of three kinds and seven old bots, two attackers with bets off the menu. No outside bot, nobody who knows
the council, no real people.

**For `r4-river`:** never searching before the river, and maybe only in pots of two, leaves out what more search might bring: that is the search session's
choice, and it costs nothing against R4.

## B as a stranger in other exams

It stays as it is for now: its own program, locked up, asked through its server. The first exam's settings name that way, and the next kits are built on it.

**What I would do:** let every later exam read B's file with our reader. It gives the same bot to the last digit, also where nothing is stored: 36,000 of 36,000 sessions came out the same. So old
figures would stay comparable. It saves the locked-up server and about 35 minutes ($0.90) an exam. Old settings keep the old way, so nothing past changes. It is a small change in `make_config.py`,
and it isn't made here.
