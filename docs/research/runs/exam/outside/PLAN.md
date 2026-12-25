# The next exam: the outside bot's file with our council, and R4 with search on the river

**The question.** Two bots may beat R4, today's best. One sits on the outside bot's file B, which beat R4 by 1.41 ± 0.15 bb/100 in the paid match: our council adds a lot to it at weak tables. The other is R4 itself with search on the
river. Both meet the same exam on the same cards. **Not launched.** Only the owner's words are missing. All three free tests that could still say no have passed ("The last free tests").

**B with search on the river is out** (24 December, 16:40 UTC). Its free match failed by its own rule: +3.63 ± 0.58 among copies of B, but -1.26 ± 0.58 among our own files and -1.64 ± 0.41 at the learned players
(`../../outside_bot/river/`). The kit can still seat it, with its switch on `no`.

**The short answer before any money.** The attackers on B are taken as read twice ("The attackers"). All rows are read in two steps (decision 4).

| | Passes with chance | What stops it |
| --- | --- | --- |
| `b-council`: B with the council | about 19 in 20 | Only the attacker fcpa6 |
| `r4-river`: R4 with search on the river | 19 in 20 if R4 gains as much as the lab files did, 3 in 5 if it gains half of that, 1 in 30 if a quarter | R4's river is finer than a lab file's. Before it is paid for, the job looks at it. If there is less than 1.0 to repair on paper, it isn't played ("The look at R4's river") |
| `b`: B alone. Not proposed, `no` in `settings.json` | about 1 in 3 | The same learned players |

**The last free tests, all read on 24 December and all passed.** Each rule was written before its test was played.

| | What was tested | Answer | Read |
| --- | --- | --- | --- |
| `b-council` | Somebody who holds B, knows the council's rule and fakes weakness wins less than +5 bb/100 over a session (`../../outside_bot/council_on_b/FAKER.md`) | **+1.3 ± 1.1.** On our own file it was +1.6 ± 0.9 | 17:57 UTC |
| `b-council` | Among five strong files that aren't its copies it loses less than 1 bb/100 to plain B, two errors included (`../../outside_bot/council_on_b/STRONG.md`) | **+0.28 ± 0.28**, nothing lost that we can see | 18:11 UTC |
| `r4-river` | A lab file with the same search among five of B, who really play differently (`../../search_next/river/AMONG_B.md`). On B's own file this search lost among others | **+2.19 ± 0.54**, the gain holds. It says nothing about R4's finer river | 18:23 UTC |

`FAKER.md` and `STRONG.md` come to main after the exam has started, with the branches `claude/outside-base-1` and `claude/outside-river-1`.

## Needs a decision (the owner)

1. **May B be our base at all?** He is being asked. Until his word stands in `settings.json`, the config refuses to run.
2. **Launch it, with a cap of $5?** With both: $3.25 and 2 hours 8 at the speed of the first exam, $4.50 and 2 hours 58 at the lab's. With `b-council` alone: $2.30 and 1 hour 30, or $2.95 and 1 hour 57 ("Does it fit").
3. **Is it enough that the attackers never see the council itself?** The same question as in `../council/PLAN.md`, decision 1. With empty notes they meet B alone. Here that has a good
   side: it is just what we want to know about B. The bad side is worse here than on R4: B's file is public, so anybody can have it and practise against it.
4. **May the exam read its results in two steps?** Built, and **off until the owner's word stands in `settings.json`** (`owner on two steps`), because it changes how a result is read. The
   manager is for it, and puts it to him with the launch. Without it both need more sessions, and the chance of `b-council` falls from 0.96 to 0.73. "Two steps", below.
