# council-3: the council with two files, on the real files, one rented machine

**A plan, written on 25 December 2026 while the lab still trains. Nothing is launched, nothing is adopted, $0 so far. The kit isn't built:** it waits for the code of the two files (`../../two_files/PLAN.md` on `claude/better-reading-1`) and for the lab's word. What hangs on the lab stands on one page, `lab.json`, and `prepare.py lab` says what is missing there.

**Like you're five.** Our player has two brains: a careful one, and a greedy one that practised with bad players. A referee lets the greedy one out only against people who are surely bad and have already given money away. This job looks once, with the full-size brains, what that brings and what a clever cheat could steal. Only then we pay for an exam, and only for one.

**The question.** Three councils on the same cards. Which one of them, if any, goes into the one exam?

| | What it is | Its price |
| --- | --- | --- |
| **V0** | Today's best bot: `big-tree` with today's council | 0.06, as frozen |
| **V2** | The next council on `big-tree` alone | As in council-2: the higher of the strikes' price and the planner's |
| **W** | The lab's winner: the form S, T or V, with the second file FILE2 | Two prices, P and c, below |

FILE2 is a full-size file of the same tree and the same card tables as `big-tree`. It practised with weak players. It is trained first, with the kit of `claude/second-file-1`.

## Three things to decide before the training, not after

1. **With whom does FILE2 practise? This decides whether anybody can judge it.** A win over players whose makers sat at its practice table is no honest win. A file that practised with all four kinds is honest at one of our tables only (`gut`). With G and R it is honest at `learned`, the folk and `gut`; with T and D at `formula`, `amateur` and `gut`. **My advice: G and R, or T and D, whichever the lab prefers, and not all four.** G and R has one thing for it: the single real people stay honest. The job counts honest tables only, and refuses a file that has fewer than three.
   For the exam it matters too: its three weak kinds are `formula`, `amateur` and `learned`. With T and D two of them are honest, with G and R one, with all four none. The exam's rule doesn't change by that, but its card has to say it.
2. **BR6 against FILE2 alone comes before this job, not after.** It is the strongest attacker, and it may ask for a higher c than the three that play here. If its number comes later and c has to rise, W's tables here were played at the wrong price and are lost ($1 or more). It takes about 50 minutes, planned with the training.
3. **Does council-2 still run?** This job holds its whole question (V0 against V2 on `big-tree`). If FILE2 will be trained in any case, council-2 can be left out and $2.04 stay in the pocket. Then only its two river steps are missing, and they can ride along here (6 minutes, $0.15). If FILE2 is in doubt, council-2 goes first as planned.

## What the lab says goes onto one page

`lab.json`. While one of these is empty or doesn't fit, nothing can be launched, and `prepare.py lab` names it.

| Field | What it holds | What is refused |
| --- | --- | --- |
| `passed` | "yes" once the second reading's rule held | Everything else |
| `form` | S, T or V | Another letter |
| `next council` | V2's words | Words that the engine doesn't know |
| `practised with`, `p` | FILE2's kinds of weak players, and how often one sat there. For the page, and to know the honest tables | Fewer than three honest tables |
| `lab's c`, `lab's P` | The lab's prices. **They only stand beside ours:** the job works out both anew on the full-size files | Not a price |
| `file` | FILE2's name, run, size and checksum | A size far from `big-tree`'s 16.5 GB (the same tree and cards give the same size, whatever it practised with: seen on four lab files), or a checksum that isn't whole |
| `br6` | What BR6 wins from five FILE2 and from five `big-tree`, each with its error, **or the word "later"** | Empty. With "later" the job may run, but the answer can't be "exam" |
| `dearer` | Off, or one more pair of prices, c and P, higher than the rule's, for a second W on the same cards | More than one |

**When to use `dearer`:** if BR6's number isn't there yet. About 16 minutes and $0.41 more, and W's gain at a price that BR6 could ask for is known.

## The steps

