# The next exam: the outside bot's file as a version, and R4 with search on the river

**The question.** Three ideas may beat R4, today's best. The outside bot's file B beat it by 1.41 ± 0.15 bb/100 in the paid match. Our council adds a lot at weak tables, on any file. And R4 may
get better if it thinks on the river. All three meet the same exam on the same cards. **Not launched.** Missing are the owner's words and the settings below.

**The short answer before any money**, if the two attackers win no more from a version than from R+ (B) or from R4 (R4 with search):

| | Passes with chance | What stops it |
| --- | --- | --- |
| `b`: B alone | about 1 in 3 | The players learned from recorded hands: B is 1.45 ± 0.58 behind R4 there |
| `b-council`: B with the council | about 3 in 4, or nearly always if its row is read in two steps (decision 4) | Mostly nothing. Read in one step, 1 exam in 5 stays open, because the council plays too few sessions |
| `r4-river`: R4 with search on the river | __RIVERSHORT__ | __RIVERWHY__ |

What the attackers win from B or from R4 with search nobody knows yet, and it decides everything ("The chances").

## Needs a decision (the owner)

1. **May B be our base at all?** He is being asked. Until his word stands in `settings.json`, the config refuses to run.
2. **Launch it, with a cap of $5?** Expected with all three: about $3.20 to $4.90, 2 hours 5 to 3 hours 15. With `b` and `b-council` only: about $2.40 to $3.55 ("Does it fit").
3. **Is it enough that the attackers never see the council itself?** The same question as in `../council/PLAN.md`, decision 1. With empty notes they meet B alone. Here that has a good
   side: it is just what we want to know about B. The bad side is worse here than on R4: B's file is public, so anybody can have it and practise against it.
4. **May the exam read the council's row in two steps?** Built, and **off until the owner's word stands in `settings.json`** (`owner on two steps`), because it changes how a result is read. The
   manager is for it, and puts it to him with the launch. "Two steps", below.

## What sits it

| What | Setting |
| --- | --- |
| `b` | B alone, read by our own reader. No search |
| `b-council` | The same with our council on top |
| `r4-river` | R4, which searches on the river in pots of two, and plays its file everywhere else. It needs no leaf tables |
| Today's best | R4, in the same seat on the same cards. A win is a win over R4 |
| The fixed file | R+, in the same seat too. The attackers are read against it, and **every limit counts against R+ as well** |
| Strong files | R4, our second stranger, the small stranger, and for `r4-river` B as well. Both seatings |
| Weak tables | The three kinds, new players every session. The seven old tables, reported |
| Attackers | fcpa6 100,000 deals, wide-T 22,000. They decide. No BR6 for any of the three |
| The exam's checks on itself | The four known bad files and `twin`, on R+ as always |
| Judging seeds, never used | 1,316,719 (test 1), 1,316,720 (test 2), 1,316,721 (attackers) |

**Each version has a switch of its own, and one left out changes nothing for the others.** The cards belong to the table, not to the version. So everybody who sits at a table sees the same cards,
whoever else sits the exam. A test holds this for every way to leave versions out.

**The safer council sits on B, if it is ready.** B's file is public, so anybody can practise against it. That is why the manager wants the version that "pays first" here, if it passes its three
bars, and not the one that can be fooled for 18. It wins a quarter to a third less at weak tables. If it doesn't pass, `b-council` says `no`, or the owner decides.

**Nothing of the outside program runs on the rented machine.** The job downloads the file and its card tables, checks both against pinned checksums, and our own reader plays them. The way
through its server isn't needed: our reader gave the server's answer 2.1 million times out of 2.1 million (`../../outside_bot/READER.md`), and is much faster.

**All in one run**, because the start and the exam's checks on itself are paid once. That is about 50 minutes, $1.30.

**The sizes.** The exam wants to know each question to 0.22 in each test. B plays less like our files than any file before: its result differs from R4's by 55 to 64 bb/100 a session, L4096's by 39 to 54.
At the usual sizes the error would be 0.27, and B alone would end at "not yet" in 95 of 100 exams. So B plays twice as many sessions, and 144,000 at the learned players. The council
keeps the sizes of its own exam (`../council/QUESTIONS.md`), or fewer in two steps. `r4-river` plays 2,000 sessions a strong file, 4,000 at each weak kind and 400 at the other seating. **These three are a guess**
until the lab says how far its results lie from R4's in one session. They are fixed before the launch.