5. **Which council sits on B?** Prepared is the safer one, "pays first": it acts only against players who have paid for it. It keeps 73% ± 2 of the gain at weak tables (+12.2 instead of +16.6 on a lab file). So it
   costs 3.7 ± 0.4 bb/100 there on B, which is over the line of 2, and makes it the owner's choice. It has passed all three of its bars.
   Somebody who has our file, knows its rule and fakes weakness wins 1.6 ± 0.9 from five of them over a session, where five were allowed. From the other council, which wins more at weak tables, such a player takes 18.
   On B itself it wins 10.6 ± 0.8 at the three weak kinds, the other one 14.3 ± 0.9 (`../../outside_bot/COUNCIL_ON_B.md`). One line in `settings.json` swaps them.

## What sits it

| What | Setting |
| --- | --- |
| `b-council` | B, read by our own reader, with our council on top. First choice: the safer one, "pays first" (decision 5) |
| `b-river` | B, which searches on the river. **`no`: its free match failed** |
| `r4-river` | R4, which searches on the river, and plays its file everywhere else. It needs no leaf tables. It searches in pots of two only ("Big pots", below) |
| `b` | B alone. It plays in any case if results are read in two steps, because `b-council` is read through it. **It is only a version of its own if its switch says `yes`.** Else its page says "only measures", and nobody is asked to judge it |
| Today's best | R4, in the same seat on the same cards. A win is a win over R4 |
| The fixed file | R+, in the same seat too. The attackers are read against it, and **every limit counts against R+ as well** |
| Strong files | R4, our second stranger, the small stranger, and for `r4-river` B as well. Both seatings |
| Weak tables | The three kinds, new players every session. The seven old tables, reported |
| Attackers | **fcpa6 up to 300,000 deals, three times the usual** ("The attackers"), wide-T 22,000. They decide. No BR6 for any of them |
| The exam's checks on itself | The four known bad files and `twin`, on R+ as always |
| Judging seeds, never used | 1,316,719 (test 1), 1,316,720 (test 2), 1,316,721 (attackers). **Kept for the version after these: 1,316,722 to 1,316,724** |

**Each version has a switch of its own, and one left out changes nothing for the others.** The cards belong to the table, not to the version. So everybody who sits at a table sees the same cards,
whoever else sits the exam. A test holds this for every way to leave versions out.

**The safer council is the first choice**, because B's file is public, so anybody can practise against it (the manager). Its page is `council-pays-first.json`, the other one's `council-with-memory.json`.
**`r4-river` passed its free match** (`../../search_next/river/RESULTS.md`, on `claude/river-match-1`): +1.8 ± 0.3 among strangers, +0.7, +0.8 and +2.4 at the three weak kinds, on six lab files.

**Big pots: decided for pots of two** (the manager, 24 December, 17:46 UTC). The match's rule sends a version that this kit can't seat. The one that searches pots of three or more too won 0.1 more among strangers, about 0.9 more at the weak kinds and 20 more at the calling stations, so by the match's rule it should go. But
its way to search big pots, `multi=average` without the focus on its own hand, is what the project forbade to launch after 13 December (`tools/multiway_guard.py`). With the focus no attacker could read it. So the version for pots of two sits, which passed by itself too.
The match's setting isn't quite the forbidden one: it searches the river only, with eight times the work, and it was measured. But a ban isn't lifted on the evening of a paid run, so it stays as it is today. **The kit now asks the ban before it writes a
config.** Until today only the rented machine did.

**Nothing of the outside program runs on the rented machine.** The job downloads the file and its card tables, checks both against pinned checksums, and our own reader plays them. The way
through its server isn't needed: our reader gave the server's answer 2.1 million times out of 2.1 million (`../../outside_bot/READER.md`), and is much faster.

**All in one run**, because the start and the exam's checks on itself are paid once. That is about 50 minutes, $1.30.

**The sizes.** The exam wants to know each question to 0.22 in each test. How far a version's result lies from R4's in one session decides how many it takes:

