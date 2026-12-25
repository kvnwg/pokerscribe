# council-3: the council with two files, on the real files, one rented machine

## PARKED on 25 December 2026

**The lab's one reading said no** (23:22 UTC, `7f95de08e` on the branch `claude/better-reading-1`, `docs/research/runs/council/two_files/reading.txt` there). So this job and the fourth exam aren't bought, and no second file is trained (the manager, 23:27 UTC). Nothing was launched, $0 spent.

**What the lab saw**, in bb/100 at honest weak tables, on small lab files:

| Form | More than today's bot | More than the same council without the second file | Chance that the exam adopts it (one half was asked) |
| --- | --- | --- | --- |
| Today's rule, second file `gr10` | +3.36 ± 1.17 | the same figure: that council is today's bot | **0.10** |
| The next council's rule, `gr10` | +10.83 ± 1.68, but behind at `learned` | **+1.1 ± 1.5** | 0.13 |
| Today's rule, second file `td20` | **+1.4 ± 1.2** | the same figure | 0.12 |
| The next council's rule, `td20` | +5.65 ± 1.81, but behind at `amateur` | **-2.5 ± 1.4** | 0.12 |

Only the first form passes everything but the chance. At the exam's own three kinds the lab expects +2.6 ± 2.3, +1.6 ± 2.7 and -1.0 ± 1.6 for it (`formula`, `amateur`, `learned`). That is too little for the exam to see, and it refuses a version that may be behind at one kind. All four were as safe as today's bot at the prices that were played. So safety didn't stop it: the second file wins too little.

**What it is.** A finished kit for one rented machine (122 to 144 minutes, $3.13 to $3.70, cap $5). It takes a big second file, works out how much bad players must have given away before that file may play, checks that nobody who knows us wins more than from today's bot, and says whether an exam is worth its price. Its 64 tests pass. All eleven steps have gone through on a free container, with a stop in the middle.

**What it would need to be used again:**

1. **A second file, or a rule for it, that wins clearly more.** A new reading in the lab has to say yes, on seeds nobody has seen. The page `lab.json` stays at "no" until then, and `prepare.py` refuses every launch.
2. That second file, trained at full size (`../../../trainer_hands/second_file_full/`, about $4), and `lab.json` filled in: the form, its price, the file, its checksum, what the three attackers win from it.
3. The lab's guard from its branch (`e3cd65aa8`, in the council's `agent.rs`), if the lab has merged it by then. It isn't in here.
4. Everything on main, then the last code proof (`../../../exam/fourth/same_councils.py`, about 40 minutes on 4 cores) and one new mark. **It wasn't made now, on purpose**: it is made when a version really goes to the exam.
5. The independent look at this plan by a fresh session. It hasn't happened. The whole way costs more than $10.
6. New prices, if today's bot is another one by then: the yardstick V0 and the known reading (`prepare.py known BIN`) belong to `big-tree` with today's council.

**What the four dry runs found:** four faults that no test on stand-ins had seen, all repaired (the table is under "The dry runs"). Too many programs at once for the memory. Half-finished folders in the bucket. A line that Python 3.11 can't read. And the worst: after a stop, a second machine would have refused the prices of the first one.

**Everything below is the plan as it stood when it was parked.**

---

**Planned and built on 25 December 2026, before any figure of the full-size files existed. Nothing is launched, nothing is adopted, $0 so far.** The kit is built and has gone through its dry run with small files. It needs three things, and all of them go onto one page, `lab.json`: what the lab chooses, the trained second file, and what the attackers win from that one. `prepare.py lab` says what is missing. How to launch it: `LAUNCH.md`.

**Like you're five.** Our player has two brains: a careful one, and a greedy one that practised with bad players. A referee lets the greedy one out only against people who are surely not like us and have already given money away. This job first looks whether the machine plays right. Then it lets the cleverest cheat we have practise against the greedy brain alone. Then it works out how much bad players must have given away before that brain may come out, so that a cheat who knows everything about us wins no more than he could from today's bot. Then it looks, with the full-size brains, what the pair wins. Only then we pay for an exam, and only one.