**`settings.json`.** While something it needs is blank, no config is written.

| Line | What goes in | From |
| --- | --- | --- |
| `versions`, `b` | `yes` or `no` | The manager |
| `versions`, `b-council` | The council's options in one line, or `no` | The council's session |
| `versions`, `r4-river` | The search's options in one line, with `streets=river` in it, or `no` | The search session |
| `frozen pages`, `b-council` | The file that its freeze wrote, beside this one: the same options, the commit, its label, what a faker wins from it, and how | The council's session |
| `frozen pages`, `r4-river` | The same for the search: its options, the commit, its label, its speed, how the attackers read it | The search session |
| `owner on the file` | The owner's word on decision 1. Only if B plays | The owner |
| `no stored answer` | What B does where its file has no answer: `its own rule`, or our reader's option for a better one. The version is then "B with that" | The session that builds the better answer |
| `owner on memory` | The owner's word on decision 3. Only if the council plays | The owner |
| `owner on two steps` | The owner's word on decision 4. **It may stay blank**: then the council's row is read in one step, with more sessions | The owner |

**To swap a version**, change its line and its frozen page. One without the other is refused. The switches of the council that "pays first" (`pays`, `credit`, `shared`) are allowed already.

**Why the council's freeze isn't simply taken over from its own exam.** There it is frozen on R4 (`../../council/FROZEN.md`). On B one thing is different: where B has no stored answer it plays a
simple rule, and the council takes such a player for a weak one. On a small model that opened its gate against 94% of equally good players (`../../outside_bot/COUNCIL_ON_B.md`). The cure changes the
council's code, so it is a new version with a freeze of its own. The freeze must hold the reader's code too, and `prepare.py sources` checks that.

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
| Time and price of the council's tables at the lab's speed | 69 minutes, $1.75 | 32 minutes, $0.80 |
| Chance that B with the council passes | 0.77 | 0.97 |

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

| The truth, the attackers winning no more than from R+ | Adopted | Refused | Not yet | What stops it | What leaves it open |
| --- | --- | --- | --- | --- | --- |
| B alone, exactly as measured | **0.05** | 0.95 | 0.00 | a weak kind 0.95, wide-T 0.02 | nothing |
| B alone, over what the weak tables leave open | **0.34** | 0.66 | 0.00 | a weak kind 0.65, wide-T 0.02 | nothing |
| The same, and a better answer where nothing is stored brings 1 at every weak kind | **0.89** | 0.11 | 0.00 | a weak kind 0.10, wide-T 0.02 | nothing |
| B with the council, as measured on B at the weak kinds; read in one step | **0.77** | 0.02 | 0.21 | wide-T 0.02 | the other seating 0.20 |
| The same, but it loses nothing among strong files; read in one step | **0.77** | 0.02 | 0.21 | wide-T 0.02 | the other seating 0.21 |
| B with the safer council ("pays first"): two thirds of the gain; read in one step | **0.76** | 0.02 | 0.22 | wide-T 0.02 | the other seating 0.21, a weak kind 0.01 |
| The same, but it loses nothing among strong files; read in one step | **0.76** | 0.03 | 0.22 | wide-T 0.03 | the other seating 0.21, a weak kind 0.01 |
| B with the council, as measured on B at the weak kinds; **in two steps** | **0.97** | 0.03 | 0.00 | wide-T 0.03 | nothing |
| The same, but it loses nothing among strong files; **in two steps** | **0.98** | 0.02 | 0.00 | wide-T 0.02 | nothing |
| B with the safer council ("pays first"): two thirds of the gain; **in two steps** | **0.98** | 0.02 | 0.00 | wide-T 0.02 | nothing |
| The same, but it loses nothing among strong files; **in two steps** | **0.98** | 0.02 | 0.00 | wide-T 0.02 | nothing |

- **B alone stands or falls with the learned players** (below).
- **A better answer where nothing is stored is worth having first.** It is free. In the amateurs' hands with a missing answer B lost 3.0 bb/100 in all. How much of that a better answer brings back
  nobody knows. If it brings 1.0 at each weak kind, B alone passes in 9 of 10 exams.
