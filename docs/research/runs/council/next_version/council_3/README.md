# council-3: the council with two files, on the real files, one rented machine

**A plan, written on 25 December 2026 and changed the same evening, after the manager's decisions (the last at 20:01 UTC) and the lab's own changes (19:20 UTC). No figure of the two files existed yet. Nothing is launched, nothing is adopted, $0 so far. The kit isn't built:** it waits for the code of the two files (`../../two_files/PLAN.md` on `claude/better-reading-1`) and for the lab's word. What hangs on the lab stands on one page, `lab.json`, and `prepare.py lab` says what is missing there.

**Like you're five.** Our player has two brains: a careful one, and a greedy one that practised with bad players. A referee lets the greedy one out only against people who are surely not like us and have already given money away. This job first lets the cleverest cheat we have practise against the greedy brain alone. Then it works out how much bad players must have given away before that brain may come out, so that a cheat who knows everything about us wins no more than he could from today's bot. Then it looks, with the full-size brains, what the pair wins. Only then we pay for an exam, and only one.

**The question.** Is the lab's winner, on the full-size files, as safe as today's bot, and would the exam see that it is better than today's bot?

| | What it is | Its price |
| --- | --- | --- |
| **V0** | Today's best bot: `big-tree` with today's council. **The yardstick, for the money and for the safety** | 0.06, as frozen |
| **T** | Today's rule, and the second file FILE2 | P and c, both worked out in the job |
| **V** | The rule of V2, and FILE2 | P and c |
| V2 | The next council on `big-tree` alone. It isn't a candidate: in the exam's own seating it is 4.4 ± 1.3 behind V0 at the amateurs | Only beside V, in step 2 |

FILE2 is a full-size file of the same tree and the same card tables as `big-tree`. It practised with weak players. It is trained first, by a job of its own (`../../../trainer_hands/second_file_full/`, on `claude/many-cores-1`).

**One form plays, or both.** Both only if both have passed the lab **and want the same FILE2** (the same share of weak players in practice), because only one is trained. Both cost about 30 minutes and $0.77 more. My advice is to pay that if it comes so: the training costs $4, and a second candidate on it costs a fifth of that.

## What is decided (the manager, 18:59, 19:10, 19:28 and 20:01 UTC)

1. **FILE2 practises with G and R, or with T and D, never with all four.** The lab's second reading picks, on honest tables only. With G and R it is honest at `learned`, the folk and `gut`; with T and D at `formula`, `amateur` and `gut`. The job counts honest tables, and refuses any other pair.
2. **BR6 against FILE2 is this job's first step. This replaced the old decision 2,** which had BR6 come with the training, before this job. It doesn't fit under the training's $5, and it may ask for a higher c than the three other attackers. It costs 35 minutes and $0.90 here. **The whole job is now 135 minutes and $3.47, the cap is $5.** The words "br6: later" and "dearer" are gone from the page.
3. **council-2 doesn't run.** This is the only council job, and the two river steps ride along here (6 minutes).
4. **As safe as today's bot, not safer** (20:01 UTC, before any figure). The old bar was +5 bb/100 for somebody who knows everything about us and plans a whole session. Today's bot stands at +10.9 by that measure (+5.7 in the middle). So a new form had to be twice as safe as the bot it is compared with, and that starved FILE2 of hands: it played only 4 to 31% of them in V and 6 to 48% in T (review 2, `../../planner/TWO_FILES_REVIEW.md` on `claude/outside-base-1`). Now today's bot is the bar, by the same program and on the same deals. The floors for P, 0.12 and 0.20, are gone.

**What the new bar costs:** strikes at five open V0 on the real file, **about 4 minutes and $0.10.** On the lab file one session takes 45, 38 and 61 seconds on 4 cores (`fcpa6`, `trap6`, `off6`), so all 16 sessions take 2.4 minutes on 64 cores. The rest is acting weak against V0, and room for a file ten times as big.