| | One session differs by | Sessions a test: a strong file, a weak kind, the other seating | So each question is known to |
| --- | --- | --- | --- |
| `b` | 55 to 64 bb/100, L4096 39 to 54 | 30,000, 36,000 (learned 144,000), 30,000 | 0.19 to 0.2 |
| `b-council` | 10 to 29 from B | 1,500, 1,000, 300 | 0.3 among strong files, 0.6 at the weak kinds, 0.9 at the other seating |
| `r4-river` | 16 to 33 from R4 in this lab, 17 to 25 in the search session's | 2,500, 2,000, 400 | 0.3 among strong files, 0.3 at the weak kinds, 0.6 at the other seating |
| In one step: `b-council`, `r4-river` | | 4,000, 1,000, 900 and 3,000, 5,000, 600 | |

- At the usual sizes B alone would end at "not yet" in 95 of 100 exams. That is why it plays twice as many sessions.
- **`r4-river`: a true gain of about 1.25 among strong files is found with a chance of 0.8**, 1.0 with 2 in 3. With a third more time, 16 minutes at the lab's speed, 1.0 would be found in 5 of 6 exams. That is left as it was planned, when three versions had to fit under the cap.
- **The other seating is the dear one:** five searchers think 15 core seconds a session, one thinks 4. It needn't be known better: if the search
  wins anything, a strong file alone among five of it loses that. In the lab it was -6.2 ± 3.0 there and +4.0 ± 1.2 in the first seating.

**`settings.json`.** While something it needs is blank, no config is written.

| Line | What goes in | From |
| --- | --- | --- |
| `versions`, `b` | `yes` or `no`. It says `no` | The manager |
| `versions`, `b-council` | The name of its frozen page: `council-pays-first.json`, or `council-with-memory.json`, or `no` | The manager, after decision 5 |
| `versions`, `b-river` | `no`: its free match failed | Done |
| `versions`, `r4-river` | The name of its frozen page, `river.json`, or `no` | The manager, after the test among five of B |
| A council's page | Its options in one line, the commit that froze it, its label, what a faker wins from it, and how | Done, from `../../council/FROZEN_PAYS.md` |
| `river.json` | The same for the search: its options, its speed, how the attackers read it, the commit and its label | Done, from `../../search_next/river/FOR_THE_EXAM.md` |
| `owner on the file` | The owner's word on decision 1. Only if something on B is a version | The owner |
| `no stored answer` | What B does where its file has no answer. It is `its own rule`: the best other answer we found brings 0.14 ± 0.03, too little to matter | Filled in, on the manager's word |
| `owner on memory` | The owner's word on decision 3. Only if the council plays | The owner |
| `owner on two steps` | The owner's word on decision 4. **It may stay blank**: then results are read in one step, with more sessions | The owner |

**To swap or leave out a version is one line.** Its options stand on its page alone. A page with a blank on it is refused, and so is an option that isn't on the list. A search with the focus on its own hand is refused: every hand would have a solve of its own, and no attacker could read it.

**Why the council's freeze isn't simply taken over from its own exam.** There it is frozen on R4 (`../../council/FROZEN.md`). On B one thing is different: where B has no stored answer it plays a
simple rule, and the council takes such a player for a weak one. On a small model that opened its gate against 94% of equally good players (`../../outside_bot/COUNCIL_ON_B.md`). The cure changes the
council's code, so it is a new version with a freeze of its own. The freeze must hold the reader's code too, and `prepare.py sources` checks that.

## The look at R4's river

The lab's river search has a coarse file to repair. R4 has 20 times as many card groups, so it may leave little. Nobody can say before R4's file has been asked, and only the rented machine and the owner's Mac have it.

**So the job asks first**, right after the known reading: 400 rivers in pots of two among copies of R4. What does R4's own play give up there, and how much of it does the search repair? That takes a minute or two.