- **With the council the weak kinds are no risk.** On B itself it wins 14.3 ± 0.9 more there (`../../outside_bot/COUNCIL_ON_B.md`; a check of that figure is still running). The safer council's two thirds of
  that are enough too. Among strong files nobody has measured either of them on B: the table takes what the first one does on R4.
- **Among strong files nothing is in doubt.** B's lead there, 1.41, is three times what a clear win takes (0.48).

### R4 with search on the river

On paper the search repairs 3.6 ± 0.4 bb/100 of a lab file among strong players. What it brings on R4 nobody has measured. The same sums, at the sizes above, if it loses nothing anywhere else:

| It truly wins more than R4 among strong files | Adopted | Refused | Not yet |
| --- | --- | --- | --- |
| +0 | 0.00 | 1.00 | 0.00 |
| +1 | 0.03 | 0.97 | 0.01 |
| +2 | 0.38 | 0.48 | 0.13 |
| +3 | 0.61 | 0.21 | 0.18 |
| +3.6 | 0.60 | 0.22 | 0.18 |

- **Its spread is a guess, and rather a wide one**: 52 in one session, what the exam's known bad thinker shows, which searches on every street. At 35 it would pass in 0.75 of exams at +2.
- **One refusal in six has nothing to do with the search.** wide-T already wins 5.3 more from R4 than from R+, and the limit counts from R+. Any version built on R4 starts with that.
- The attackers may win 5 more from it than from R4, and it still passes in 0.3 of exams. At 10 more it never does.

### The learned players: where B alone may be refused

The lab read B 1.45 ± 0.58 behind R4 there. The limit is 2, error included, and it counts against R+ too, which is 0.51 ahead of R4 at that table. **So a true 1.45 is refused in 95 of 100 exams**, whatever is
played: against R+ it is 1.96. About 1.2 behind R4 is the most that can pass. More sessions don't move the limit. They make a wrong "no" rarer. How often B alone is refused for this table:

| Sessions a test, by what B truly is behind R4 | -0.5 | -1.0 | -1.25 | -1.45 | -1.75 |
| --- | --- | --- | --- | --- | --- |
| 18,000 | 0.27 | 0.74 | 0.92 | 0.96 | 1.00 |
| 36,000 | 0.05 | 0.55 | 0.86 | 0.97 | 1.00 |
| 72,000 | 0.00 | 0.28 | 0.75 | 0.97 | 1.00 |
| 144,000 | 0.00 | 0.06 | 0.59 | 0.95 | 1.00 |
| 288,000 | 0.00 | 0.00 | 0.30 | 0.94 | 1.00 |

**So it plays 144,000 sessions there, written down now, before any run.** It costs about 5 cents more than 36,000. If B is truly 1.0 behind, it is refused wrongly in 6% of exams instead of 55%. Over
everything the lab leaves open, B alone passes with chance 0.34 instead of 0.19. **B with the council is never refused for this table** in the sums: it wins about 12 more there.

**What would the attackers have to show?** They haven't tried B. Its author's own attacker, another program, wins a lot from B's sister file. That can't be compared with ours. If fcpa6 or wide-T
really wins so much more from B than from R+, they let it through with this chance:

| fcpa6 wins so much more | +0 | +2 | +4 | +5 | +6 | +7 | +8 | +10 | +15 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| It lets B through | 1.00 | 1.00 | 0.91 | 0.80 | 0.60 | 0.38 | 0.20 | 0.03 | 0.00 |

| wide-T wins so much more | +0 | +5 | +10 | +15 | +20 | +30 |
| --- | --- | --- | --- | --- | --- | --- |
| It lets B through | 0.99 | 0.87 | 0.53 | 0.18 | 0.02 | 0.00 |

So fcpa6 must really win less than about 5 more from B than from R+, and wide-T less than about 8.
**fcpa6 can be had first, for $0.** It needs only R+'s play before the
flop, 28 MB. With that and our reader, 100,000 deals against B take about 40 minutes on a free machine. **I would do that before this is launched.** wide-T needs all of R+'s file, which is only on the owner's Mac and in our storage: on the exam's
machine both attackers alone would cost __ATTACKFIRST__.