**What dropping V2 saves.** It would have played in every step. If the lab's winner is T, V2 is out of all of them: **17 minutes and $0.44 less.** If it is V, V2 stays in step 2 alone, to show what the same council costs without FILE2: 15 minutes and $0.38 less.

## What the lab says goes onto one page

`lab.json`. While one of these is empty or doesn't fit, nothing can be launched, and `prepare.py lab` names it.

| Field | What it holds | What is refused |
| --- | --- | --- |
| `passed` | "yes" once the second reading's rule held | Everything else |
| `form` | "T", "V" or "T and V" | S: it is a figure in the lab and no candidate |
| `next council` | V2's words, for V | Words that the engine doesn't know |
| `practised with`, `p` | "GR" or "TD", and how often a weak player sat there | Every other pair, and all four |
| `lab's c`, `lab's P` | The lab's prices. **They only stand beside ours:** the job works out both anew on the full-size files. With both forms the higher one of each | Not a price, or above 0.15 and 0.50 |
| `file` | FILE2's name, run, size and checksum | A size far from `big-tree`'s 16.5 GB (the same tree and cards give the same size, whatever it practised with: seen on four lab files), or a checksum that isn't whole |
| `attackers` | What `fcpa6`, `off6` and `trap6` win more a hand from five FILE2 than from five `big-tree`, bb/100 with the error. The training's own `result` prints it, from 300,000 deals each | One of the three missing, or a figure without its error |

## The steps

| Step | What is played | Minutes | Limit | Price |
| --- | --- | --- | --- | --- |
| The machine | Start, three files (16.5, 16.5 and 5.9 GB), the build. The outside bot's file comes down beside the steps | 15 | | $0.39 |
| 0. `br6` | BR6 learns to beat five FILE2 in their own tree, as `after-1` played it against `big-tree` (5.05 billion rounds, the machine alone). Then its answer sits down at five councils that never open: **what is it booked?** | 35 | 45 | $0.90 |
| 1. `plain` | The known readings. What `fcpa6`, `off6` and `trap6` are booked at five FILE2 and at five `big-tree`, 600 sessions each. It says what FILE2 alone gives away | 3 | 8 | $0.08 |
| 2. `price` | 16 sessions of acting weak. Strikes at five open councils that play on FILE2, with all three attackers, **counted by the hand that is charged. The same strikes at five open V0, on the same deals: that is the bar.** The payers, 600 sessions a way, among councils that never open. One FILE2 alone with weak players and an attacker. **This sets P and c together** | 23 | 35 | $0.59 |
| 3. `trick` | What acting weak truly costs, and what the accounts hold after it | 7 | 13 | $0.18 |
| 4. `fresh` | Weak tables in chips, 800 sessions a kind: formula, amateur, learned, gut and single real people. The kinds of model that are related to the players sit out. V0, the new form, and both plain files | 14 | 21 | $0.36 |
| 5. `strong` | Five strong strangers. What FILE2 loses there **in every hand** (400,000 deals, exact), and in how many hands the new council takes it (200 sessions beside V0). Decision speed is read here | 7 | 11 | $0.18 |
| 6. `seats` | The new form and V0 at mixed tables (copies of ours and strangers, 1,500 sessions), and one strong stranger among five of ours (300) | 10 | 14 | $0.26 |
| 7. `exam-kinds` | The exam's three weak kinds as the exam seats them, **1,200 sessions a kind** | 12 | 17 | $0.31 |
| 8. `river` | **Not the council's:** the river's truth test, two steps from council-2 (`../../../search_next/river/truth/BIG_TREE.md`). Last, so nothing of the council's waits for it | 6 | 12 | $0.15 |
| The end | The last files, the clean-up | 3 | | $0.08 |
| **Together** | | **135** | | **$3.47** |