**The question.** Is the lab's winner, on the full-size files, as safe as today's bot, and would the exam see that it is better than today's bot?

| | What it is | Its price |
| --- | --- | --- |
| **V0** | Today's best bot: `big-tree` with today's council. **The yardstick, for the money and for the safety** | 0.06, as frozen |
| **T** | Today's rule, and the second file FILE2 | P and c, both worked out in the job |
| **V** | The rule of V2, and FILE2 | P and c |
| V2 | The next council on `big-tree` alone. It isn't a candidate: in the exam's own seating it is 4.4 ± 1.3 behind V0 at the amateurs | Only beside V, in `price` |

FILE2 is a full-size file of the same tree and the same card tables as `big-tree`. It practised with weak players. It is trained first, by a job of its own (`../../../trainer_hands/second_file_full/`).

**One form plays, or both.** Both only if both have passed the lab **and want the same FILE2**, because only one is trained. The lab reads two of them: `gr10`, which practised with G and R at one seat in ten, and `td20`, with T and D at one in five. Both cost about 22 minutes and $0.56 more. My advice is to pay that if it comes so: the training costs $4, and a second candidate on it a seventh of that.

## What is decided (the manager, 18:59, 19:10, 19:28 and 20:01 UTC)

1. **FILE2 practises with G and R, or with T and D, never with all four.** The lab's reading picks, on honest tables only. With G and R it is honest at `learned`, the folk and `gut`; with T and D at `formula`, `amateur` and `gut`. The job counts honest tables, and refuses any other pair.
2. **BR6 against FILE2 is this job's first step.** This replaced the old decision 2, which had BR6 come with the training, before this job. It doesn't fit under the training's $5, and it may ask for a higher c than the three other attackers. **One thing I did differently: three minutes come before it** (`plain`). They hold the known reading, and it costs $0.08 to learn that a machine plays another game, instead of $0.90 more.
3. **council-2 doesn't run.** This is the only council job, and the two river steps ride along here (6 minutes).
4. **As safe as today's bot, not safer** (20:01 UTC, before any figure; the lab's stricter form of it since 22:30, next section). The old bar was +5 bb/100 for somebody who knows everything about us and plans a whole session. Today's bot stands at +10.9 by that measure (+5.7 in the middle). So a new form had to be twice as safe as the bot it is compared with, and that starved FILE2 of hands: it played only 4 to 31% of them in V and 6 to 48% in T (review 2, `../../planner/TWO_FILES_REVIEW.md`). Now today's bot is the bar, by the same program and on the same deals. The floors for P, 0.12 and 0.20, are gone.

**What the new bar costs:** strikes at five open V0 on the real file, **about 4 minutes and $0.10.**

**V2 is out of the tables.** If the lab's winner is T, it doesn't play at all. If it is V, V2 stays in `price` alone, to show what the same council costs without FILE2.

## Two things taken over from the lab's plan (22:30 UTC, before any figure of a full-size file)

The lab session changed its plan at 21:20 and 21:55 UTC, before any figure of the switch (`../../two_files/PLAN.md` on `claude/better-reading-1`). Two of its changes make this job stricter, so they are here too. The manager may turn them round.

1. **As safe in the middle too, and at the upper bound attacker by attacker.** Few strikes make a bound wide. Then the bar is high for the wrong reason: in the lab today's bot had +25.8 where more sessions say +14.5, and every candidate would have been too cheap. Now nobody's best plan may win more **in the middle** than the best one of all attackers wins from today's bot, and at the upper bound nobody may win more than **the same attacker** there.
2. **Strong strangers are the outside bot's file too** (the new step `strong-b`). Our own kind of stranger hardly ever meets the second file, the outside bot's does. One of the exam's four strong tables seats it, so without this step the exam could have said no for a reason that nobody had looked at.