## Does it fit, how long, what price

`c4a-highcpu-64`, Spot, $1.52 an hour, 128 GB. In memory: 30 GB of our files and 28 GB of B's, shared by all programs. BR6 on the bad files needs 25 GB, later.

The council's and the search's time a hand are the lab's, on a free container. A rented core was 1.6 times as fast in the first exam (`../council/QUESTIONS.md`).

| Step | Core hours | Minutes at the lab's speed | At the speed of the first exam |
| --- | --- | --- | --- |
| Start, build, 28 GB from the outside bot's page, the known reading, the attackers on R4 and R+ | | 15 | 15 |
| BR6 on R+ and two known bad files | | 30 | 30 |
| The known bad files at the tables | 7 | 7 | 4 |
| `b`: its tables | 10 | 10 | 6 |
| The attackers on B, for `b` and `b-council` together | 10 | 10 | 6 |
| `b-council`: its tables | 73 | 69 | 43 |
| `r4-river`: its tables, one second in 100 hands | 47 | 44 | 28 |
| The attackers on `r4-river` | not measured, 8 set aside | 8 | 5 |

| What sits it | At the lab's speed | At the speed of the first exam |
| --- | --- | --- |
| `b` and `b-council` | 2 h 21, $3.55 | 1 h 44, $2.65 |
| `b` and `r4-river` | 2 h 04, $3.15 | 1 h 34, $2.40 |
| `b-council` and `r4-river` | 3 h 03, $4.65 | 2 h 11, $3.30 |
| **All three** | **3 h 13, $4.90** | **2 h 17, $3.45** |
| All three, with decision 4 | 2 h 36, $3.95 | 1 h 54, $2.90 |

- **All three fit under $5 if a rented core is at least 1.1 times as fast as the lab's.** In the first exam it was 1.6 times as fast. The cap ends the work after about 3 hours, because the machine keeps
  a quarter of an hour to save and stop. At exactly the lab's speed the last tables would be missing. Then the page says "not yet", and the finished tables stay in the bucket.
- **Leaving out `b` alone saves only 10 minutes, 25 cents.** The attackers play B anyway, for the council. And `b` is what decision 4 needs. So I would keep it.
- **If something must go, let it be the council's sessions**, by decision 4: 37 minutes, 95 cents, and its own chance gets better. Without decision 4, and if the lab's speed turns out right, `r4-river` is the
  one to move to a run of its own: the start and the checks are then paid twice, about $1.30.

## Trade-offs

| Choice | What it may cost, in bb/100 | What catches it |
| --- | --- | --- |
| No BR6 on B | **Unknown**, so over the line of 2. In the trial only BR6 found the hole `cut` | fcpa6 and wide-T decide, by the exam's rule for another tree |
| The council's attackers have empty notes | Up to about 18 from five councils, about 4 from one, against somebody who has the file and knows the council. **Over the line of 2.** B's file is public, so anybody can have it | Nothing in the exam. Decision 3 |
| Fewer sessions for the council | Nothing in play. A good council is left open in 1 of 5 exams | The limits count the error. Decision 4 |
| No outside bot at the tables | Unknown, but every table leans towards R4 | Nothing here |
| B can't be trained further | Nothing now | It isn't the exam's question (`../../outside_bot/WHY_AND_WHAT_NOW.md`) |

**Coverage.** Three strong files with one menu that isn't B's, weak players of three kinds and seven old bots, two attackers with bets off the menu. No outside bot, nobody who knows
the council, no real people.

**For `r4-river`:** its sizes are a guess until its spread is known. Searching in pots of two only, and never before the river, leaves out what more search might bring: that is the search session's
choice, and it costs nothing against R4. 

## B as a stranger in other exams

It stays as it is for now: its own program, locked up, asked through its server. The first exam's settings name that way, and the next kits are built on it.

**What I would do:** let every later exam read B's file with our reader. It gives the same bot to the last digit, also where nothing is stored: 36,000 of 36,000 sessions came out the same. So old
figures would stay comparable. It saves the locked-up server and about 35 minutes ($0.90) an exam. Old settings keep the old way, so nothing past changes. It is a small change in `make_config.py`,
and it isn't made here.