- **The cap is $5.** If every step ran into its limit, it would be 194 minutes and $4.98. With both forms it is 165 minutes and $4.24, still under three hours. If the time runs out, the river's steps are the first to go, and `exam-kinds` next: then the answer is "not yet", never a wrong yes.
- **BR6 can't eat the tables' time.** It has a limit of its own, 45 minutes (34 last time). If it doesn't end in time, the tables are played at the prices that the three others ask for. The answer is then "not yet", and the page says up to which win of BR6 these prices are enough.
- **If no price holds, the job ends early.** If after step 2 no pair up to c = 0.15 and P = 0.50 is as safe as today's bot, the page says so first. **V2 and V0 don't go on then:** V2 can't sit the exam, so their tables would answer nothing. Only the river's steps follow. That is about 85 minutes and $2.18. Step 1 alone can't end it any more: both prices need the payers and the bar of step 2.
- **A form that fails its safety in step 3 isn't played any further** either.
- **What the training's own figures save here.** Its `result` holds the three attackers on 300,000 deals each. So step 1 plays no deals of its own, only the bookings: 3 minutes instead of 7, $0.10 less, and the error is 1.1 bb/100 instead of 1.9. That alone lets c be a little lower.
- **How sure are the minutes?** BR6's are those of `after-1`, on the same machine and in the same tree. The strikes at V0 are timed (on the lab file, 144 seconds a session on 4 cores). Steps 2 to 7 are council-2's figures, which are the third exam's 4.6, 5.2 and 26.7 core seconds a council and session, and 1.2 times as much for a council with two files (a guess). **Nobody has timed a council with two files yet.** The dry run will, and then I correct this table.
- **Everything in chips.** council-2 plays its four weak kinds priced, that is, each change played out 60 times. With two files that works no longer: what the second file wins isn't a change of single moves. Chips cost a third of the time, and three to five times as many sessions fit in.
- **Step 5 is a product, as in the lab.** Two councils lie 25 to 57 bb/100 apart in one session. A loss of 0.4 in chips would need 25,000 sessions.

## How the prices are made

**One rule for both: as safe as today's bot.** The planner's program asks what somebody wins who knows everything about us and plans a whole session: he gives blinds away to open our councils, and strikes when it pays, with any use of the account. It gives a figure in the middle and an upper 95% bound.

1. **The bar.** The program's upper bound for V0 at 0.06, on `big-tree`. Strikes at five open V0, 16 sessions of acting weak, 300 deals each, `fcpa6`, `off6` and `trap6`.
2. **The new form at (P, c).** The same program, the same number of strikes on the same deals, the same three ways of paying, what a strike itself books inside. Two ways to strike out of one account: a council that is open (P), and FILE2 alone (c).
3. **The pair.** The lowest P, in steps of 0.01 from 0.06 on, at which some c holds (steps of 0.005, below P), and there the lowest c. *P first is my choice:* review 2 shows that FILE2 plays almost only in hands that are charged P anyway. **If the lab's changed plan picks the pair in another way, the lab's way goes here.**
4. **No pair up to c = 0.15 and P = 0.50: the form is out,** and the page says so first.

**BR6 is one more attacker of FILE2 alone.** What counts there is the worst of four, each with what it wins more a hand from five FILE2 than from five `big-tree`, its error, and what it is booked more. BR6 wins 1.66 ± 0.44 bb/100 from five `big-tree` (`../../../exam/after/RESULTS.md`), and each of the two files has a BR6 of its own. Its answer is an ordinary strategy file, so the program that books the payers can seat it (a few lines, "What the new programs have to be able to do", point 3).
- **If that can't be built,** BR6 asks for a c of its own by the old formula, halved, because today's own price is half of what the old bar asks of it (0.06 against 0.12): half of the sum of (what it wins more, two errors on top) / 3.25 and (what it is booked more) / 5. The most that one of the three others is booked more counts for it then, c is never below that, **and the page says so.** (`prepare.py`, `fallback`.)
- It can only play the plain file, in every hand. A council plays FILE2 in some hands and charges every hand that starts with the gate open, so this is on the safe side.