| Step | What is played | Minutes | Limit | Price |
| --- | --- | --- | --- | --- |
| The machine | Start, three files (16.5, 16.5 and 5.9 GB), the build | 15 | | $0.39 |
| 1. `plain` | The known readings first. Then what `fcpa6`, `off6` and `trap6` win from five plain FILE2 and from five plain `big-tree`, 100,000 deals each, the same deals. **This sets c** | 7 | 14 | $0.18 |
| 2. `price` | 16 sessions of acting weak for each form. Strikes at five open councils: V0 and V2 as in council-2, W with all three attackers and on top of FILE2, **counted by the hand that is charged**. The payers, 600 sessions a way, once among councils that never open and once among five W. **This sets P, and checks both prices together** | 20 | 34 | $0.51 |
| 3. `trick` | What acting weak truly costs, and what the accounts hold after it, for all three | 10 | 18 | $0.26 |
| 4. `fresh` | Weak tables in chips, 800 sessions a kind: formula, amateur, learned, gut and single real people. The kinds of model that are related to the players sit out. V0, V2, W, and both plain files | 20 | 28 | $0.51 |
| 5. `strong` | One of ours among five strong strangers, 2,000 sessions, and 2,000 more of W and the plain file alone. Decision speed is read here | 13 | 20 | $0.33 |
| 6. `seats` | W and V0 at mixed tables (copies of ours and strangers, 1,500 sessions), and one strong stranger among five of ours (300) | 10 | 15 | $0.26 |
| 7. `exam-kinds` | The exam's three weak kinds as the exam seats them, 600 sessions a kind | 10 | 16 | $0.26 |
| The end | The last files, the clean-up | 3 | | $0.08 |
| **Together** | | **108** | | **$2.77** |

- **The cap of $4 can be kept honestly.** 108 minutes are $2.77. If every step ran into its limit, it would be 163 minutes and about $4.18, so the machine's own cap would end it at $4. That is why `exam-kinds` comes last: if it is missing, the answer is "not yet", never a wrong yes. With `dearer` it is 124 minutes and $3.18, with the river's steps too 130 and $3.34.
- **A form that fails its safety isn't played any further.** If W fails after step 3, the job goes on with V2 alone, and ends after about 85 minutes. If V2 fails too, it ends there, after about 55.
- **How sure are the minutes?** Steps 2 to 7 are council-2's figures, which are the third exam's 4.6, 5.2 and 26.7 core seconds a council and session, and 1.2 times as much for W (a guess). Step 1 comes from the second lab's times on 4 cores. **Nobody has timed a council with two files yet.** The dry run will, and then I correct this table.
- **Everything in chips.** council-2 plays its four weak kinds priced, that is, each change played out 60 times. With two files that works no longer: what the second file wins isn't a change of single moves. Chips cost a third of the time, and three to five times as many sessions fit in. One error for W less V2 is about 1.2 bb/100 over three honest kinds, estimated from the spreads of the earlier tables. So the 3 bb/100 of the rule below can be seen.

## How the prices are made

**c, what a hand of FILE2 costs each account.** The highest of these, rounded up to the next 0.005:

1. what the worst of `fcpa6`, `off6` and `trap6` wins more a hand from five FILE2 than from five `big-tree`, two errors on top, divided by 5 x 0.65;
2. the same from BR6's numbers, if they are there;
3. the lowest c at which somebody who plans a whole session stays under +5 bb/100 at the upper 95% bound, P and c together, whatever he pays with and however he strikes (`../../planner/TWO_MODES.md`, with full freedom).

If fewer hands are charged than are dealt, 1 counts by the charged hand. The code charges every hand that starts with the gate open, so the two should be the same. **Step 2 measures it and doesn't believe it.**

**P, what an open hand costs.** The highest of these, rounded up to the next 0.01: V2's own price from this very job (for the form T today's safe price, but not below 0.12); 0.19 for V; what a strike on top of FILE2 wins, divided by 5 x 0.65; and the planner's lowest P for both modes. The form S has no P.

**If no pair up to c = 0.15 and P = 0.50 holds, W is out,** and the page says so first.

**With BR6 "later"** the page says up to which win of BR6 this c is enough: 3.25 x c x 100 bb/100, two errors included. At c = 0.05 that is 16.

## How it is read