- **The rule, written before any figure of R4: under 1.0 bb/100 on paper, `r4-river` isn't played.** About half of a paper gain has reached the chips so far, and the exam hardly ever sees a half. The lab files say +3.6 ± 0.4 and +2.8 ± 0.2.
- Its time isn't given to anybody else. The other versions meet the same cards and get the same figures, as if it had said `no`. That saves about an hour, $1.50, at the lab's speed.
- The figure and the reason stand on the page. It is no result of the exam.
- **If the look itself breaks, the job stops**, as at any other step. So a fault can't pass for "too little to repair".
- If nobody else sits the exam, the job stops there too.

It was tried with the real program on a lab file. The sum is the search session's own: on their raw file it gives their figure, 3.57 ± 0.43.

## Two steps

**What is asked:** is B with something on top better than R4? In one step, the few sessions of the one that thinks must answer all of it. But B's play differs a lot from R4's, by 58 bb/100 in a session, and
with the council or the search it differs from B's by only 10 to 30. So nearly all of the doubt is about B, and B alone can play thousands of cheap sessions beside it.

**In two steps:** what is added to B, on the few sessions, plus what B wins more than R4, on its many. Every limit, every bar and the two tests stay as they are.

**This only works if the bot on top plays B's own hands where it changes nothing.** The council didn't at first: it drew its moves with other numbers than B alone, so the two played different
hands. One session then differed by 44 bb/100 among strong files. With the repair (pull request 370, found by the small run) it is 14.

**`r4-river` uses it once.** Over R4 it is read straight, as ever. Only for the limits against R+ it takes R4 against R+ from B's many sessions, where both sit too. At B's own table nobody plays many, so there it is one step.

- **The two tests stay apart.** Both steps of test 1 use test 1's cards, and the few sessions are the first of B's own. If the cards aren't the same, the table counts as missing.
- **The error counts that these sessions are in both steps.** 400 made-up exams from one truth: both ways give the same average, and the error is what it says, also if what is added goes with or
  against B's own luck.
- **Whoever adds nothing gets B's answer, limit by limit.** Where B alone fails, it fails.

| | One step | Two steps |
| --- | --- | --- |
| Chance that `b-council` passes | 0.73 | 0.96 |
| Its tables at the lab's speed | 1 hour 51 | 49 minutes |
| Chance that `r4-river` passes if it truly wins 1.0, 1.5, 2.0 | 0.73, 0.86, 0.87 | 0.66, 0.90, 0.91 |
| Its tables at the lab's speed | 75 minutes | 46 minutes |

## What a searcher needs that a plain file doesn't

| | A plain file | B or R4 with search on the river |
| --- | --- | --- |
| BR6 | Decides, for files in our own tree | **Can't run on search.** The two attackers decide |
| The attackers | They read the file's chances for every hand | They must ask the search what it would do with **every** hand it could hold. `search lbr6` does that, one solve for a spot |
| Its time a decision | Nothing to report | Reported beside the verdict, from its frozen page. Never a gate |
| How far it may lose | 0.75 among strong files, 2 at a weak kind | **The same.** The exam's rule would let a searcher lose 3 |

- **Nothing in the exam's rules forbids it.** One rule would have stopped it: two full-size strangers are needed before anybody is adopted, and R4 with search has only one, because R4 is its own
  file. So B sits at its tables as the second one, read by our reader.
- **It is held to a plain file's limits** (the manager's word, 24 December, before any figure of them existed). The rule's looser ones are for slow searchers that play few sessions, and these are quick. For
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

## What each verdict means, fixed now

"Passes" means: it clearly beats R4 twice on fresh cards, among strong files or at the weak tables, and breaks no limit against R4 or R+. The owner says yes before anything is switched.

| Who passes | What we then have |
| --- | --- |
| **Nobody** | R4 stays today's best. B stays a stranger in other versions' exams. No second try with other settings on these seeds |
| **One of them** | It is the bot. If it sits on B, that doesn't make B alone the bot: nobody asked about that one |
| **Two or three** | One of them is the bot until the next step, by the rule below. The next step is a direct match between them, and then a version with both ideas |
| **Only `r4-river`** | We don't need the outside file. The search goes on top of whichever file wins later |