**The old bar stays on the page as a figure:** each form's bound against +5, and the pair of prices it would need for that. V0 gets the same line.

**What to expect,** from the lab file's table (`../../planner/reading-shapes.txt`), worked out by hand and not a measurement: P about 0.13 for V instead of 0.20, up to 0.15 if FILE2 adds its own strike on top; about 0.09 for T instead of 0.12; c about 0.015 instead of 0.035.

**A slip to mend before the lab's prices are read** (`planner/read.py`, `free_plan`, at 5b880da14). It follows the account in steps of 0.05 blinds, but half a cent more on c is only 0.025 for five councils. So with full freedom every second c is charged wrongly: 0.015 like 0.01, 0.025 like 0.02, 0.045 like 0.04, and 0.035 like 0.04. The first three come out too strict, so c can end up one step too high. The last one is too kind, but the fixed plans beside it catch nearly all of that. With `step=0.025`, there and in `in_steps`, it is right. That matters more now, because c is getting small. Our own program refuses a price that isn't a whole number of its steps.

**What a low c does elsewhere.** Safety is no longer what holds c up. **Strong strangers are:** they are "surely unlike us" too, and at a third of the price they meet FILE2 more often. The exam allows very little there (below, "Strong files"). So the lab's line d should be read at the new prices, before anything is paid for.

## How it is read

By a program that is written before the first counted hand. Its first line is one of these: **THE EXAM IS FOR T. THE EXAM IS FOR V. NOBODY, today's bot stays. NOT YET,** and what is missing. A form goes to the exam if all of this holds:

**A. Is it safe?**

1. **It is as safe as today's bot.** The planner's upper bound over a session, both modes together, isn't above that of V0 at 0.06: the same program, strikes of the same size on the same deals, the same ways of paying, what a strike books inside. The best trick on paper (step 3) stays under +5 or, if V0's own is higher there, not above that.
2. BR6 has ended, and it is in that bound (or c covers it by the halved formula, and the page says so).
3. Among five strong strangers: what FILE2 loses in every hand, times the share of hands it plays there, is at most 0.4 bb/100.
4. One FILE2 alone with weak players and an attacker loses at most 0.06 blinds a hand more to `fcpa6` and to `off6` than one `big-tree`.
5. In step 6 it is nowhere behind V0 by 2.5 errors.

**B. Is it better than today's bot?** Over the honest kinds (three, plain mean): ahead by at least 3 bb/100 **and** by 2.5 errors, and at none of the five kinds behind V0 by 2.5 errors.

**C. Would the exam adopt it? A chance of one half or more,** by the exam's own simulation, from steps 5, 6 and 7 together, with their errors (next section).

If both forms pass, the one with the better chance goes. If their leads lie within two errors of each other, T. **There is no second try on other cards, and kinds that aren't honest are shown beside the others but never count in B.** Whether FILE2 earns its own training isn't asked here: by then it is paid. The lab asks it (its line b).

## What it takes to buy the exam

**One more exam fits into the money (cap $4.50 to $5), so it is bought only at a chance of one half or more.** This stands here before any figure. The program is `../../../exam/fourth/chances.py by-kind`: it draws made-up exams from the leads and their errors and gives them to the exam's own reader. The exam lets no weak kind fall behind by 2, two errors included, so the weakest kind decides.

**The error of step 7, a kind.** V1b and V0 lie 42 bb/100 apart in one session. A council with two files lies further apart, how far nobody knows: 55 is my guess.

| Sessions a kind | Error a kind at 42 | At 55 | Minutes and price of the step |
| --- | --- | --- | --- |
| 600 | ± 1.7 | ± 2.2 | 6, $0.15 |
| **1,200, as planned** | **± 1.2** | **± 1.6** | **12, $0.31** |
| 2,400 | ± 0.9 | ± 1.1 | 24, $0.62 |