By a program that is written before the first counted hand. Its first line is one of these: **THE EXAM IS FOR W. THE EXAM IS FOR V2. NOBODY, today's bot stays. NOT YET,** and what is missing. In this order:

**A. Is it safe?** For W and V2 alike:

1. The prices hold: the planner's upper bound over a session is under +5 bb/100, both modes together.
2. The best trick on paper has its upper bound under +5.
3. Among five strong strangers it loses at most 0.4 bb/100 to the plain file in the same seat, and with two errors it isn't more than 1 behind.
4. In step 6 it is nowhere behind V0 by 2.5 errors.
5. Only for W: BR6 has spoken, and c covers it.

**B. Is W better than V2?** Over the honest kinds (at least three, plain mean): ahead by at least 3 bb/100 **and** by 2.5 errors, and at none of them behind V2 by 2.5 errors. That is the lab's own rule, on the real files.

**C. Is it better than today's bot?** W over its honest kinds, V2 over all five: ahead of V0 by 2.5 errors, and at none of the five kinds behind V0 by 2.5 errors.

**D. Would the exam adopt it?** One half or more, from steps 5, 6 and 7 together (next section).

W sits the exam if it passes A, B, C and D. If not, V2 does if it passes A, C and D. Else nobody. **There is no second try on other cards, and the not honest kinds are shown beside the others but never count for W.**

## The exam's own limit is tighter than the lab's

**This may be what decides about W, so it stands here before anybody trains.** The exam allows a loss of 0.75 among strong files, *with the error in it*. The more often FILE2 plays there, the further W and V0 lie apart in a session, and the larger that error is. By the fourth exam's own simulation, with a true lead of 6 at each weak kind:

| W and V0 lie apart among strong files, bb/100 a session | About so many hands with FILE2 there (my estimate) | No true loss there | 0.2 | 0.4 |
| --- | --- | --- | --- | --- |
| 7, as two councils do today | none | 0.98 | 0.88 | 0.44 |
| 10 | 2 of 100 | 0.87 | 0.56 | 0.17 |
| 14 | 6 of 100 | 0.52 | 0.22 | 0.05 |
| 21 | 16 of 100 | 0.17 | 0.06 | 0.01 |

