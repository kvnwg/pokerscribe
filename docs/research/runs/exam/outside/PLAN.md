# The next exam: the outside bot's file with our council or with search on the river, and R4 with that search

**The question.** Three bots may beat R4, today's best. Two sit on the outside bot's file B, which beat R4 by 1.41 ± 0.15 bb/100 in the paid match: our council adds a lot to it at weak tables, and search on the river may add
something everywhere. The third is R4 itself with search on the river. All meet the same exam on the same cards. **Not launched.** Missing are the owner's words and what the frozen pages still lack ("`settings.json`" below).

**The short answer before any money.** The attackers on B are taken as read twice ("The attackers"). All rows are read in two steps (decision 4).

| | Passes with chance | What stops it |
| --- | --- | --- |
| `b-council`: B with the council | about 19 in 20 | Only the attacker fcpa6 |
| `b-river`: B with search on the river | about 3 in 4 if the search adds 1 at every weak kind, 9 in 10 if it adds 2, 1 in 6 if it adds nothing there | The players learned from recorded hands: B alone is 1.45 ± 0.58 behind R4 there |
| `r4-river`: R4 with search on the river | about 2 in 3 if it truly wins 1 among strong files, 9 in 10 from 1.5 on, next to nothing below 0.5 | Before it is paid for, the job looks at R4's own river. If there is less than 1.0 to repair on paper, it isn't played ("The look at R4's river") |
| `b`: B alone. Not proposed, `no` in `settings.json` | about 1 in 3 | The same learned players |

## Needs a decision (the owner)

1. **May B be our base at all?** He is being asked. Until his word stands in `settings.json`, the config refuses to run.
2. **Launch it, with a cap of $5?** Expected with all three: $3.60 and 2 hours 22 at the speed of the first exam. At the lab's speed it would be $5.10, and the end of `r4-river` wouldn't fit under the cap. If the time ends, what is missing is R4 with search, then nothing else ("Does it fit").
3. **Is it enough that the attackers never see the council itself?** The same question as in `../council/PLAN.md`, decision 1. With empty notes they meet B alone. Here that has a good
   side: it is just what we want to know about B. The bad side is worse here than on R4: B's file is public, so anybody can have it and practise against it.
4. **May the exam read its results in two steps?** Built, and **off until the owner's word stands in `settings.json`** (`owner on two steps`), because it changes how a result is read. The
   manager is for it, and puts it to him with the launch. Without it `b-river` can't sit at all, and the other two need more sessions. "Two steps", below.
5. **Which council sits on B?** Prepared is the safer one, "pays first": it acts only against players who have paid for it. It keeps 73% ± 2 of the gain at weak tables (+12.2 instead of +16.6 on a lab file). So it
   costs about 4 bb/100 there, which is over the line of 2, and makes it the owner's choice. It has passed two of its three bars. The third, somebody who fakes weakness, is being played. The other
   council wins more, but somebody who fakes weakness takes 18 from five of them. One line in `settings.json` swaps them.

## What sits it

| What | Setting |
| --- | --- |
| `b-council` | B, read by our own reader, with our council on top. First choice: the safer one, "pays first" (decision 5) |
| `b-river` | B, which searches on the river, and plays its file everywhere else |
| `r4-river` | The same with R4. Neither search needs leaf tables. For now both search in pots of two only |
| `b` | B alone. It plays in any case if results are read in two steps, because `b-council` and `b-river` are read through it. **It is only a version of its own if its switch says `yes`.** Else its page says "only measures", and nobody is asked to judge it |
| Today's best | R4, in the same seat on the same cards. A win is a win over R4 |
| The fixed file | R+, in the same seat too. The attackers are read against it, and **every limit counts against R+ as well** |
| Strong files | R4, our second stranger, the small stranger, and for `r4-river` B as well. Both seatings |
| Weak tables | The three kinds, new players every session. The seven old tables, reported |
| Attackers | **fcpa6 up to 300,000 deals, three times the usual** ("The attackers"), wide-T 22,000. They decide. No BR6 for any of them |
| The exam's checks on itself | The four known bad files and `twin`, on R+ as always |
| Judging seeds, never used | 1,316,719 (test 1), 1,316,720 (test 2), 1,316,721 (attackers). **Kept for the version after these: 1,316,722 to 1,316,724** |

**Each version has a switch of its own, and one left out changes nothing for the others.** The cards belong to the table, not to the version. So everybody who sits at a table sees the same cards,
whoever else sits the exam. A test holds this for every way to leave versions out.

**The safer council is the first choice**, because B's file is public, so anybody can practise against it (the manager). Its page is `council-pays-first.json`, the other one's `council-with-memory.json`. If it
fails its last bar, the second one takes its place or `b-council` says `no`, as the owner decides. **`b-river` and `r4-river` each sit only if their free match passes**, today.

