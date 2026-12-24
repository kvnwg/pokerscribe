# One full-size training of a bigger tree (cap $12): stopped by its free check

**Stop: nothing is trained now, and nothing was spent.** The free check was read on 24 December 2026. It had to show that this tree wins more from weak players, because that is all it could be
adopted for. It showed the opposite: 2.44 ± 0.13 bb/100 behind today's tree over ten weaker tables. By the rules written before, that ends this plan as it stands.

**But the check was too short to see that gain, a mistake in how its length was fixed.** On the same tables it also says that limps alone lose, and at full size we know that they win (+4.2). Limps start to pay in
the lab at about 256 million iterations (#297, a preliminary reading). The check had 83 million. A look afterwards fits that: against today's file with as much training a situation, this tree is ahead at all
ten tables (+6.69 ± 0.14). That question was chosen after the result, so it decides nothing. So the tree isn't shown to be bad. It isn't shown to be good either, and $12 needs more than that.

**The files for the right test are already being made, for $0:** #302 trains this tree, Route L's and today's to 256 million. "What could settle it" below says how to use them. Everything else
is ready: the job, the config, the launch steps.

*The rest of this page is the plan as it was prepared, with the free check's figures filled in.* Draft of 24 December 2026. Step 4.3 of the audit's plan. The job adopts nothing: the new exam
decides, in a job of its own. The sums and the reasons are in `DETAILS.md`. An independent review read this plan (#354, `REVIEW.md`). Its findings and its re-check are answered at the end.

**What the money buys: more wins against weaker players.** Not strength against strong ones. Among strong files the new file should be about level with R4, today's
best. Against the outside bot, the strongest real opponent we have, it is probably about 1 bb/100 behind R4 (1.06 ± 0.41, estimated). If the exam adopts it, it
replaces R4 as the base all the same. **The chance of that is about 0.5 to 0.8** (a judgement, "The chances" below).

**If the outside bot's file becomes our base first, this run isn't started.** Head to head it is 1.41 ± 0.15 ahead of R4, and the exam allows only 0.75 behind today's best among strong files. So a file
level with R4 would most likely be refused after it. This file would then only be good for the lab's questions at full size: a limping opponent for the exam, and a file of our own that can be trained further. `LAUNCH.md` has the rule.

**What is trained.** `six-mwi`, the tree the lab picked (`../tree_choice/RESULTS.md`): today's tree, plus limps from every seat, a
pot-size raise in pots of three or more, and raises that grow with the limpers. 200 card groups, one seed, from nothing.

**The file to beat is R4**, adopted on 24 December: today's tree, 4.1 billion iterations. That day's first real exam (`../exam/first/RESULTS.md`)
refused L4096, Route L's file: today's tree plus the limps.

| bb/100 over R+ | R4 | L4096 |
| --- | --- | --- |
| Strong files | +1.11 ± 0.11 | +0.85 ± 0.13 |
| Weak tables | +0.75 ± 0.11 | **+4.09 ± 0.15** |
| What fcpa6 wins more (at most 10, error included) | -2.58 ± 2.50 | **+8.04 ± 1.51: refused** |

On the same cards L4096 is 0.25 ± 0.12 behind R4 among strong files and 3.33 ± 0.15 ahead at the weak tables. So limps win a lot from weaker players at
full size, and they give an attacker too much. **B0, our old rule engine, still beats weak players better than both:** R4 is 6.3 ± 0.8 behind it at the weak tables, L4096 3.1 ± 0.8.
This file should also be behind it, by about 3 to 5 (estimated).

**Why this tree.** It has Route L's limps and two raises that Route L's tree hasn't. In the lab, fcpa6 won 6.4 ± 1.1 more from Route L's tree than from today's,
and nothing more from this one (0.0 ± 1.1). The first half of that has now come true at full size. The free check measured both again, and they repeat: fcpa6 won
6.75 ± 1.10 less from this tree than from Route L's, and 2.91 ± 1.11 less than from today's.

## Train it, or train nothing

1. **Train it** if the free check finds nothing to stop for. One new reason to stop: fcpa6 doesn't win less from this tree than from Route L's again, by 2 errors.
2. **Otherwise nothing is trained.** Where a rule says "ask the owner", the owner is asked before anything else.

**The answer: nothing is trained now.** Two rules say stop, and one says ask the owner (`free_check/README.md`, "Results"):

| What the rule asks | What came out |
| --- | --- |
| Not behind today's tree by 3 errors at any of ten weaker tables, nor by 2 over all ten | Behind by 3 errors at five of them, and 2.44 ± 0.13 over the ten. **Stop** |
| Ahead of today's by 2 errors over the ten, and over the exam's three weak kinds | 1.69 ± 0.22 behind at the three. **Stop** |
| Not more than 2 behind against bets off its menu | 29.6 ± 1.0 behind against five bots that always raise the pot. **Ask the owner** |
| Everything else: strangers, fcpa6, the price of the two raises, search, the discounts, the chances | Nothing to stop for |

## What could settle it, for $0

#302 trains today's tree, Route L's and this one to 256 million iterations each. That gives today's tree and Route L's as much training a situation as R4 and L4096 had, and this tree
half of what the paid run would. Its own tables have an error of about 0.8, too coarse for this. This check's program, on those three files, has about 0.13, and takes about 75 minutes
on that machine (`free_check/AT_256M.md` has the commands). **The rules, in force since 24 December, 11:51 UTC, by the manager's word. Point 4 is the owner's:**

1. **The known answer first.** Route L's file has to be ahead of today's by 2 errors, over the ten tables and over the exam's three weak kinds, as at full size. If it isn't, that lab can't answer
   either, and this run stays stopped.
2. **Then this tree, by the same rule that stopped it now:** ahead of today's by 2 errors, over the ten and over the three. And `LAUNCH.md`'s two conditions on #302 hold: it doesn't lose Route L's
   strength there, and the hole is still closed.
3. **The five bots that always raise the pot, again.** If it is still more than 2 behind, the owner decides with that figure in view.
4. If all of that passes, the plan goes to the owner again, with new first lines. Any other outcome: this tree isn't trained.

Seen before these rules were written: a line in #302's log with three of the seven tables of Route L's file at 256 million (+3.75 ± 0.94, +2.26 ± 1.61, -3.64 ± 2.39 against today's). Nothing of this
tree at that length. The look afterwards was opened after them, and changed none of them.

**Training L4096 further is out.** From 64 to 256 million iterations, two doublings, what fcpa6 wins extra from Route L's tree fell by 1.17 ± 0.32 and still
stood at +6.42 (#297, four trainings, preliminary). It would need about 2 for each doubling. The new trainer is out too: its repair read "don't build" (#345).

**Three free results come first,** all expected today: this tree at three times the free check's length (#302, whose page says not to pay for a
training before it), whether training past 3 rounds a situation still pays (branch claude/trainer-length), and the outside bot's own file as a base (branch claude/outside-base-1).

## The chances: what $9.70 buys

4,000 made-up exams each, through the exam's own reader (`chances.py`). The guesses start from L4096's figures, add what training gives and what the lab says about the
two raises:

| The truth | Against R4: strong files, weak tables | fcpa6 | Adopted | Wins the strong question | Wins the weak one | What stops it |
| --- | --- | --- | --- | --- | --- | --- |
| 1. As in the lab | +0.1, +1.8 | +1.6 | **1.00** | 0.00 | 1.00 | nothing |
| 2. Half of the gains, all of the loss | -0.1, +1.6 | +4.8 | **0.90** | 0.00 | 1.00 | fcpa6 0.09, strangers 0.01 |
| 3. The two raises do nothing at full size | +0.1, +3.7 | +8.0 | **0.25** | 0.00 | 1.00 | fcpa6 0.75 |
| 1. With the free check's figures for the two raises | +0.1, +3.0 | +1.3 | **1.00** | 0.00 | 1.00 | nothing |
| 2. With the free check's figures for the two raises | -0.1, +2.9 | +4.7 | **0.92** | 0.00 | 1.00 | fcpa6 0.06, strangers 0.01 |

**The last two rows don't overrule the stop.** They take the gain from limps as measured at full size, and only the raises' share from the check.

These cases leave out one thing. **The two raises may cost strength among strong files.** The audit's lab read 1.0 ± 0.3 less for this tree than for Route L's there
(one training each, files of one kind, which has misled before). At full size nobody knows. The free check read it among strangers: **no cost seen**, this tree is
0.28 ± 0.16 ahead of Route L's there.

| Adopted, if the two raises cost this much among strong files | 0 | 0.2 | 0.3 | 0.4 | 0.5 | 0.75 |
| --- | --- | --- | --- | --- | --- | --- |
| 1. As in the lab | 1.00 | 0.98 | 0.92 | 0.75 | 0.48 | 0.03 |
| 2. Half of the gains, all of the loss | 0.90 | 0.72 | 0.51 | 0.27 | 0.09 | 0.00 |

**So 0.5 to 0.8, not 1.00.** The cases say nothing about how likely each is. None of them holds the error of L4096's own fcpa6 reading (± 1.51), the luck of one
training, or the cost above. Two things can stop the file: fcpa6, and falling behind among strangers. To win the strong question it would have to be about 0.6 ahead
of R4, and nothing we know promises that.

## The run

- **Length: 5 hours**, with files saved at 37.5, 75, 150 and 300 minutes. That is about 1.8 times L4096's training for each situation. The last hour buys
  0.04 to 0.10 bb/100 a dollar (the project's line is 0.025). A sixth hour would pass too, but leaves no room for a Spot stop under the cap. The job
  measures the speed for 20 minutes, then fixes the four points. A speed under 54% of the planned stops it, for about $1.20.
- **Discounts** (early rounds count less) end at 2.2 billion iterations, 27% of the training, as R+'s did. R4's ended at 7%. With 200 card groups, 27% instead of 7% gave
  +0.27 ± 0.06 against a stranger, and no attacker saw a price (#345: another trainer, one training of each, card luck only). That is a sensible default, not a proven gain. The fallback is 10%, 800 million, if the free
  check says that 8% is ahead. It says the opposite: 27% is ahead by 1.04 ± 0.15. Both configs are tested, and the job was practised with both.
- **What that does to the four files:** the discounts cover all of the first two trainings, 54% of the third and 27% of the last. In #345 a training wholly inside the discounts was as
  good against the stranger as one with 27% (+0.25 and +0.27). Beside a relative like R4 the first two may look up to 0.3 better than they are (+0.77 and +0.48 there). So the curve can
  look flat too early. It is no proof that more hours don't pay, nor that they do.
- **Machine:** c4a-highcpu-64, Spot, 520 GB of disk, $1.56 an hour. The training takes about 100 of its 134.8 GB. It is 64 of the project's 72 cores,
  so nothing else over 8 can run.
- **Cap $12:** 7.7 hours. The machine deletes itself at the end, or 30 minutes before the cap, so that the last files and a checkpoint still reach the bucket. A
  Spot stop costs at most $1.80. After one at its worst the longest file is still made (about minute 420 of 432, estimated), but the matches against R4 may be cut off.
- **If only the third file exists** (after two Spot stops), it doesn't sit the exam. The training is finished first, from its checkpoint, with a new small cap from the owner.
  That works with these discounts too: they end after about 81 minutes, long before the third file, and going on gives the same training as never stopping.
- **Search on this file (phase 6)** is possible: 304 GB of tables for pots of two, about $20 to build. In the free check the searcher ran on the lab's file without one illegal move.

**How it is judged.** By the new exam: strong players with three strangers among them, three kinds of weaker players, fcpa6 and wide-T. R4 is today's best there, R+
the fixed file. BR6 can't be compared across trees. This job itself only plays its four files against R4, both ways round, 1 million deals. Both sort
cards the same way, so a gain there isn't called strength.

## The four safeguards

**1. Trade-offs.**

| Choice | Possible cost, bb/100 | Who would see it |
| --- | --- | --- |
| 5 hours, not 10 | 0.15 to 0.35 (estimate) | The curve of the four files |
| The two extra raises on top of Route L's tree | Among strong files 1.0 ± 0.3 in the audit's lab, among strangers none seen (+0.28 ± 0.16, question 7). At the weak tables about 1.9 (lab, scaled to full size) | The lab, then the exam |
| The attacker that decides raises only one size, the pot, and this tree was given just that raise. With half-pot and two-pot raises (`off6`) an attacker wins 2.52 ± 0.61 more from this tree than from today's in flops of three or more, and 5.31 ± 0.30 in limped pots of three or more (#302) | A hole that is only partly closed | Nobody in the exam: wide-T has more sizes but gets there in 0.8% of its hands. `off6` attacks the finished file, reported only (`LAUNCH.md`, step 7) |
| The discounts' end, 27% and not 10% | None seen (#345). In the lab 27% is ahead of 8% by 1.04 ± 0.15 (question 6) | The lab, then the exam |
| MWI, not MW (MW is a quarter bigger) | 1.65 ± 0.34 at the ten weaker tables, against a gain of 0.50 ± 0.08 among strangers, which decided by the rule | The lab, done |
| The tree was picked with the new trainer. Today's may need more time before the bigger tree pays. The full run gives 0.7 times R4's training a situation | For the limps about 0.25 among strong files (L4096, above). In the lab, among strangers: 1.97 ± 0.15 behind today's file of the same time, 2.29 ± 0.16 ahead of the one with as much training a situation | The lab, then the exam |
| Limped pots forget who limped in which order | Inside the lab's comparison: both lab trees with limps merge those pots, and MWI still came out ahead. Its share alone wasn't measured | The exam's weaker tables |
| No small re-raises before the flop: wide-T wins about 80 less from trees that have them, but those lost 2 to 25 at loose tables | Known, chosen against | wide-T |
| One training seed | About 0.1 among strangers (four lab seeds of each tree), 1 to 4 at one weaker table (`../tree_choice/PLAN.md`) | Nobody: the exam sees the file, not the luck |
| 200 card groups, as R+ and R4 | For the limps the gain and the harm both hold there: measured, above. For the two extra raises it is still a guess | The exam |

An unknown cost counts as over the line of 2. The owner approved choosing a better tree and training it once at full size, within $30 for
the whole step (audit, decision 2). Two things are newer than that and go to the owner with the launch: **the change of trainer, and no small
re-raises.** The record also doesn't name the merged limped pots or the 200 groups. The manager's word is that they were known.

**2. The free check:** `free_check/README.md`, on files made by today's trainer. **RESULT: stop** (the first lines).

**3. Coverage:** nobody in the job's own matches bets much off this tree. The exam's weaker players and both attackers do. Strong
real people and search on this file are tested by nothing yet. The table is in `DETAILS.md`.

**4. The independent review** was done on 24 December, before the launch, by a session that saw only the plan and the code.

| Its finding | The answer |
| --- | --- |
| 1. The two raises may cost strength among strong files, and no rule could stop for it | The rule is in `free_check/README.md` and `read.py`, written before that result was opened. The cost is in "The chances" |
| 2. Three free results weren't cited | Cited above. The manager waits for them. Training L4096 further is out |
| 3. Say more plainly what the money buys | The first lines, and 0.5 to 0.8 |
| 4. The attacker that decides has one raise size | A trade-off above, and `off6` on the finished file |
| 5. A Spot stop between a file and its line made the job fail after all its training | Fixed: such a file counts, its cost is "unknown", and a test kills the job at that moment. `tools/cloud` stays as it is: `LAUNCH.md` says what to look at after an hour and after a "failed" |
| 6. What if only the third file exists? | "The run" above. The margin is 30 minutes now, not 15 |
| 7. The weak tables' price was one row of six | 1.9 now, not 1.1: the average of the six (4.0 against 9.4), scaled to what limps gave at full size |
| 8. The curve looks too steep, and "as much training as R4" was wrong | The discounts changed since: "The run" above. The free check's page says 0.7 times now |
| Re-check: the machine could delete itself before the small result files are out | `FINAL_UPLOAD_SECONDS=1800`. It can cost up to $1.17 more, at the very worst (`DETAILS.md`) |
| Re-check: six results that ought to stop the run and wouldn't, and "ask from 0.1 behind", not 0.3 | All in `free_check/`, each with a test, before any result was opened. The figures for #302 and the outside bot are in `LAUNCH.md` |
| Re-check: say how the third file's run goes on | `LAUNCH.md`, "Going on after the cap" |

Seeds 1,317,201 to 1,317,260 (`docs/research/seeds.json`, "audit-big-tree"): training 1,317,230, matches 1,317,231 to 1,317,238.