**What a yes to a bot on B doesn't mean.** Nothing changes for our own files. New ones are trained and compared as before, with R4, and B stays one of the strangers for them.

**If two or three pass** (the manager's rule, 24 December, before any figure):

1. Each gets one average over R4: half its gain among the strong files where all of them sat, half its gain at the three weak kinds. Both tests count.
2. The largest average leads.
3. Whoever is less than two standard errors behind it, on the same cards, counts as level with it.
4. **Of those that are level, the simplest is the bot: first `b`, then `r4-river`, then `b-river`, then `b-council`.**

The page works this out and prints the averages, the gaps and the reason. The manager had `b-river` before `r4-river` and left the order open. I turned these two round: both think equally much, but R4 is our own file,
BR6 has searched it for holes, and nobody outside has it. The council comes last because it remembers, and because no attacker sees it here.

**What the average leaves out:** what somebody who fakes weakness takes from the council (decision 3). It stands beside the verdict, and the owner weighs it.

**The three keep every session one by one**, on the same cards. So the page also prints the difference between each two of them, among strong files and at weak tables. That line decides nothing.

"Not yet" for one of them is no answer, and nothing is switched before everybody has one. If a check of the exam on itself failed, there is no answer about anybody, and the owner hears it first.
`prepare.py result` prints all this.

**Beside every verdict stands what the exam can't see**, printed by the page itself. For B: no bot of somebody else sat here, somebody who fakes weakness didn't either, and for the council "passed the attackers" is a
sentence about B and not about the council. The attackers do ask the search what it would do with every hand.

## The version after these

The council and search on the river in one bot was built for this place (`claude/council-river-1`). On B it won't come: with search on the river B loses among our own files and at the learned players. So the place stays empty for now, `fifth` says `no`. Another new version can
use this kit **without new code**: one page with its whole name, the line `fifth` in `settings.json`, and the seeds 1,316,722 to 1,316,724, which are kept for it. Whoever is the bot by then sits beside it, on its page as it is, and the rule
for two that pass says which of them is the bot. Its sizes are set already, it is held to a plain file's limits, and it is read in two steps through B (or R4). Its run has files and a name of its own. `LAUNCH.md`, "The next version".

## The chances

1,500 made-up exams each, through the exam's own reader with this exam's real config and sizes (`chances.py`). So a chance is known to about 0.01. The attackers are as in "The attackers":
fcpa6 wins around 4 more from B than from R+, give or take 2. The council's sessions are counted at the spreads that the small whole run measured.

| The truth | Adopted | Refused | Not yet | What stops it | What leaves it open |
| --- | --- | --- | --- | --- | --- |
| B with the safer council ("pays first"), in two steps: two thirds of the gain | **0.96** | 0.04 | 0.00 | fcpa6 0.04 | nothing |
| The same in one step | **0.73** | 0.04 | 0.23 | fcpa6 0.04 | the other seating 0.22, a weak kind 0.01 |
| B with the other council, as measured on B at the weak kinds, in two steps | **0.96** | 0.04 | 0.00 | fcpa6 0.04 | nothing |
| The same in one step | **0.76** | 0.03 | 0.21 | fcpa6 0.03 | the other seating 0.21 |
| The safer council, if only a third of the gain is left on B, in two steps | **0.96** | 0.03 | 0.00 | fcpa6 0.03 | nothing |
| The same in one step | **0.31** | 0.05 | 0.64 | fcpa6 0.05 | a weak kind 0.40, the other seating 0.22 |
| B alone, exactly as measured | **0.05** | 0.95 | 0.00 | a weak kind 0.95, fcpa6 0.04 | nothing |
| B alone, over what the weak tables leave open | **0.35** | 0.65 | 0.00 | a weak kind 0.64, fcpa6 0.03 | nothing |

- **The council's chance rests on fcpa6 alone**, as long as a third of its gain at the weak kinds is there on B too. If nothing of it were left, it would pass in 1 exam of 50. On B itself it keeps 74% ± 2.

- **B alone stands or falls with them too** (below).
- **A better answer where nothing is stored doesn't help B.** The best one we found brings 0.14 ± 0.03. To be allowed at the learned players, it must win about 0.25 there.
- **With the council the weak kinds are no risk.** On B itself it wins 14.3 ± 0.9 more there (`../../outside_bot/COUNCIL_ON_B.md`), and on fresh sessions 14.3 ± 1.2 again. The safer council
  wins 10.6 ± 0.8 there on B: formula 11.5, amateur 11.8, learned 8.5. The table counts with two thirds of 14.3, so a bit less. Among strong files the table takes what the first one does on R4, 0.5 lost at most. The small whole run says +2.0 ± 1.2 on B, too few sessions to count.
- **Among strong files nothing is in doubt.** B's lead there, 1.41, is three times what a clear win takes (0.48).

### R4 with search on the river

On paper the search repairs 3.6 ± 0.4 bb/100 of a lab file among strong players, and about half of it reached the chips: +1.8 ± 0.3 in the free match. **R4 may gain less.** It has 20 times as many card groups, so its river has less to repair.
And the strangers in that match are relatives: the same tree and the same trainer. The sums, if it loses nothing at the weak kinds, a strong file alone among five of it loses what it wins, and the attackers win no more from it than from R4:

| It truly wins | In two steps: adopted | Refused | In one step: adopted | Refused |
| --- | --- | --- | --- | --- |
| +0 | 0.00 | 1.00 | 0.00 | 1.00 |
| +0.5 | 0.05 | 0.95 | 0.08 | 0.92 |
| +1 | 0.66 | 0.34 | 0.73 | 0.27 |
| +1.5 | 0.90 | 0.10 | 0.86 | 0.14 |
| +2 | 0.91 | 0.09 | 0.87 | 0.13 |
| +3 | 0.91 | 0.09 | 0.87 | 0.13 |

- **If it wins at the weak kinds too, it passes more easily**, in two steps: +1.8 among strong files and +1.3 at the weak kinds, as on the lab files: 0.94. Half of both: 0.58. A quarter of both: 0.03. In one step 0.95, 0.84 and 0.05.
- **0.5 is about the least that can pass, by the exam's own bar**: a clear win twice.
- **If something else gets worse, at +2:** 1 lost at every weak kind: 0.13. No gain at all in the other seating: 0.24. The attackers win 5 more: 0.61. 10 more: 0.02.
- **It starts with a handicap that isn't its own.** wide-T already wins 5.3 more from R4 than from R+, R4 is 0.51 behind R+ at the learned players, and the limits count from R+ too. That is 1 refusal in 11.
- An attacker's spread from deal to deal on it is still a guess.

### The learned players: where B alone may be refused

The lab read B 1.45 ± 0.58 behind R4 there. The limit is 2, error included, and it counts against R+ too, which is 0.51 ahead of R4 at that table. **So a true 1.45 is refused in 19 of 20 exams**, whatever is
played: against R+ it is 1.96. About 1.2 behind R4 is the most that can pass. More sessions don't move the limit. They make a wrong "no" rarer. How often B alone is refused for this table:

| Sessions a test, by what B truly is behind R4 | -0.5 | -1.0 | -1.25 | -1.45 | -1.75 |
| --- | --- | --- | --- | --- | --- |
| 18,000 | 0.26 | 0.73 | 0.90 | 0.96 | 1.00 |
| 36,000 | 0.06 | 0.54 | 0.87 | 0.98 | 0.99 |
| 72,000 | 0.01 | 0.29 | 0.78 | 0.96 | 1.00 |
| 144,000 | 0.00 | 0.05 | 0.56 | 0.93 | 1.00 |
| 288,000 | 0.00 | 0.00 | 0.27 | 0.94 | 1.00 |

**So it plays 144,000 sessions there, written down now, before any run.** It costs about 5 cents more than 36,000. If B is truly 1.0 behind, it is refused wrongly in 5% of exams instead of 54%. Over
everything the lab leaves open, B alone passes with chance 0.35 instead of about 0.2. **B with the council is never refused for this table** in the sums: it wins about 12 more there.

### The attackers

**fcpa6 plays up to 300,000 deals here, not 100,000.** That departs from the owner's size of 22 December, upwards, and is fixed before any judging deal (the manager's proposal; he tells the owner with
the launch). The limit stays: at most 10 more than from R+, error included. wide-T stays at 22,000.

