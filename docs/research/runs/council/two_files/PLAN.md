# Two files: a second strategy for hands against players who are surely not like us ($0)

**The plan, written on 25 December 2026, 18:32 UTC, before the switch was built. Changed at 19:20 UTC after an outside review, still before any figure** (list at the end). Nothing is launched and nothing is adopted by this.

**Where it stands, 19:20 UTC:** the switch is built and tested, and every old name plays its very hands. The script runs through on practice files up to the strikes. **READY is expected at about 20:15 UTC,** with the new rule for our own copies in it. No figure has been read.

**Like you're five.** We have two brains for one player. One is careful. The other has practised with bad players: it takes more money from them, but a clever player can trick it. A referee decides at the start of each hand which brain plays. The second one plays only if everybody still in is surely not like us and has already given money away.

**Where it lies.** The manager asked for the branch `claude/two-files-1`. My session may push only to `claude/better-reading-1`, so it is there. The work before it (big bets, huge bets) ends at commit `730f9abf5`.

## The question

A file that practised with weak players (`a10`, `claude/weak-seats-1`) wins 11.9 ± 0.4 bb/100 more at weak tables it never met, and 11.3 ± 1.1 of that is left with the council on top of both files. As our only file it failed, because attackers win more from it: `fcpa6` 7.5 ± 1.4 and `off6` 13.7 ± 1.4 bb/100.

**Does it pay to take that file only for hands against players who are surely unlike us and have paid for it?**

## What is built

New words in a council's name. All are off by default, and a test holds that every old name plays the very same hands.

| Word | What it does |
| --- | --- |
| `second=FILE2` | The practised file. Same card groups as our strong file |
| `second-pays=c` | What a hand of it costs each player's account, in big blinds, for each of us (as `pays=`) |
| `moves=off` | The council keeps its notes and accounts and chooses the file, but never changes a move |

1. **When.** At our first decision of a hand. The gate must say "surely unlike us" of everybody still in, by the notes and by what they did in this hand. Everybody's account must cover c. Then FILE2 plays the whole hand. Nobody who has folded comes back, so everybody we meet later was asked.
   **Who is "maybe one of us"** *(changed)*: whoever one of three guesses explains well enough: always our strong file, always FILE2, or a switcher who takes either with one half in each hand. A player is unlike us only if he is surely unlike each of the three. This counts for the gate and for the price, in every name with a second file. So our own copies go on counting each other when they play FILE2.
2. **What.** FILE2's moves are the home moves. The council's changes are made on top of them as today if the accounts also cover `pays=P`. When a move is priced for measuring, we play on by FILE2.
3. **What stays with the strong file:** the copies in the play-outs, the reading of hands, what is booked, and the hedge.
4. **The bill.** One account a player. A hand costs P if the council was open, or else c if FILE2 played. As today, **every hand that starts with the gate open and the account covering it is charged,** also if FILE2 then stays out because somebody else is still in. Otherwise an attacker would choose which hands are charged (`../planner/TWO_MODES.md` on `claude/outside-base-1`, point 1). I count how many hands are charged for nothing.
5. **Hands where only the council would be open** play as today, on the strong file.
6. **`moves=off` with `pays=P`** also charges P where the council would have been open. So it follows the same hands as the whole thing. Without `pays=` only c is charged.
7. **The attackers' way in** (`strategy.rs`) knows from the same function which file plays. So `fcpa6`, `trap6` and `off6` read both modes exactly.

## The forms

| Form | Words | Account | Without the second file |
| --- | --- | --- | --- |
| **T,** today's rule and the switch | V0's words | P for V0, at least 0.12, and c. Credit 7.5 | today's words at the same P |
| **V,** the next council and the switch | V2's words (`agree=off&bluffs=agree&credit=5`) | P for V2, at least 0.20 *(was 0.19)*, and c | V2 at the same P |
| S, the switch alone. **A figure, no candidate** *(changed)* | `moves=off` | c, credit 5 | the strong file |

**The yardstick is today's bot** *(changed)*: V0 at 0.06 on the strong file. V2 lost 4.4 ± 1.3 to it at the amateurs in the exam's own seating, so V2 alone won't sit an exam.

## The prices, before any table

**c** *(changed)*. The higher one of two:

- (what the worst of `fcpa6`, `off6` and `trap6` wins more a hand from five plain FILE2 than from five strong files, two errors on top) / 3.25, **plus** (what that attacker is booked a hand at five FILE2, less what it is booked at five strong files, not below 0) / 5. Both on the same deals;
- the lowest c for which somebody who plans a whole session has an upper 95% bound under +5 bb/100, P and c together (`../planner/read.py`). What a strike itself books is taken off the price there.