**The lead over V0 that step 7 has to show,** bb/100, by the exam's own simulation, 1,200 sessions a kind:

| | Chance one half, apart 42 | Chance one half, apart 55 | Chance 0.8, apart 42 | Chance 0.8, apart 55 |
| --- | --- | --- | --- | --- |
| **All three kinds alike** | **+1.9** | **+2.5** | **+2.6** | **+3.4** |
| The weakest kind, with the two others at +5 | -0.5 | +0.1 | +0.8 | +1.9 |
| The weakest kind, with the two others at +8 | -0.6 | -0.1 | +0.8 | +1.6 |

With 600 sessions a kind it would be +2.0 and +2.7 for one half, +2.9 and +4.0 for 0.8, all three alike.

**What the look would say, if the truth were this:**

| True leads: formula, amateur, learned | The exam's true chance, apart 42 / 55 | The job buys it, 600 sessions a kind | 1,200 | 2,400 |
| --- | --- | --- | --- | --- |
| +5, +5, +5 | 0.97 / 0.97 | 1.00 / 0.92 | **1.00 / 0.99** | 1.00 / 1.00 |
| +3, +3, +3 | 0.97 / 0.85 | 0.81 / 0.46 | **0.94 / 0.66** | 0.99 / 0.82 |
| +8, 0, +8 | 0.79 / 0.57 | 0.65 / 0.53 | **0.68 / 0.53** | 0.76 / 0.52 |
| +8, -1, +8 | 0.29 / 0.19 | 0.41 / 0.33 | **0.36 / 0.27** | 0.30 / 0.23 |
| +8, -3, +8 | 0.00 / 0.00 | 0.07 / 0.09 | **0.02 / 0.03** | 0.00 / 0.00 |

(`look.py`: 1,500 made-up jobs a cell, about ± 0.01. It holds only the exam's weak tables. The leads above come from the exam's own reader, and a test holds the two together.)

- **+5 at all three kinds is seen,** at 1,200 sessions nearly always. At 600, +3 at all three would be missed half the time if the two lie 55 apart, with 1,200 three times in ten. That is why the step has 1,200 now.
- **+8, -1, +8 can't be settled by any look that we can pay.** Its true chance is 0.2 to 0.3, and the line between yes and no lies at a true -0.6 to -0.1: too near. To say no nine times out of ten would take 8,000 to 18,000 sessions a kind: one to three hours on the rented machine, one to two days on a free one with 4 cores. So in about a third of such cases the job buys an exam for $4 that says yes only one time in four. **I'd leave it at that.**
- **-3 at one kind is stopped,** as V2 would have been.
- **The free machines go first in any case.** The lab's line f plays this very seating with its small files and asks the same question. This step only asks whether the full-size file does as well.
- **One thing to put right in the lab's line f: it seats a FILE2 that practised with all four kinds.** The full-size one practises with two. The exam's three kinds are `formula`, `amateur` and `learned`, and a file is likely to win less from makers it never met. So before the training's $4 are spent, line f should be read with the `gr` or `td` file that is really meant.

**Strong files, the tighter limit.** The exam allows a loss of 0.75 among strong files, *with the error in it*. The more often FILE2 plays there, the further the two councils lie apart in a session, and the larger that error is. With a true lead of 6 at each weak kind:

| Apart among strong files, bb/100 a session | About so many hands with FILE2 there (my estimate) | No true loss there | 0.2 | 0.4 |
| --- | --- | --- | --- | --- |
| 7, as two councils do today | none | 0.98 | 0.88 | 0.44 |
| 10 | 2 of 100 | 0.87 | 0.56 | 0.17 |
| 14 | 6 of 100 | 0.52 | 0.22 | 0.05 |
| 21 | 16 of 100 | 0.17 | 0.06 | 0.01 |