- **So the lab's bar, "at most 0.4 lost among five strangers", isn't enough for the exam.** At 0.4 the exam says no more often than yes, whatever W wins from weak players. Under 0.2 and with FILE2 in at most 2 of 100 hands there it has a fair chance.
- **What the lab can look at now, for nothing:** in how many hands FILE2 plays among strong strangers. If that is more than about 5 of 100, W will most likely fail the exam by noise alone, and a higher c should be tried in the lab first, not here.
- More sessions help only a little: twice as many among strong files cost 11 minutes, but the other seating is the dear one (five councils think at one table, 50 of the exam's 146 minutes).
- **The launch's rule needs both.** `chances.py by-kind` takes the lead at the weak kinds only. For W it also has to take what steps 5 and 6 say about strong files, the loss and the spread. That is one more word in that program, built with this kit.

## What the exam's kit needs so that a council with two files can sit

One exam: the chosen one against today's bot, all rules as they are.

| What | Today | With W |
| --- | --- | --- |
| **Disk** | 140 GB for 75 GB of files | FILE2 is 16.5 GB more: **160 GB** (about 1 cent more) |
| **Memory** | About 75 GB of files, read only and shared, on a machine of 128 | About 91 GB. BR6 against R+ needs 24 GB beside them. It fits (110 GB are asked for), but with little room: **BR6 shouldn't play beside the big tables.** The kit's order already is so; a test should hold it |
| **Thinking time** | 146 minutes, $3.72, if the new council thinks as long as today's | 1.3 times as long: about 161 minutes with FILE2's download, **$4.11. The cap of $4.50 holds.** At 1.8 times it wouldn't. Step 5 here says which it is |
| **Sessions** | 600, 1,800 and 450 a table and test | The same. If the chance is under one half only because of the spread, more sessions among strong files is a decision for before the first judging hand |
| **The page's words** (`tools/exam/make_config.py`, `NEW_COUNCIL_MORE`) | No second file | Three words more: `second`, `second-pays`, `moves`. `second` names a file, so the kit has to fetch it, check it and put its path into the name. **That is the largest change, about 30 lines and their tests** |
| **The mark of the council's code** | `aca549b1900bbe93` | Another one, because the switch is new code. First the proof again that V0 and V2 play the same hands to the last byte (`../JOINED.md`, about 40 minutes on 4 cores), then the new mark |
| **The attackers** | They meet the council with empty notes, so they meet the plain file | The same. **So the exam says nothing about how FILE2 can be attacked.** Only this job and BR6 do |
| **The card** | Eight fixed sentences | Three more: what the attackers and BR6 win from FILE2 alone and what c is; in how many hands FILE2 played at each table; at which of the three weak kinds FILE2 isn't honest |
| **The seeds** | 1,316,722 to 1,316,724, untouched | The same. Nothing here opens them |

## Trade-offs

| Choice | What it may cost, bb/100 | What catches it |
| --- | --- | --- |
| **One full-size FILE2, one training** | Unknown, so more than 2. In the lab one training's luck was 1.3 at the attackers | The prices are worked out on this very file |
| Only one level p at full size | The lab's best level may not be the best at full size | Nobody. The rules here ask whether it is good enough, not whether it is the best |
| The 0.65 blinds for a blind paid are the lab's | A little too much or too little price | The planner's bound, which is worked out here |
| BR6 plays FILE2 in every hand, W only in some | On the safe side | |
| The planner is on paper | On the safe side: on paper the account opens whenever it is covered | The 40 live sessions of the lab |
| Real people don't adapt, no rake | Unknown | As in every test of ours |
| 100,000 deals an attacker, not 400,000 | c is about 0.004 higher than it had to be, so W wins a little less | On the safe side |

**Coverage.** Weak players of five kinds, three of them honest; strong strangers with other card tables; copies; attackers with bets off the menu. Not covered: an attacker who learns against the whole council, live. The outside bot sits only in the exam.

## The seeds

`council-3` in `docs/research/seeds.json`, **1,318,741 to 1,318,770:** the plain files' attackers 741; acting weak 742, its strikes 743, who calls everything 744, what acting weak costs 745, the payers 746 and 747; the five weak kinds' cards 748 to 752; strong strangers 753 and 754; mixed tables 755, the other seating 756; practice and the known readings 765 to 770, never counted; the rest held.
The players' seeds are chosen with the kit, from the tuning range and the folk's open tables. No judging seed, no sealed people, no held-out table. The council's programs take only seeds they know (`is_ours`), so this block goes in with the merge of the new code, before the mark is taken.

## What the new programs have to be able to do

For the session that builds the switch. If one of these is missing, a step here can't be played.

1. `strike` and `trap6`'s way in: W's five councils with FILE2, and in the rows, by deal, **which mode each council was in and whether the hand was charged.**
2. `warm --odds`: for each council also whether a hand of FILE2 is covered, not only an open one.
3. `planner`: the payers among five W, not only among councils that never open.
4. `room`, `lab`, `seats` and the exam's program: `second=` in a council's name with a path, and a count at each table of the hands with FILE2, open, both, and charged for nothing.
5. The speed of decisions with FILE2 apart from the others.

## What comes when

| What | Who | How long |
| --- | --- | --- |
| The lab's two readings | Others | Tonight |
| The code merged here, V0 and V2 proved the same, the new mark | This session | The proof runs about 40 minutes on 4 cores |
| The kit: steps, sums for two prices, the reader, tests | This session, after "TWO FILES: READY" | A copy of council-2's, changed |
| Its dry run with small files | This session | At least 20 minutes, on a free container |
| The independent look at this plan | A fresh session | Asked for: with the training ($6) and the exam ($4) the whole way costs more than $10 |
| Training FILE2, then BR6 on it | The manager and the owner | About $6 and $1.30 |
| This job | The manager and the owner | 108 minutes, about $2.77, cap $4 |
| The exam | The manager and the owner | About $3.72 to $4.11, cap $4.50 |

**The whole way from here: about $14,** and $2 more if council-2 runs too. If the lab says no, nothing of it is spent.