**Why.** Two readings on tuning seeds (`../../outside_bot/ATTACKERS.md`):

| What fcpa6 wins more from B | |
| --- | --- |
| than from a lab file of ours, first reading | +2.46 ± 1.61 |
| than from the same lab file, with B's own play before the flop | +5.67 ± 1.72 |
| than from R+, on other deals | +2.0 ± 1.9 |

So the truth is around 4, give or take 2, and that is near enough to the limit to be refused by bad luck. How often fcpa6 lets a version on B through:

| It truly wins so much more than from R+ | +2 | +4 | +5.7 | +7 | +8 | +10 |
| --- | --- | --- | --- | --- | --- | --- |
| With 100,000 deals (the manager's sums) | | 0.94 | 0.71 | 0.41 | 0.21 | 0.02 |
| With 300,000 | 1.00 | 1.00 | 0.99 | 0.85 | 0.49 | 0.03 |

Over all that is open, a version on B is refused for fcpa6 in 1 exam of 25 instead of 1 of 6. One that is really past the limit still doesn't get through.

- **Those that think meet only the first 100,000 of these deals**, because search is dear. The rest is read in two steps, as at the tables: what fcpa6 wins more from the search or the council than from the
  file under it, on those 100,000, plus what it wins more from that file than from R+, on all 300,000. The error counts that the first deals are in both. A test holds the average and the error against a made-up truth.
- Without the owner's word on two steps, `b-council` plays all 300,000 itself (it is cheap), and `r4-river` 100,000 as before.
- The early stops stay as they are, by share of the deals.
- **wide-T wins 138 ± 12 less from B** than from the lab file on the same cards, and about 120 ± 13 less than from R+ on others. That is far from any limit.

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
| `b-council`: its tables | 52 | 49 | 30 |
| The attackers on it: they meet B alone | 3 | 3 | 2 |
| `r4-river`: its tables, the job's very last | 49 | 46 | 29 |
| The attackers on it | 12 | 12 | 7 |
| fcpa6's 200,000 more deals against R+, R4 and B, if it stops at a quarter as usual | 4 | 4 | 3 |

| What sits it | At the lab's speed | At the speed of the first exam |
| --- | --- | --- |
| **`b-council` and `r4-river`** | **2 h 58, $4.50** | **2 h 08, $3.25** |
| **`b-council` alone** | **1 h 57, $2.95** | **1 h 30, $2.30** |
| Both, read in one step | 4 h 20: far more than fits | 2 h 59, $4.55 |
| `b-council` alone, read in one step | 2 h 51, $4.35 | 2 h 03, $3.10 |

- **The cap is $5 in all cases.** The machine works about 3 hours at most and keeps a quarter of an hour of the money to save and stop. Read in two steps, both fit, just so at the lab's speed. If fcpa6 plays all 300,000 deals to the end against every file, that is up to
  12 minutes more. Then the last minutes of `r4-river` wouldn't fit at the lab's speed. `b-council` alone always fits: $3.25 at most.
- **If the time ends all the same, R4 with search is what is missing.** Its tables are the job's very last, after everybody's attackers and BR6. Then `b-council` has its answer, `r4-river` says "not yet", and
  everything finished stays in the bucket. That is the manager's order.
- **The safer council thinks about 1.8 times as long as the other one**, because it keeps an account for every player: 7.5 core seconds a session among strong files instead of 4.1, 6 to 9 at the weak kinds, and 35 instead of 17 where five of it play one strong file. Measured
  on B's real file. The first version of this page had counted with the other council's times. By the clock the lab was slower still, only because B's 28 GB don't fit into 15 GB of memory. The rented machine has 128.
- **The river search:** 3.9 core seconds a session for one, 15 for five, 0.26 for a deal of fcpa6 and 0.81 for one of wide-T (the search session's figures; this lab's are 4.1 and 16). The attackers play once in this exam, not once a test.

## The small whole run

**It is through** (24 December, 15:19 to 17:28 UTC, $0): the job from start to end over exactly the frozen code, with the safer council, both searches, B's real file, and small lab files in place of ours. Tuning seeds 1,316,635 to 1,316,637. It stopped once
at this lab's own time limit and went on with its last nine tables. **Practice, no strength result.**

| What it had to show | |
| --- | --- |
| The known reading | Repeats to the last digit |
| `twin`, the same file under a second name | 0 at every table |
| `likeliest`, `cut`, `thinker` | Refused |
| `big-pot` | -5.8 ± 1.9 in 240 sessions, too few to refuse it. So the page says that this exam can't be trusted, as it should. The real exam plays 800: the two so far read -5.9 ± 0.9 and -7.1 ± 0.9, and refused it |
| Illegal moves | None, in any table |
| The look at the stand-in's river | +2.90 ± 0.38 on paper, so it was played |
| Tables and attackers in two steps | Read. fcpa6 played 2,000 deals against the files and 700 against those that think, as set |
| `r4-river`'s tables | The job's very last |

| What is added to B, one session differs by | Among strong files | At the weak kinds | Five of it, one strong file |
| --- | --- | --- | --- |
| The council | 14, 11, 11, 10 | 20 to 29 | 14, 23, 2, 12 |
| Search on the river | 28 to 29 | 17 to 31 | 23 to 34 |

So the sizes hold. Only the other seating was counted too small for the council, 5 instead of about 15. Its chance stays 0.96 with that, also with 20.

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
| Few sessions for everyone that thinks | Nothing in play. In one step a good council is left open in 1 of 5 exams | The limits count the error. Decision 4 |
| The safer council instead of the other | 4.4 at weak tables on a lab file, 3.7 ± 0.4 on B. **Over the line of 2** | Decision 5. The exam reads what is left of the gain |
| `r4-river` isn't played if the look says under 1.0 | Up to about 0.5 among strong files, which the exam couldn't see | The look's figure is reported |
| `r4-river` searches in pots of two only, though the river match's rule had sent the version with big pots | 0.1 among strangers, about 0.9 at the weak kinds, measured on lab files. 20 at the calling stations | The match measured it. The manager's word of 24 December, 17:46 UTC: the ban on that setting stays |
| The search stops at the river | What more search might bring. Nothing against R4 alone | Nothing here |
| Search only the attackers can read, without a focus on its own hand | Unknown, the search session's choice | Its match plays the very version that sits here |
| No outside bot at the tables | Unknown, but every table leans towards R4 | Nothing here |
| B can't be trained further | Nothing now | It isn't the exam's question (`../../outside_bot/WHY_AND_WHAT_NOW.md`) |

**Coverage.** Three strong files with one menu that isn't B's, weak players of three kinds and seven old bots, two attackers with bets off the menu. No outside bot, nobody who knows
the council, no real people.



## B as a stranger in other exams

It stays as it is for now: its own program, locked up, asked through its server. The first exam's settings name that way, and the next kits are built on it.

**What I would do:** let every later exam read B's file with our reader. It gives the same bot to the last digit, also where nothing is stored: 36,000 of 36,000 sessions came out the same. So old
figures would stay comparable. It saves the locked-up server and about 35 minutes ($0.90) an exam. Old settings keep the old way, so nothing past changes. It is a small change in `make_config.py`,
and it isn't made here.