And one that costs nothing: **at open councils only `off6` and `trap6` strike, after 24 sessions instead of 16.** `fcpa6` never waits for a bluff and has won less there (`../../room_safety/README.md`). The time is the same, and the errors are a fifth smaller. Against FILE2 by itself all three play, and BR6.

## What the lab says goes onto one page

`lab.json`. While one of these is empty or doesn't fit, nothing can be launched, and `prepare.py lab` names it.

| Field | What it holds | What is refused |
| --- | --- | --- |
| `passed` | "yes" once the reading's rule held | Everything else |
| `form` | "T", "V" or "T and V" | S: it is a figure in the lab and no candidate |
| `next council` | V2's words, for V | Words that the engine doesn't know |
| `practised with`, `p` | "GR" or "TD", and how often a weak player sat there | Every other pair, and all four |
| `lab's c`, `lab's P` | The lab's prices. **They only stand beside ours:** the job works out both anew on the full-size files. With both forms the higher one of each | Not a price, or above 0.15 and 0.50 |
| `file` | FILE2's run, file, size and checksum | A size far from `big-tree`'s 16.5 GB (the same tree and cards give the same size, whatever it practised with: seen on four lab files), or a checksum that isn't whole |
| `attackers` | What `fcpa6`, `off6` and `trap6` win more a hand from five FILE2 than from five `big-tree`, bb/100 with the error. The training's own `result` prints it, from 300,000 deals each | One of the three missing, or a figure without its error |

## The steps

| Step | What is played | Minutes | Limit | Price |
| --- | --- | --- | --- | --- |
| | Start: the machine, 65 GB of files, FILE2, the build | 15 | | $0.39 |
| `plain` | **First the known reading.** Then what `fcpa6`, `off6` and `trap6` are booked at five FILE2 and at five `big-tree`, 20,000 deals each. What they win is there already, from the training's own job | 3 | 8 | $0.08 |
| `br6` | **BR6 learns to beat five FILE2.** For as long as `after-1` let it learn against `big-tree`, in the same tree. Its value comes from 6 million hands, and what it is booked from 600 sessions. It needs the machine alone | 35 | 45 | $0.90 |
| `price` | Strikes of `off6` and `trap6` at five open councils of the new form after 24 sessions of acting weak, at five open V0 and at five plain files, all on the same deals. What the strikes book, too. The payers, 600 sessions a way. One FILE2 alone with weak players and an attacker. **This sets P and c, by today's bot's safety** | 15 | 25 | $0.39 |
| `trick` | The best trick on paper at those prices. What acting weak truly costs, 4,000 sessions | 5 | 11 | $0.13 |
| `fresh` | **Is it better?** Five kinds of weak players on new cards, 240 sessions each. T (or V) and V0 on the same cards, every change priced | 8 | 16 | $0.21 |
| `strong` | Among five strong strangers of our own making: what FILE2 loses in every hand (100,000 sessions), and in how many hands the new form plays it there (400 sessions, beside V0). Decision speed is read here | 5 | 8 | $0.13 |
| `strong-b` | **The same among five of the outside bot's file:** they meet FILE2 more often, and the exam seats one such table | 5 | 9 | $0.13 |
| `seats` | The new form and V0: alone among five of our plain file, alone among five strangers, and one stranger among five of each | 10 | 17 | $0.26 |
| `exam-kinds` | **What the exam would see:** its three weak kinds as it seats them, 1,200 sessions a kind | 12 | 21 | $0.31 |
| `river-truth` | Not the council's: what search on the river could win (`../../../search_next/river/truth/BIG_TREE.md`) | 4 | 8 | $0.10 |
| `river-truth-b` | The same among five of the outside bot's file | 2 | 4 | $0.05 |
| | End, clean-up | 3 | | $0.08 |
| | **One form, T or V** | **122** | | **$3.13** |
| | Both forms | 144 | | $3.70 |