3.25 is 5 x 0.65: an attacker may get 0.65 blinds for a blind paid, which is V2's own figure. The first one is the harder. It also covers a table where we sit alone and FILE2 plays nearly every hand.

**P.** Strikes at five councils that are open and play on FILE2, with notes from a session of acting weak, on the deals of the strikes at five strong files. P is the lowest cent for which the planner's upper bound over both modes is under +5. It is never below the floor in the table, and never below (the strike, in the middle) / 3.25 + (booked more in it) / 5.

*One choice of mine:* V2's 0.65 holds no error. So for P the errors are in the planner's bound, and the 0.65 is read in the middle. For c the two errors go on top, as ordered.

**Each file has prices of its own,** and a gain counts at the price of the file it was read on. **Beside every price stands its room:** how deep a hole c covers, against the one that was measured.

## The files and the honest tables

A file or a model that knows the makers of a table sits out there.

| Table | FILE2 | The council's models |
| --- | --- | --- |
| formula | `td` | T, D, R |
| amateur | `td` | G, T, D |
| learned | `gr` | G, R |
| folk | `gr` | All four |
| gut | `a` | All four |

Three levels: 0.1, 0.2 and 0.4 of the seats were weak in practice (`BOLDER.md` on `claude/weak-seats-1`). T and V at 0.1 and 0.2 first, 0.4 after if there is time.

## The first reading: which level for T, and which for V

On the first lab's kind of files (20 card groups, 12 minutes a training), at **formula, amateur, learned and folk**. `gut` has been used up for choosing, so nobody looks at it before the candidates stand.

1. **The switch in chips.** T, V and S with `moves=off` at their own prices, the strong file, and FILE2 in every hand as the ceiling. Same seat, same cards. Enough sessions for an error under 1 bb/100 a kind.
2. **The council's changes, priced.** T and V, the same two without the second file, and today's bot. Each change is played out 60 times against the very players at the table, from the home of that hand.
3. **A form's gain** is its switch in chips, plus its priced changes, minus the other one's priced changes. The two parts come from different sessions, so their errors add as squares. The chips really won stand beside it as a check.
4. **Shares:** hands in each mode, hands charged for nothing, by kind of table.
5. **Strong tables:** how often FILE2 plays among five strangers, five copies of the strong file, and in a mixed seating.

**T and V go on, each at the level with the largest mean gain over today's bot at the four kinds among those inside the safety lines** (c, d and e below). The best of several is always a little too good. That is what the second reading is for.

*If a level fails only line d and would else be the best,* one surer gate for FILE2 is tried: 99% instead of 95% (`second-gate=0.99`). Nothing else is tried.

## The second reading: the rule *(changed)*

Both candidates, fresh cards and fresh players, prices worked out anew. Where there are files from other trainings (`SECOND_LAB.md`), on those. Read once. **A candidate passes if all of this holds:**

| | Line |
| --- | --- |
| a | Minus **today's bot**, mean of the five kinds: at least +3 bb/100 and 2.5 errors, and at no kind behind it by 2.5 errors |
| b | Minus **the same council without the second file**, same mean: at least +3 bb/100 and 2.5 errors. So the second file pays for its own training |
| c | The planner's upper bound over both modes is under +5 bb/100, with what a strike books inside |
| d | Among five strong strangers: what FILE2 loses in **every** hand (exact, 400,000 deals) times the share of hands it plays there (100 to 200 sessions) is at most 0.4 bb/100, for the worst file the candidate uses |
| e | One FILE2 alone with weak players and an attacker loses at most 0.06 blinds a hand more to `fcpa6` and to `off6` than one strong file |
| f | In the exam's own seating (all four kinds of model sit, the exam's three kinds, FILE2 practised with all four) minus today's bot: `chances.py by-kind` says one half or more |

If both pass, the one with the better chance in f goes on. If they lie within two errors of each other there, T.

**Why d is a product.** Two councils differ by 25 to 57 bb/100 in one session. To see 0.4 in chips would take 25,000 sessions.

**Reported beside it, no rule:** the same against V2; S; thinking time.

If the first reading leaves no level that is ahead of today's bot at all, it stops there.

## What else could go wrong