**Nothing of the outside program runs on the rented machine.** The job downloads the file and its card tables, checks both against pinned checksums, and our own reader plays them. The way
through its server isn't needed: our reader gave the server's answer 2.1 million times out of 2.1 million (`../../outside_bot/READER.md`), and is much faster.

**All in one run**, because the start and the exam's checks on itself are paid once. That is about 50 minutes, $1.30.

**The sizes.** The exam wants to know each question to 0.22 in each test. How far a version's result lies from R4's in one session decides how many it takes:

| | One session differs by | Sessions a test: a strong file, a weak kind, the other seating | So each question is known to |
| --- | --- | --- | --- |
| `b` | 55 to 64 bb/100, L4096 39 to 54 | 30,000, 36,000 (learned 144,000), 30,000 | 0.19 to 0.2 |
| `b-council` | 14 to 38 from B | 1,500, 1,000, 300 | 0.24 among strong files, 0.6 at the weak kinds |
| `b-river` | about 25 from B | 1,200, 2,000 (learned 6,000), 250 | 0.5 among strong files, 0.3 at the weak kinds, 0.9 at the other seating |
| `r4-river` | 20 to 29 from R4 in this lab, 17 to 23 in the search session's | 2,500, 2,000, 400 | 0.3 among strong files, 0.3 at the weak kinds, 0.6 at the other seating |
| In one step: `b-council`, `r4-river` | | 4,000, 1,000, 900 and 3,000, 5,000, 600 | |

- At the usual sizes B alone would end at "not yet" in 95 of 100 exams. That is why it plays twice as many sessions.
- **`b-river` plays little among strong files**, because B is far ahead there already. Its sessions go to the learned players, the only place where it may be refused.
- **`r4-river`: a true gain of about 1.25 among strong files is found with a chance of 0.8**, 1.0 with 2 in 3. With a third more time, 16 minutes at the lab's speed, 1.0 would be found in 5 of 6 exams. That doesn't fit under the cap with the other two.
- **The other seating is the dear one:** five searchers think 15 core seconds a session, one thinks 4. It needn't be known better: if the search
  wins anything, a strong file alone among five of it loses that. In the lab it was -6.2 ± 3.0 there and +4.0 ± 1.2 in the first seating.

**`settings.json`.** While something it needs is blank, no config is written.

| Line | What goes in | From |
| --- | --- | --- |
| `versions`, `b` | `yes` or `no`. It says `no` | The manager |
| `versions`, `b-council` | The name of its frozen page: `council-pays-first.json`, or `council-with-memory.json`, or `no` | The manager, after decision 5 |
| `versions`, `b-river` | The name of its frozen page, `b-river.json`, or `no` | The manager, after its free match |
| `versions`, `r4-river` | The name of its frozen page, `river.json`, or `no` | The manager, after its free match |
| A council's page | Its options in one line (there already), the commit that froze it, its label, what a faker wins from it, and how | The council's session |
| `b-river.json`, `river.json` | The same for the search: its options (there already), its speed, how the attackers read it, the commit and its label | The search session |
| `owner on the file` | The owner's word on decision 1. Only if something on B is a version | The owner |
| `no stored answer` | What B does where its file has no answer. It is `its own rule`: the best other answer we found brings 0.14 ± 0.03, too little to matter | Filled in, on the manager's word |
| `owner on memory` | The owner's word on decision 3. Only if the council plays | The owner |
| `owner on two steps` | The owner's word on decision 4. **It may stay blank**: then results are read in one step, with more sessions, and `b-river` must say `no` | The owner |

**To swap or leave out a version is one line.** Its options stand on its page alone. A page with a blank on it is refused, and so is an option that isn't on the list. If its match says
that R4's search should search big pots too, `river.json` gets that line instead; it is allowed already. A search with the focus on its own hand is refused: every hand would have a solve of its own, and no attacker could read it.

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
- **`b-river` needs no look.** Its free match is played with B's real file.

It was tried with the real program on a lab file. The sum is the search session's own: on their raw file it gives their figure, 3.57 ± 0.43.

## Two steps

**What is asked:** is B with something on top better than R4? In one step, the few sessions of the one that thinks must answer all of it. But B's play differs a lot from R4's, by 58 bb/100 in a session, and
with the council or the search it differs from B's by only 10 to 38. So nearly all of the doubt is about B, and B alone can play thousands of cheap sessions beside it.

**In two steps:** what is added to B, on the few sessions, plus what B wins more than R4, on its many. Every limit, every bar and the two tests stay as they are.