- **So the line "at most 0.4 lost among five strangers" isn't enough for the exam.** Under 0.2 and with FILE2 in at most 2 of 100 hands there it has a fair chance. **The lab can look at that for nothing.** If it is more than about 5 of 100, the exam will most likely say no by noise alone, and a higher c should be tried in the lab first, not here.
- **The rule takes both.** `chances.py by-kind` has three more words now: `strong=` (the loss of step 5 with its error), `strong-apart=` and `weak-apart=` (the spreads that steps 5 to 7 measure). Example: `formula=+6±1.2 amateur=+4±1.2 learned=+5±1.2 strong=-0.1±0.05 strong-apart=10 weak-apart=50`.
- More sessions help only a little: twice as many among strong files cost 11 minutes in the exam, but the other seating is the dear one (five councils think at one table, 50 of the exam's 146 minutes).

## What the exam's kit needs so that a council with two files can sit

One exam: the chosen one against today's bot, all rules as they are.

| What | Today | With a second file |
| --- | --- | --- |
| **Disk** | 140 GB for 75 GB of files | FILE2 is 16.5 GB more: **160 GB** (about 1 cent more) |
| **Memory** | About 75 GB of files, read only and shared, on a machine of 128 | About 91 GB. BR6 against R+ needs 24 GB beside them. It fits (110 GB are asked for), but with little room: **BR6 shouldn't play beside the big tables.** The kit's order already is so; a test should hold it |
| **Thinking time** | 146 minutes, $3.72, if the new council thinks as long as today's | 1.3 times as long: about 161 minutes with FILE2's download, **$4.11. The cap of $4.50 holds.** At 1.8 times it wouldn't. Step 5 here says which it is |
| **Sessions** | 600, 1,800 and 450 a table and test | The same. If the chance is under one half only because of the spread, more sessions among strong files is a decision for before the first judging hand |
| **The page's words** (`tools/exam/make_config.py`, `NEW_COUNCIL_MORE`) | No second file | Three words more: `second`, `second-pays`, `moves`. `second` names a file, so the kit has to fetch it, check it and put its path into the name. **That is the largest change, about 30 lines and their tests** |
| **The mark of the council's code** | The one in `../../../exam/fourth/settings.json` | Another one, because the switch is new code. **One proof and one new mark, at the very end,** when the next tree's study (#406), the second file's kit and the switch are all on main: then once more that V0 and V2 play the same hands (`../JOINED.md`, about 40 minutes on 4 cores) |
| **The attackers** | They meet the council with empty notes, so they meet the plain file | The same. **So the exam says nothing about how FILE2 can be attacked.** Only this job and BR6 do |
| **The card** | Eight fixed sentences | Three more: what the attackers and BR6 win from FILE2 alone and what c is; in how many hands FILE2 played at each table; **which of the exam's three weak kinds are honest for FILE2: `learned` alone if it practised with G and R, `formula` and `amateur` if with T and D** |
| **The seeds** | 1,316,722 to 1,316,724, untouched | The same. Nothing here opens them |

## Trade-offs

| Choice | What it may cost, bb/100 | What catches it |
| --- | --- | --- |
| **One full-size FILE2, one training** | Unknown, so more than 2. In the lab one training's luck was 1.3 at the attackers | The prices are worked out on this very file |
| Only one level p at full size | The lab's best level may not be the best at full size | Nobody. The rules here ask whether it is good enough, not whether it is the best |
| V2 no longer plays the weak tables | Nothing in the answer. The page can't say how much of the gain is FILE2's on the full-size files | The lab's line b |
| **As safe as today's bot, instead of under +5** | Against somebody who knows everything about us and plans his session: about 6 more than the old bar allowed. Today's bot has the same hole. Against everybody else nothing. **More than 2, so the owner hears it before anything is paid** | Step 2, on the real files. The bound against +5 stands beside it |
| The bar is measured too | With 16 sessions of strikes it jumps by about 2 from luck alone. A lucky draw makes it too easy, an unlucky one too hard | The new form meets the same deals and the same acting sessions, so part of the luck cancels. The figures in the middle stand beside the bounds |
| BR6 learns for as long as in every exam, not to the end | A perfect attacker may win a little more | The errors in the bound |
| BR6 plays FILE2 in every hand, the council only in some | On the safe side | |
| The planner is on paper | On the safe side: on paper the account opens whenever it is covered | The 40 live sessions of the lab |
| Real people don't adapt, no rake | Unknown | As in every test of ours |
| 300,000 deals an attacker, in the training's job | A part of c is only their error, so the new form wins a little less | On the safe side |

**Coverage.** Weak players of five kinds, three of them honest; strong strangers with other card tables; copies; attackers with bets off the menu. Not covered: an attacker who learns against the whole council, live. The outside bot sits only in the exam.

## The seeds

`council-3` in `docs/research/seeds.json`, **1,318,741 to 1,318,770:** what the attackers are booked at the plain files 741; acting weak 742, its strikes 743, who calls everything 744, what acting weak costs 745, the payers 746, one of ours alone 747, BR6 757 (its practice, its value and its bookings); the five weak kinds' cards 748 to 752; strong strangers 753 and 754; mixed tables 755, the other seating 756; practice and the known readings 765 to 770, never counted; the rest held. The river's steps have their own block.
The players' seeds are chosen with the kit, from the tuning range and the folk's open tables. The exam's kinds have one seed for players and cards, from there too. No judging seed, no sealed people, no held-out table. The council's programs take only seeds they know (`is_ours`), so this block goes in with the merge of the new code, before the mark is taken.

## What the new programs have to be able to do

For the session that builds the switch. If one of these is missing, a step here can't be played.

1. `strike` and `trap6`'s way in: five councils with FILE2, and in the rows, by deal, **which mode each council was in, whether the hand was charged and what the attacker was booked.** The last one for V0 too.
2. `warm --odds`: for each council also whether a hand of FILE2 is covered, not only an open one.
3. `planner`: one more way of paying, `plays:FILE`, somebody who plays another file. So BR6's answer can be booked. (A few lines in a measuring program, no council code.)
4. `lone`: one of ours with weak players and an attacker, with FILE2 as the whole player.
5. `room`, `lab`, `seats` and the exam's program: `second=` in a council's name with a path, and a count at each table of the hands with FILE2, open, both, and charged for nothing.
6. The speed of decisions with FILE2 apart from the others.
7. The planner's sums for two prices, with full freedom, **without numpy:** the rented machine has none. **Built, 25 December 2026:** `engine/crates/council/examples/account/`. It gives the bound at a pair of prices, or the lowest pair under a bar. On the same rows it gives `planner/read.py modes`' figures to the sixth decimal, and in a small case the exact sum (`engine/crates/council/tests/account.rs`). 600 sessions take 0.6 seconds a bound.

## What comes when

| What | Who | How long |
| --- | --- | --- |
| The lab's two readings | Others | Tonight |
| The code merged here | This session | After "TWO FILES: READY" |
| The kit: steps, sums for two prices, the reader, tests | This session, after "TWO FILES: READY" | A copy of council-2's, changed |
| Its dry run with small files | This session | At least 20 minutes, on a free container |
| Everything on main, then one proof and one new mark | This session | About 40 minutes on 4 cores |
| The independent look at this plan | A fresh session | Asked for: with the training ($4) and the exam ($4) the whole way costs more than $10 |
| Training FILE2 | The manager and the owner | About $4, never more than $5 |
| This job, BR6 in it | The manager and the owner | 135 minutes, about $3.47, cap $5 |
| The exam | The manager and the owner | About $3.72 to $4.11, cap $4.50 to $5 |

**The whole way from here: about $11.60.** If the lab says no, nothing of it is spent.