| Danger | Why | How it is seen |
| --- | --- | --- |
| **Strong strangers get FILE2 too, and often** | The gate only knows our own copies. A strong player who isn't one is "surely unlike us" after some hands. V2 is safe from them because 0.19 a hand is a lot to pay. c is a quarter of that, and what a stranger is booked a hand nobody has looked at | Strong tables, with the share of hands and what each stranger is booked. This is my biggest worry |
| **Our own copies and an exam's seating** | With several of ours at the table FILE2 plays only once the copies have folded | The rule for "maybe one of us" above, and a test: two of ours and four weak players, 300 hands. Neither may be "surely unlike us" to the other at the end in more than 5% of the sessions |
| **An attacker who chooses hands** | FILE2 may start in few hands, and those may be the dear ones | Every hand is charged that starts with the gate open. Strikes at live modes, not only at plain FILE2 |
| **The council's changes on top of FILE2** | Its strike was measured on the strong file. On a looser file it may be worth more | Strikes on top of FILE2 set P |
| **The strike pays for itself** | A gift is counted against people who play the strong file. Against FILE2 the same move can be right. Then the attacker wins chips and is booked a gift for it | What is booked more goes into c and P |
| **Booking** | FILE2 plays more hands, so other cards are shown and booked | Booked a hand is counted at every table. The payers' own sessions sit with councils that never open, as for V2's price |
| **The hedge** | It weighs a change against copies of the strong file, although FILE2 plays our hand | In the priced figures |
| **We sit alone with weak players and one attacker** | FILE2 then plays in most hands with more people still in, and only one price a hand is paid | Line e, with `lone` |
| **A deeper hole that these three attackers miss** | They are fixed programs. A learned one finds more | Only BR6 at full size, below |
| **Small files** | 20 card groups and 12 minutes. A full-size file may gain and pay otherwise | The second lab, then a full-size training |
| **Luck of the training** | 0.3 bb/100 at weak tables and 1.3 at attackers for one file | The second reading on other trainings |

## Trade-offs (safeguard 1)

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| FILE2 keeps the hand even if the gate shuts later in it | A strong player who acted oddly once meets it for a hand | Strong tables |
| Every hand that starts open is charged, also where FILE2 stays out | Some gain at weak tables | Counted; it is on the safe side |
| Gains are added up from two sets of sessions | A little error if the accounts run otherwise with the changes made | The chips really won, beside it |
| `gut` isn't seen before the candidate stands | The candidate may be bad there | The second reading |
| `wide-T` and BR6 don't set the prices here | A deeper hole stays unseen | Below |

## Before anything of this goes to an exam (not now)

- **BR6, the strongest learned attacker, has to set FILE2's price at full size.** It can only run on a plain file, so on FILE2 alone in every hand.
- **A full-size FILE2 costs one more training, about $6.** That needs the owner's yes.
- `gut` and `folk` count in this rule. How the exam counts them isn't settled.

## Seeds

1,318,651 to 1,318,700 (`docs/research/seeds.json`, `council-two-files`).

| Seeds | Use |
| --- | --- |
| 1,318,651 | Acting weak, for the notes of the strikes |
| 1,318,652 | The strikes' deals |
| 1,318,653 | The ways of paying |
| 1,318,654 to 1,318,657 | First reading, the switch in chips: formula, amateur, learned, folk |
| 1,318,658 to 1,318,661 | First reading, priced: the same order |
| 1,318,662 to 1,318,664 | Strong tables: strangers, copies, mixed |
| 1,318,665 | A lone council |
| 1,318,671 to 1,318,685 | Second reading: acting weak, strikes, ways of paying; chips at the five kinds (674 to 678), priced (679 to 683), strong tables (684, 685) |
| 1,318,691 to 1,318,700 | Practice and speed, never counted |
| The rest | Held |

The exam's own seating plays 1,318,666 to 1,318,668 in the first reading and 1,318,686 to 1,318,688 in the second. The test with two of ours: 1,318,669.

The weak players: 1,316,633 of the exam's tuning range for the first reading and 1,316,628 for the second. Both were only used for small runs of attackers so far. The folk's open people of 1,317,854 and 1,317,856, which nobody has used. No judging seed, no sealed people, no held-out table.

## What changed at 19:20 UTC, and why

All of it before the first figure. The review is `../planner/TWO_FILES_REVIEW.md` on `claude/outside-base-1`. The manager decided.

| Change | Why |
| --- | --- |
| "Maybe one of us" is judged by both files | Copies that play FILE2 would have looked strange to each other. The price would have fallen from 5c to c |
| What a strike books goes into c and P. P for V is at least 0.20 | The attacker was paid for the strike |
| Today's bot is the yardstick, not V2 | V2 is behind it at the amateurs in the exam's seating |
| S is no candidate. T and V both go to the second reading | S has no council, so it can't win at `gut` |
| Line b, the second file against the same council without it | A full-size FILE2 costs a training |
| Lines d and e have figures that can be read | 0.4 can't be seen in chips |
| Line f, the exam's own seating | It says whether an exam would see the gain |

**My choice in the first one:** the review and the manager suggested the sum of the three guesses with equal starting weight. I take the best of the three instead, each with full weight. The sum would give our strong file only a third of its weight, and a player whom only the strong file explains would pass the gate more easily than today. With the best of three nobody does.