**This only works if the bot on top plays B's own hands where it changes nothing.** The council didn't at first: it drew its moves with other numbers than B alone, so the two played different
hands. One session then differed by 44 bb/100 among strong files. With the repair (`claude/council-draw-1`, found by the small run) it is 14.

**`r4-river` uses it once.** Over R4 it is read straight, as ever. Only for the limits against R+ it takes R4 against R+ from B's many sessions, where both sit too. At B's own table nobody plays many, so there it is one step.

- **The two tests stay apart.** Both steps of test 1 use test 1's cards, and the few sessions are the first of B's own. If the cards aren't the same, the table counts as missing.
- **The error counts that these sessions are in both steps.** 400 made-up exams from one truth: both ways give the same average, and the error is what it says, also if what is added goes with or
  against B's own luck.
- **Whoever adds nothing gets B's answer, limit by limit.** Where B alone fails, it fails.

| | One step | Two steps |
| --- | --- | --- |
| Chance that `b-council` passes | 0.77 | 0.96 |
| Its tables at the lab's speed | 50 minutes | 23 minutes |
| Chance that `r4-river` passes if it truly wins 1.0, 1.5, 2.0 | 0.73, 0.86, 0.87 | 0.66, 0.90, 0.91 |
| Its tables at the lab's speed | 75 minutes | 46 minutes |
| `b-river` | Not possible: its few sessions would never settle the learned players | 34 minutes |

## What a searcher needs that a plain file doesn't

| | A plain file | B or R4 with search on the river |
| --- | --- | --- |
| BR6 | Decides, for files in our own tree | **Can't run on search.** The two attackers decide |
| The attackers | They read the file's chances for every hand | They must ask the search what it would do with **every** hand it could hold. `search lbr6` does that, one solve for a spot |
| Its time a decision | Nothing to report | Reported beside the verdict, from its frozen page. Never a gate |
| How far it may lose | 0.75 among strong files, 2 at a weak kind | **The same.** The exam's rule would let a searcher lose 3 |

- **Nothing in the exam's rules forbids it.** One rule would have stopped it: two full-size strangers are needed before anybody is adopted, and R4 with search has only one, because R4 is its own
  file. So B sits at its tables as the second one, read by our reader. B with search has two anyway: R4 and our second stranger.
- **Both are held to a plain file's limits** (the manager's word, 24 December, before any figure of them existed). The rule's looser ones are for slow searchers that play few sessions, and these are quick. For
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

The council and search on the river in one bot is being built (`claude/council-river-1`). After tonight it can use this kit **without new code**: one page with its whole name, the line
`fifth` in `settings.json`, and the seeds 1,316,722 to 1,316,724, which are kept for it. Whoever is the bot by then sits beside it, on its page as it is, and the rule for two that pass
says which of them is the bot. Its sizes are set already, it is held to a plain file's limits, and it is read in two steps through B (or R4). Its run has files and a name of its own. `LAUNCH.md`, "The next version".

## The chances

1,500 made-up exams each, through the exam's own reader with this exam's real config and sizes (`chances.py`). So a chance is known to about 0.01. The attackers are as in "The attackers":
fcpa6 wins around 4 more from B than from R+, give or take 2.

| The truth | Adopted | Refused | Not yet | What stops it | What leaves it open |
| --- | --- | --- | --- | --- | --- |
| B with the safer council ("pays first"), in two steps: two thirds of the gain | **0.96** | 0.04 | 0.00 | fcpa6 0.04 | nothing |
| The same in one step | **0.76** | 0.04 | 0.20 | fcpa6 0.04 | the other seating 0.19, a weak kind 0.01 |
| B with the other council, as measured on B at the weak kinds, in two steps | **0.95** | 0.05 | 0.00 | fcpa6 0.05 | nothing |
| The same in one step | **0.78** | 0.03 | 0.19 | fcpa6 0.03 | the other seating 0.19 |
| B with search on the river: +1 among strong files, +0 at every weak kind | **0.17** | 0.83 | 0.00 | a weak kind 0.82, fcpa6 0.07 | nothing |
| +1 among strong files, +0.5 at every weak kind | **0.46** | 0.54 | 0.00 | a weak kind 0.50, fcpa6 0.06 | nothing |
| +1 among strong files, +1 at every weak kind | **0.75** | 0.25 | 0.00 | a weak kind 0.20, fcpa6 0.05 | nothing |
| +1 among strong files, +2 at every weak kind | **0.93** | 0.07 | 0.00 | fcpa6 0.06, a weak kind 0.01 | nothing |
| +2 among strong files, +2 at every weak kind | **0.92** | 0.08 | 0.00 | fcpa6 0.07, a weak kind 0.01 | nothing |
| B alone, exactly as measured | **0.05** | 0.95 | 0.00 | a weak kind 0.95, fcpa6 0.04 | nothing |
| B alone, over what the weak tables leave open | **0.35** | 0.65 | 0.00 | a weak kind 0.64, fcpa6 0.03 | nothing |

