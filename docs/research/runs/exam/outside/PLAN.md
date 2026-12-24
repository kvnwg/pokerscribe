# The outside bot's file as a version: is it better than R4?

**The question.** The outside bot's file B beat R4 by 1.41 ± 0.15 bb/100 in the paid match. Is it today's best from now on: alone, or with our council on top? **Not launched. The
owner hasn't been asked yet.** Two things are missing: the settings (`settings.json`, below) and the owner's word on the decisions below. After that the launch takes
minutes (`LAUNCH.md`).

**The short answer before any money:** B alone would very probably be refused, about 4 times in 5, for one reason: the players learned from recorded hands. With the council on top it would
probably pass, about 9 times in 10, **if** the two attackers win little more from B than from R+. Nobody knows that yet, and it decides everything ("The chances").

## Needs a decision (the owner)

1. **Launch it, with a cap of $5?** Expected: __USD__.
2. **Is it enough that the attackers never see the council itself?** The same question as in `../council/PLAN.md`, decision 1. With empty notes they meet B alone. Here that has a good
   side: it is just what we want to know about B.
3. **After a yes, what is "today's best"?** *My advice:* if B alone passes, new files are compared with B alone. If only B with the council passes, that is the bot, but new files go on being
   compared with R4, because B alone failed a limit. `prepare.py result` prints this.

## What sits it

| What | Setting |
| --- | --- |
| Version 1 | `b`: B alone, read by our own reader. No search |
| Version 2 | `b-council`: the same with our council on top, *with memory*, a hedge of 0.3 |
| Today's best | R4, in the same seat on the same cards. A win is a win over R4 |
| The fixed file | R+, in the same seat too. The attackers are read against it, and **every limit counts against R+ as well** |
| Strong files | R4, our second stranger, the small stranger. Both seatings. Not B: nobody is a stranger to themselves |
| Weak tables | The three kinds, new players every session. The seven old tables, reported |
| Attackers | fcpa6 100,000 deals, wide-T 22,000. They decide. No BR6: it trains only inside our own tree |
| The exam's checks on itself | The four known bad files and `twin`, on R+ as always |
| Judging seeds, never used | 1,316,719 (test 1), 1,316,720 (test 2), 1,316,721 (attackers) |

**Nothing of the outside program runs on the rented machine.** The job downloads the file and its card tables, checks both against pinned checksums, and our own reader plays them. The way
through its server isn't needed: our reader gives the same answers and is much faster.

**Both in one run**, because the start, the checks and the tables of R4 and R+ are paid once. The council plays fewer sessions, as in its own exam (`../council/QUESTIONS.md`).

**The settings that are still blank**, and who fills them:

| In `settings.json` | What goes in | From |
| --- | --- | --- |
| `no stored answer` | What B does where its file has no answer: `its own rule`, or our reader's option for a better one. The version is then "B with that" | The reader's session |
| `council` | Its options, the commit that froze them, the figure about fakers, the owner's word (decision 2) | The council's session |

While one is blank, no config is written.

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

| The page says | In plain words | What happens |
| --- | --- | --- |
| adopt, for `b` or `b-council` | It clearly beats R4, twice on fresh cards, and breaks no limit against R4 or R+ | Decision 3. The owner says yes before anything is switched |
| don't adopt | **Refused**: it breaks a limit. Or **not shown**: no clear win | R4 stays. No second try with other settings on these seeds |
| not yet | Something is missing, or a figure is too loose to say | No answer. Nothing is switched before both have one |
| (the exam itself is at fault) | A check of the exam on itself failed | No answer about anybody. The owner hears it first |

**Beside every verdict stands what the exam can't see**, printed by the page itself: no bot of somebody else sat here, somebody who fakes weakness didn't either, and "passed the attackers" is a
sentence about B and not about the council.

## The chances

4,000 made-up exams each, through the exam's own reader with this exam's real config and sizes (`chances.py`).

__CHANCES__

- **B alone stands or falls with the learned players.** There it is 1.45 ± 0.58 behind R4, and R4 is 0.51 behind R+. The limit of 2, error included, counts against both. So B is
  about 1.96 behind R+, and at most about 1.6 would pass.
- **A better answer where nothing is stored is worth having first.** It is free. In the amateurs' hands with a missing answer B lost 3.0 bb/100 in all. How much of that a better answer brings back
  nobody knows.
- **Among strong files nothing is in doubt.** B's lead there is six times what the exam needs.

**What would the attackers have to show?** They haven't tried B. Its author's own attacker, another program, wins a lot from B's sister file. That can't be compared with ours. If fcpa6 or wide-T
really wins so much more from B than from R+, they let it through with this chance:

__ATTACKERS__

So fcpa6 must really win less than about 5 more from B than from R+, and wide-T less than about 8. Both need R+'s file, which is only on the rented machine and the owner's Mac.
**Cheaper first step:** on the exam's machine the attackers alone, on B and R+, would cost __ATTACKFIRST__. If they win too much, the rest isn't worth playing.

## Does it fit, how long, what price

`c4a-highcpu-64`, Spot, $1.52 an hour, 128 GB. In memory: 30 GB of our files and 28 GB of B's, shared by all programs. BR6 on the bad files needs 25 GB, later.

__TIMETABLE__

## Trade-offs

| Choice | What it may cost, in bb/100 | What catches it |
| --- | --- | --- |
| No BR6 on B | **Unknown**, so over the line of 2. In the trial only BR6 found the hole `cut` | fcpa6 and wide-T decide, by the exam's rule for another tree |
| The council's attackers have empty notes | Up to about 18, against somebody who knows the council. **Over the line of 2** | Nothing in the exam. Decision 2 |
| Fewer sessions for the council | Nothing in play. A good council is left open a little more often | The limits count the error |
| No outside bot at the tables | Unknown, but every table leans towards R4 | Nothing here |
| B can't be trained further | Nothing now | It isn't the exam's question (`../../outside_bot/WHY_AND_WHAT_NOW.md`) |

**Coverage.** Three strong files with one menu that isn't B's, weak players of three kinds and seven old bots, two attackers with bets off the menu. No outside bot, nobody who knows
the council, no real people.

## B as a stranger in other exams

It stays as it is for now: its own program, locked up, asked through its server. Past exams' settings name that way, and the next exam's kit is built on it. **What I would do:** once our reader has
repeated #346's match, let every later exam read B's file with it. That saves the locked-up servers and about 35 minutes ($0.90) an exam. It gives the same bot, but other random draws
where nothing is stored, so no old figure would repeat to the last digit. Old configs keep the old way.
