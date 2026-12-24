# The outside bot's file as a version: is it better than R4?

**The question.** The outside bot's file B beat R4 by 1.41 ± 0.15 bb/100 in the paid match. Is it today's best from now on: alone, or with our council on top? **Not launched.** Missing are
the owner's words and the settings below. After that the launch takes minutes (`LAUNCH.md`).

**The short answer before any money**, if the two attackers win no more from B than from R+:

| | Passes with chance | What stops it |
| --- | --- | --- |
| B alone | about 1 in 3 | The players learned from recorded hands: B is 1.45 ± 0.58 behind R4 there |
| B with the council | about 3 in 4 | Mostly nothing. In 1 of 5 exams the answer stays open, because the council plays too few sessions |

What the attackers win from B nobody knows yet, and it decides everything ("The chances").

## Needs a decision (the owner)

1. **May B be our base at all?** He is being asked. Until his word stands in `settings.json`, the config refuses to run.
2. **Launch it, with a cap of $5?** Expected: __USD__.
3. **Is it enough that the attackers never see the council itself?** The same question as in `../council/PLAN.md`, decision 1. With empty notes they meet B alone. Here that has a good
   side: it is just what we want to know about B. The bad side is worse here than on R4: B's file is public, so anybody can have it and practise against it.
4. **May the exam read the council in two steps?** Not built, because it changes how a result is read. B against R4 is measured well by B's many cheap sessions. So the council's row would only have to
   measure what the council adds to B, on the same cards. Then it passes with chance 0.98 instead of 0.76, with a third of its sessions among strong files. No limit changes. *My advice: yes,
   before the launch.* It costs $0 and makes the run cheaper.

## What sits it

| What | Setting |
| --- | --- |
| Version 1 | `b`: B alone, read by our own reader. No search |
| Version 2 | `b-council`: the same with our council on top. Which council stands in one line of `settings.json`. "none" there leaves the seat empty |
| Today's best | R4, in the same seat on the same cards. A win is a win over R4 |
| The fixed file | R+, in the same seat too. The attackers are read against it, and **every limit counts against R+ as well** |
| Strong files | R4, our second stranger, the small stranger. Both seatings. Not B: nobody is a stranger to themselves |
| Weak tables | The three kinds, new players every session. The seven old tables, reported |
| Attackers | fcpa6 100,000 deals, wide-T 22,000. They decide. No BR6: it trains only inside our own tree |
| The exam's checks on itself | The four known bad files and `twin`, on R+ as always |
| Judging seeds, never used | 1,316,719 (test 1), 1,316,720 (test 2), 1,316,721 (attackers) |

**Nothing of the outside program runs on the rented machine.** The job downloads the file and its card tables, checks both against pinned checksums, and our own reader plays them. The way
through its server isn't needed: our reader gave the server's answer 2.1 million times out of 2.1 million (`../../outside_bot/READER.md`), and is much faster.

**Both in one run**, because the start, the checks and the tables of R4 and R+ are paid once.

**The sizes.** The exam wants to know each question to 0.22 in each test. B plays less like our files than any file before: its result differs from R4's by 55 to 64 bb/100 a session, L4096's by 39 to 54.
At the usual sizes the error would be 0.27, and B alone would end at "not yet" in 95 of 100 exams. So B plays twice as many sessions, and 144,000 at the learned players. The council
keeps the sizes of its own exam (`../council/QUESTIONS.md`).

**`settings.json`, five lines.** While one is blank, no config is written.

| Line | What goes in | From |
| --- | --- | --- |
| `owner on the file` | The owner's word on decision 1 | The owner |
| `no stored answer` | What B does where its file has no answer: `its own rule`, or our reader's option for a better one. The version is then "B with that" | The session that builds the better answer |
| `council` | The council's options, in one line, or `none` | The council's session |
| `frozen page` | The file that its freeze wrote, beside this one: the same options, the commit, its label, what a faker wins from it, and how | The council's session |
| `owner on memory` | The owner's word on decision 3 | The owner |

**To swap the council**, change `council` and `frozen page`. One without the other is refused. The switches of the version that "pays first" (`pays`, `credit`, `shared`) are allowed already.

**Why the council's freeze isn't simply taken over from its own exam.** There it is frozen on R4 (`../../council/FROZEN.md`). On B one thing is different: where B has no stored answer it plays a
simple rule, and the council takes such a player for a weak one. On a small model that opened its gate against 94% of equally good players (`../../outside_bot/COUNCIL_ON_B.md`). The cure changes the
council's code, so it is a new version with a freeze of its own. The freeze must hold the reader's code too, and `prepare.py sources` checks that.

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
| **B alone** | The bot is B alone, and new files are compared with it |
| **Only B with the council** | The bot is B with the council, and never B alone, because that one failed. New files go on being compared with R4 |
| **Both** | The bot is B with the council. New files are compared with B alone, file against file |
| **Neither** | R4 stays today's best. B stays a stranger in other versions' exams. No second try with other settings on these seeds |

"Not yet" for one of them is no answer, and nothing is switched before both have one. If a check of the exam on itself failed, there is no answer about anybody, and the owner hears it first.
`prepare.py result` prints all this.

**Beside every verdict stands what the exam can't see**, printed by the page itself: no bot of somebody else sat here, somebody who fakes weakness didn't either, and "passed the attackers" is a
sentence about B and not about the council.

## The chances

4,000 made-up exams each, through the exam's own reader with this exam's real config and sizes (`chances.py`).

| The truth, the attackers winning no more than from R+ | Adopted | Refused | Not yet | What stops it | What leaves it open |
| --- | --- | --- | --- | --- | --- |
| B alone, exactly as measured | **0.05** | 0.95 | 0.00 | a weak kind 0.95, wide-T 0.02 | nothing |
| B alone, over what the weak tables leave open | **0.34** | 0.66 | 0.00 | a weak kind 0.65, wide-T 0.02 | nothing |
| The same, and a better answer where nothing is stored brings 1 at every weak kind | **0.89** | 0.11 | 0.00 | a weak kind 0.10, wide-T 0.02 | nothing |
| With the council, which adds what it adds to R4 | **0.76** | 0.02 | 0.22 | wide-T 0.02 | the other seating 0.21 |
| With the council, half of its gain at the weak tables | **0.76** | 0.02 | 0.22 | wide-T 0.02 | the other seating 0.20, a weak kind 0.03 |

- **B alone stands or falls with the learned players** (below).
- **A better answer where nothing is stored is worth having first.** It is free. In the amateurs' hands with a missing answer B lost 3.0 bb/100 in all. How much of that a better answer brings back
  nobody knows. If it brings 1.0 at each weak kind, B alone passes in 9 of 10 exams.
- **With the council the weak kinds are no risk**: it wins 14 to 18 more there. What stays open is the other seating (one strong file among five of it), in 1 exam of 5. Decision 4 cures that.
- **Among strong files nothing is in doubt.** B's lead there, 1.41, is three times what a clear win takes (0.48).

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
everything the lab leaves open, B alone passes with chance 0.34 instead of 0.19. **B with the council is never refused for this table** in the sums: it wins about 14 more there.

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

__TIMETABLE__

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

## B as a stranger in other exams

It stays as it is for now: its own program, locked up, asked through its server. The first exam's settings name that way, and the next kits are built on it.

**What I would do:** let every later exam read B's file with our reader. It gives the same bot to the last digit, also where nothing is stored: 36,000 of 36,000 sessions came out the same. So old
figures would stay comparable. It saves the locked-up server and about 35 minutes ($0.90) an exam. Old settings keep the old way, so nothing past changes. It is a small change in `make_config.py`,
and it isn't made here.