- **B with search passes or fails with the learned players**, whatever it wins among strong files. So its free match should look there too: about 1 more than B alone is what it takes for 3 in 4.

- **B alone stands or falls with them too** (below).
- **A better answer where nothing is stored doesn't help B.** The best one we found brings 0.14 ± 0.03. To be allowed at the learned players, it must win about 0.25 there.
- **With the council the weak kinds are no risk.** On B itself it wins 14.3 ± 0.9 more there (`../../outside_bot/COUNCIL_ON_B.md`), and on fresh sessions 14.3 ± 1.2 again. The safer council's two thirds of
  that are enough too: it keeps 73%, so about 10 on B. Among strong files nobody has measured either of them on B: the table takes what the first one does on R4.
- **Among strong files nothing is in doubt.** B's lead there, 1.41, is three times what a clear win takes (0.48).

### R4 with search on the river

On paper the search repairs 3.6 ± 0.4 bb/100 of a lab file among strong players. What it brings on R4 is being measured today. The sums, if it loses nothing at the weak kinds, a strong
file alone among five of it loses what it wins, and the attackers win no more from it than from R4:

| It truly wins | In two steps: adopted | Refused | In one step: adopted | Refused |
| --- | --- | --- | --- | --- |
| +0 | 0.00 | 1.00 | 0.00 | 1.00 |
| +0.5 | 0.05 | 0.95 | 0.08 | 0.92 |
| +1 | 0.66 | 0.34 | 0.73 | 0.27 |
| +1.5 | 0.90 | 0.10 | 0.86 | 0.14 |
| +2 | 0.91 | 0.09 | 0.87 | 0.13 |
| +3 | 0.91 | 0.09 | 0.87 | 0.13 |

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

**Why.** Two readings on tuning seeds (`../../outside_bot/ATTACKERS.md`, on its way to main):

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
| `b-council`: its tables | 28 | 26 | 16 |
| The attackers on it: they meet B alone | 3 | 3 | 2 |
| `b-river`: its tables | 36 | 34 | 21 |
| The attackers on it | 12 | 12 | 7 |
| `r4-river`: its tables, the job's very last | 49 | 46 | 29 |
| The attackers on it | 12 | 12 | 7 |
| fcpa6's 200,000 more deals against R+, R4 and B, if it stops at a quarter as usual | 4 | 4 | 3 |

| What sits it | At the lab's speed | At the speed of the first exam |
| --- | --- | --- |
| **All three** | **3 h 21, $5.10: the end of `r4-river` doesn't fit** | **2 h 22, $3.60** |
| `b-council` and `b-river` | 2 h 20, $3.55 | 1 h 43, $2.60 |
| `b-council` and `r4-river` | 2 h 35, $3.95 | 1 h 54, $2.90 |
| `b-council` alone | 1 h 34, $2.40 | 1 h 16, $1.95 |

- **The cap ends the work after about 3 hours**, because the machine keeps a quarter of an hour to save and stop. All three fit if a rented core is at least 1.15 times as fast as the lab's. If fcpa6 plays all 300,000 deals to the end against every file, that is 12 minutes more. In the first exam it was 1.6 times.
- **If the time ends, R4 with search is what is missing.** Its tables are the job's very last, after everybody's attackers and BR6. Then `b-council` and `b-river` have their answers, `r4-river` says "not yet", and
  everything finished stays in the bucket. That is the manager's order: first the council, then search on B, then search on R4.
- **The council thinks as long on B's file as on ours:** 63 against 63 core seconds for the same 16 sessions, 80 against 80 with five of it at the table. In the lab it took up to twice as long by the clock, only because
  B's 28 GB don't fit into 15 GB of memory. The rented machine has 128.
- **The river search:** 3.9 core seconds a session for one, 15 for five, 0.26 for a deal of fcpa6 and 0.81 for one of wide-T (the search session's figures; this lab's are 4.1 and 16). The attackers play once in this exam, not once a test.

## The small whole run

**Playing now**, with the real code of all three, B's real file and small lab files in place of ours. Its figures come here.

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
| The safer council instead of the other | 4.4 at weak tables on a lab file, about 4 on B. **Over the line of 2** | Decision 5. The exam reads what is left of the gain |
| `r4-river` isn't played if the look says under 1.0 | Up to about 0.5 among strong files, which the exam couldn't see | The look's figure is reported |
| The search stops at the river, and only in pots of two | What more search might bring. Nothing against B or R4 alone | The free matches measure what it does bring |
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