- **The cap is $5.** With both forms it is 144 minutes and $3.70. If every step ran into its limit, it would be 190 minutes and $4.88. If the time runs out, the river's steps are the first to go, and `exam-kinds` next: then the answer is "not yet", never a wrong yes.
- **BR6 can't eat the tables' time.** It has a limit of its own, 45 minutes (34 last time). If it doesn't end in time, the tables are played at the prices that the three others ask for. The answer is then "not yet", and the page says up to which win of BR6 these prices are enough.
- **If no price holds, the job ends early.** If after `price` no pair up to c = 0.15 and P = 0.50 is as safe as today's bot, the page says so first. **V2 and V0 don't go on then:** V2 can't sit the exam, so their tables would answer nothing. Only the river's steps follow. That is about 77 minutes and $1.98.
- **A form that fails its safety in `trick` isn't played any further** either.
- **What the training's own figures save here.** Its `result` holds the three attackers on 300,000 deals each. So `plain` only has to say what they are booked, and 20,000 deals each are enough for that. What they win on those deals stands beside the training's figure, as a check that it is the same file.
- **How sure are the minutes?** They are timed now, on 25 December, with small files on 4 cores: **the job is 13 minutes and $0.33 cheaper than I had planned,** although `strong-b` came on top. BR6's 35 are those of `after-1`, on the same machine and in the same tree. For the rest I counted a core here as a core there. In the third exam the rented one was 1.15 times as fast, on the full-size files (5.2, 4.6 and 26.7 seconds for V0's three exam rows below). That leaves some room for what I couldn't time: strikes on a full-size file.
- **The weak tables are priced, the switch too.** Every change of a move is played out 60 times, and so is every hand that goes to FILE2: whole, by either file, against the very players at the table. After 16 sessions that says as much as about 100 sessions of chips (the lab's own test). The chips stand beside it, and they decide nothing.
- **`strong` and `strong-b` are products, as in the lab.** Two councils lie 25 to 57 bb/100 apart in one session. A loss of 0.4 in chips would need 25,000 sessions. The 400 sessions of each are for the other part, the changed moves. Tried with small files among the outside bot's five, V's lie 6 bb/100 apart from V0's in one session, priced, and T's 2.

| Core seconds here, small files | V0 | T | V |
| --- | --- | --- | --- |
| A session at `formula` or `gut`, everything priced | 7, 12 | 8, 12 | 7, 12 |
| A session at `formula` as the exam seats it (chips) | 6.0 | 7.3 | 7.3 |
| A session alone among five strong files (chips) | 5.3 | 5.2 | 5.3 |
| A session of five of them with one stranger | 30.9 | 30.3 | 31.7 |
| A session among five of the outside bot's file, everything priced | 5.5 | 6 | 6 |
| 300 deals of `fcpa6` at five open councils | 170 | 150 | 290 |

A program takes 8 seconds on one core to open one of these files, and 17 for two. Most of it is for the tree, which is the same at full size. Reading 16.5 GB for the checksum comes on top, a few seconds. So small runs go side by side.

## How the prices are made

**One rule for both: as safe as today's bot.** The planner's program asks what somebody wins who knows everything about us and plans a whole session: he gives blinds away to open our councils, and strikes when it pays, with any use of the account. It gives a figure in the middle and an upper 95% bound.

1. **The bar.** What the program says of V0 at 0.06, on `big-tree`: for `off6` and for `trap6` the best plan in the middle, and its upper bound. Strikes at five open V0, 24 sessions of acting weak, 300 deals each.
2. **The new form at (P, c).** The same program, the same number of strikes on the same deals, the same three ways of paying, what a strike itself books inside. Two ways to strike out of one account: a council that is open (P), and FILE2 alone (c).
3. **It holds** if no attacker's best plan wins more in the middle than the best one of both wins from V0, and at the upper bound neither wins more than he does from V0.
4. **The pair, by the lab's own rule:** first the lowest P in whole cents at which some c up to P holds, then the lowest c in whole cents there.
5. **No pair up to c = 0.15 and P = 0.50: the form is out,** and the page says so first.

**BR6 is one more attacker of FILE2 alone.** What counts there is the worst of four, each with what it wins more a hand from five FILE2 than from five `big-tree`, its error, and what it is booked more. BR6 wins 1.66 ± 0.44 bb/100 from five `big-tree` (`../../../exam/after/RESULTS.md`), and each of the two files has a BR6 of its own. **This is possible, tried on 25 December 2026:** its answer is an ordinary strategy file, and the program that books the payers seats it now (`planner --who plays:FILE --five FILE2`). So the old formula isn't needed for it, not even halved.

It can only play the plain file, in every hand. A council plays FILE2 in some hands and charges every hand that starts with the gate open, so this is on the safe side.

**The old bar stays on the page as a figure:** each form's bound against +5, and the pair of prices it would need for that. V0 gets the same line.

**What to expect:** the lab's prices by the same rule on small files (21:58 UTC). T at P 0.11, with c 0.05 for `gr10` and 0.04 for `td20`. V at P 0.20, with c 0.06 and 0.04. V2 alone 0.16. Today's bot gives a planner +8.1 in the middle there, +14.5 at most. On paper T would be about +2.9 over today's bot at the weak tables and V about +6.0, at prices a little lower than these (`../../planner/EQUAL_SAFETY.md` on `claude/outside-base-1`). **So T has about an even chance at the line of +3, and V's danger is the amateurs.**

**What a low c does elsewhere.** Safety is no longer what holds c up. **Strong strangers are:** they are "surely unlike us" too, and at a third of the price they meet FILE2 more often. The exam allows very little there (below, "Strong files"). The lab reads its line d at the new prices, before anything is paid for.

## How it is read

By a program that is written before the first counted hand. Its first line is one of these: **THE EXAM IS FOR T. THE EXAM IS FOR V. NOBODY, today's bot stays. NOT YET,** and what is missing. A form goes to the exam if all of this holds:

**A. Is it safe?**

1. **It is as safe as today's bot.** Somebody who plans a whole session, both modes together, wins no more than from V0 at 0.06: in the middle by the best attacker, and at the upper bound attacker by attacker. The same program, strikes of the same size on the same deals, the same ways of paying, what a strike books inside. The best trick on paper (`trick`) stays under +5 or, if V0's own is higher there, not above that.
2. BR6 has ended, and it is in that bound.
3. Among five strong strangers, **and among five of the outside bot's file:** what FILE2 loses in every hand, times the share of hands it plays there, is at most 0.4 bb/100. Each of the two for itself.
4. One FILE2 alone with weak players and an attacker loses at most 0.06 blinds a hand more to `fcpa6`, `off6` and `trap6` than one `big-tree`.
5. In `seats` it is nowhere behind V0 by 2.5 errors.

**B. Is it better than today's bot?** Over the honest kinds (three, plain mean): ahead by at least 3 bb/100 **and** by 2.5 errors, and at none of the five kinds behind V0 by 2.5 errors.

**C. Would the exam adopt it? A chance of one half or more,** by the exam's own simulation, from `strong`, `strong-b`, `seats` and `exam-kinds` together, with their errors (next section).

If both forms pass, the one with the better chance goes. If their leads lie within two errors of each other, T. **There is no second try on other cards, and kinds that aren't honest are shown beside the others but never count in B.** Whether FILE2 earns its own training isn't asked here: by then it is paid. The lab asks it (its line b).

## What it takes to buy the exam

**One more exam fits into the money (cap $4.50 to $5), so it is bought only at a chance of one half or more.** This stands here before any figure. The program is `../../../exam/fourth/chances.py by-kind`: it draws made-up exams from the leads and their errors and gives them to the exam's own reader. The exam lets no weak kind fall behind by 2, two errors included, so the weakest kind decides.

**The error of `exam-kinds`, a kind.** V1b and V0 lie 42 bb/100 apart in one session. A council with two files lies further apart, how far nobody knows: 55 is my guess.

| Sessions a kind | Error a kind at 42 | At 55 | Minutes and price of the step |
| --- | --- | --- | --- |
| 600 | ± 1.7 | ± 2.2 | 6, $0.15 |
| **1,200, as planned** | **± 1.2** | **± 1.6** | **12, $0.31** |
| 2,400 | ± 0.9 | ± 1.1 | 24, $0.62 |

**The lead over V0 that `exam-kinds` has to show,** bb/100, by the exam's own simulation, 1,200 sessions a kind:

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
- **The lab's line f seats the right files now.** It had seated a FILE2 that practised with all four kinds, while the full-size one practises with two. Since 20:32 UTC every candidate there has a `gr` or `td` file. The exam's three kinds are `formula`, `amateur` and `learned`, and a file is likely to win less from makers it never met.

**Strong files, the tighter limit.** The exam allows a loss of 0.75 among strong files, *with the error in it*. The more often FILE2 plays there, the further the two councils lie apart in a session, and the larger that error is. With a true lead of 6 at each weak kind:

| Apart among strong files, bb/100 a session | About so many hands with FILE2 there (my estimate) | No true loss there | 0.2 | 0.4 |
| --- | --- | --- | --- | --- |
| 7, as two councils do today | none | 0.98 | 0.88 | 0.44 |
| 10 | 2 of 100 | 0.87 | 0.56 | 0.17 |
| 14 | 6 of 100 | 0.52 | 0.22 | 0.05 |
| 21 | 16 of 100 | 0.17 | 0.06 | 0.01 |

- **So the line "at most 0.4 lost among five strangers" isn't enough for the exam.** Under 0.2 and with FILE2 in at most 2 of 100 hands there it has a fair chance. **The lab can look at that for nothing.** If it is more than about 5 of 100, the exam will most likely say no by noise alone, and a higher c should be tried in the lab first, not here.
- **The rule takes both.** `chances.py by-kind` has three more words now. `strong=` is everything the new form wins or loses among strong strangers more than today's bot, with its error: FILE2's part as that product, and its changed moves, priced. The exam seats two strangers of our own making, the outside bot and our own file, so it is twice `strong` and once `strong-b`, over four. `strong-apart=` and `weak-apart=` are the spreads that these steps, `seats` and `exam-kinds` measure. Example: `formula=+6±1.2 amateur=+4±1.2 learned=+5±1.2 strong=-0.1±0.05 strong-apart=10 weak-apart=50`.
- More sessions help only a little: twice as many among strong files cost 11 minutes in the exam, but the other seating is the dear one (five councils think at one table, 50 of the exam's 146 minutes).

## What the exam's kit needs so that a council with two files can sit

One exam: the chosen one against today's bot, all rules as they are.

| What | Today | With a second file |
| --- | --- | --- |
| **Disk** | 140 GB for 75 GB of files | FILE2 is 16.5 GB more: **160 GB** (about 1 cent more) |
| **Memory** | About 75 GB of files, read only and shared, on a machine of 128 | About 91 GB. BR6 against R+ needs 24 GB beside them. It fits (110 GB are asked for), but with little room: **BR6 shouldn't play beside the big tables.** The kit's order already is so; a test should hold it |
| **Thinking time** | 146 minutes, $3.72, if the new council thinks as long as today's | 1.3 times as long: about 161 minutes with FILE2's download, **$4.11. The cap of $4.50 holds.** Timed on 25 December with small files: **1.2 times as long at `formula`, no longer among strong files.** So 161 minutes is on the safe side |
| **Sessions** | 600, 1,800 and 450 a table and test | The same. If the chance is under one half only because of the spread, more sessions among strong files is a decision for before the first judging hand |
| **The page's words** (`tools/exam/make_config.py`, `NEW_COUNCIL_MORE`) | No second file | Two words more: `second` and `second-pays`. `second` names a file, so the kit has to fetch it, check it and put its path into the name. **That is the largest change, about 30 lines and their tests** |
| **The mark of the council's code** | The one in `../../../exam/fourth/settings.json` | Another one, because the switch is new code. **One proof and one new mark, at the very end,** when the second file's kit and the switch are on main (the next tree's study is): then once more that V0 and V2 play the same hands (`../JOINED.md`, about 40 minutes on 4 cores) |
| **The attackers** | They meet the council with empty notes, so they meet the plain file | The same. **So the exam says nothing about how FILE2 can be attacked.** Only this job and BR6 do |
| **The card** | Eight fixed sentences | Three more: what the attackers and BR6 win from FILE2 alone and what c is; in how many hands FILE2 played at each table; **which of the exam's three weak kinds are honest for FILE2: `learned` alone if it practised with G and R, `formula` and `amateur` if with T and D** |
| **The seeds** | 1,316,722 to 1,316,724, untouched | The same. Nothing here opens them |

## Trade-offs

| Choice | What it may cost, bb/100 | What catches it |
| --- | --- | --- |
| **One full-size FILE2, one training** | Unknown, so more than 2. In the lab one training's luck was 1.3 at the attackers | The prices are worked out on this very file |
| Only one level p at full size | The lab's best level may not be the best at full size | Nobody. The rules here ask whether it is good enough, not whether it is the best |
| V2 no longer plays the weak tables | Nothing in the answer. The page can't say how much of the gain is FILE2's on the full-size files | The lab's line b |
| **As safe as today's bot, instead of under +5** | Against somebody who knows everything about us and plans his session: about 6 more than the old bar allowed. Today's bot has the same hole. Against everybody else nothing. **More than 2, so the owner hears it before anything is paid** | `price`, on the real files. The bound against +5 stands beside it |
| The bar is measured too | With 16 sessions of strikes it jumped by about 2 from luck alone, now there are 24. A lucky draw makes it too easy, an unlucky one too hard | The new form meets the same deals and the same acting sessions, so part of the luck cancels. The middle has to hold as well as the bounds |
| `fcpa6` doesn't strike at open councils any more | If it were the worst attacker there, the price would be too low. In all five measurements in `../../room_safety/README.md` `trap6` won more | It strikes at FILE2 by itself, and in the exam at the council |
| In `strong=` two of the exam's strangers are one | The exam's other stranger of our own making may meet FILE2 more often or less | The exam itself |
| BR6 learns for as long as in every exam, not to the end | A perfect attacker may win a little more | The errors in the bound |
| BR6 plays FILE2 in every hand, the council only in some | On the safe side | |
| **Equal bounds aren't quite equal safety** (`EQUAL_SAFETY.md`, part 3) | Somebody who comes back under a new name every 10 to 30 hands: +16 bb/100 from T, +18 from V, +19 from today's bot, +23 from V2, each ± 4 to 6 (22:05 UTC). **T and V are no worse there.** Who sits alone with one of ours among weak players may win a little more | `trick` prints it for V0 and the new form, with the acting in front. It is a figure, no rule |
| The planner is on paper | On the safe side: on paper the account opens whenever it is covered | The 40 live sessions of the lab |
| Real people don't adapt, no rake | Unknown | As in every test of ours |
| 300,000 deals an attacker, in the training's job | A part of c is only their error, so the new form wins a little less | On the safe side |

**Coverage.** Weak players of five kinds, three of them honest; strong strangers with other card tables, and the outside bot's file; copies; attackers with bets off the menu. Not covered: an attacker who learns against the whole council, live, and one who pays with the very moves that FILE2 rewards (`EQUAL_SAFETY.md`, part 3c; another session measures that on small files). The outside bot is one of our tables here only as five in a row; alone among five of ours only the exam seats it.

## The seeds

`council-3` in `docs/research/seeds.json`, **1,318,741 to 1,318,770:** what the attackers are booked at the plain files 741; acting weak 742, its strikes 743, who calls everything 744, what acting weak costs 745, the payers 746, one of FILE2 alone 747, BR6 757 (its practice, its value and its bookings); the five weak kinds' cards 748 to 752; strong strangers 753 (both kinds); practice and the known reading 765 to 770, never counted; the rest held. The river's steps have their own block.
The exam's own program takes only the exam's seeds, so its tables here have seeds of the tuning range: the exam's kinds 1,316,674, the plain files among strangers 1,316,685, the seats 1,316,676 and 1,316,678. The weak players are 1,316,682 and the open people 1,317,853, which council-2 would have used and didn't. No judging seed, no sealed people, no held-out table.

## What the kit is made of

| Where | What |
| --- | --- |
| `lab.json` | Everything that hangs on the lab and on the training. `prepare.py` refuses while it isn't whole |
| `steps.json`, `kit/` | The eleven steps, and their program on the rented machine. Only this folder goes there, so it has its own sums (`kit/sums.py`); a test holds them to council-2's and to the lab's |
| `engine/crates/council/examples/account/` | The bound of somebody who plans a whole session, for two prices and any number of attackers, without numpy. On the same rows it gives `planner/read.py modes`' figures to the sixth decimal |
| `known.json` | The known reading: 30 sessions of every form there can be, with two small files by formula, so it needs no strategy file |
| `read.py` | The reader, with the rules above. Its first line is the answer |
| `dry_run.py`, `dry-run.json` | The whole job with small files, stopped in the middle and taken up by a second machine, and what it said |

## The dry runs (25 December 2026, $0)

The whole job under the real cloud supervisor, with files of a few minutes' training and the outside bot's real one, on a free container with 4 cores and 15 GB. It is stopped in the middle, and a second machine with an empty disk goes on. The first three broke off, and each found something that no test on stand-ins had seen. In the fourth all eleven steps went through (`dry-run.json`), and its reader broke at the very end, over the fault in the last row of this table. After the repair the reader read that run's own results. The whole job wasn't run a fifth time.

| Found | What would have happened | Repaired |
| --- | --- | --- |
| Five programs at once in `trick` and three in `exam-kinds`, with 3 and 5 GB of their own each | Nothing on the rented machine, with 128 GB. The free one ran out of memory, twice | At most one program for every two threads |
| Folders of half-finished files went into the bucket | A second machine would have got them back, and the owner would have downloaded them | They are temporary folders now |
| The prices were written down with the second file's path. The next machine had it elsewhere and refused them | After a stop every later step would have failed, if the path is another one there | The results say `FILE2`, and each machine puts in its own path |
| One line in the exam's older kits (`fourth/prepare.py`, `next/prepare.py`) can be read by Python 3.12 and later only. The reader asks `chances.py`, which loads them | Nothing on the rented machine, where no reader runs. On a Mac with Python 3.10 or 3.11 there would have been no page | The line is written plainly, and a test looks for such lines in all the kits |

## What comes when

| What | Who | How long |
| --- | --- | --- |
| The lab's reading | Others | Done, 25 December: **no**. Nothing below this line but the kit was done |
| The kit and its dry run | This session | Done, 25 December |
| Everything on main, then one proof and one new mark | This session | About 40 minutes on 4 cores |
| The independent look at this plan | A fresh session | Asked for: with the training ($4) and the exam ($4) the whole way costs more than $10 |
| Training FILE2 | The manager and the owner | About $4, never more than $5 |
| The page `lab.json`, in one pull request | The manager | After the training: its `result` prints what goes there |
| This job, BR6 in it | The manager and the owner | 122 minutes, about $3.13, cap $5 |
| The exam | The manager and the owner | About $3.72 to $4.11, cap $4.50 to $5 |

**The whole way from here: about $11.20.** The lab said no, so nothing of it was spent.
