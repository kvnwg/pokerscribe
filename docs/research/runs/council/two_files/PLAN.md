# Two files: a second strategy for hands against players who are surely not like us ($0)

**The plan, written on 25 December 2026, 18:32 UTC, before the switch was built and before any figure of it.** Nothing is launched and nothing is adopted by this.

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

1. **When.** At our first decision of a hand. The gate must say "surely unlike us" of everybody still in, by the notes and by what they did in this hand, against our strong file. Everybody's account must cover c. Then FILE2 plays the whole hand. Nobody who has folded comes back, so everybody we meet later was asked.
2. **What.** FILE2's moves are the home moves. The council's changes are made on top of them as today if the accounts also cover `pays=P`. When a move is priced for measuring, we play on by FILE2.
3. **What stays with the strong file:** the copies, the reading of hands, what is booked, and the hedge.
4. **The bill.** One account a player. A hand costs P if the council was open, or else c if FILE2 played. As today, **every hand that starts with the gate open and the account covering it is charged,** also if FILE2 then stays out because somebody else is still in. Otherwise an attacker would choose which hands are charged (`../planner/TWO_MODES.md` on `claude/outside-base-1`, point 1). I count how many hands are charged for nothing.
5. **Hands where only the council would be open** play as today, on the strong file.
6. **`moves=off` with `pays=P`** also charges P where the council would have been open. So it follows the same hands as the whole thing. Without `pays=` only c is charged.
7. **The attackers' way in** (`strategy.rs`) knows from the same function which file plays. So `fcpa6`, `trap6` and `off6` read both modes exactly.

## The three forms

| Form | Words | Account |
| --- | --- | --- |
| **S,** the switch alone | `moves=off` | c, credit 5 |
| **T,** today's rule and the switch | V0's words | P for V0 and c, credit 7.5 |
| **V,** the next council and the switch | V2's words (`agree=off&bluffs=agree&credit=5`) | P for V2 and c |

The manager asked for T and S beside V at 18:26 UTC, because V2 isn't better than today's council at formula, amateur and learned together (-1.0 ± 1.4).

## The prices, before any table

**c.** The higher one of two:

- what the worst of `fcpa6`, `off6` and `trap6` wins more a hand from five plain FILE2 than from five strong files, two errors on top, divided by 5 x 0.65;
- the lowest c for which somebody who plans a whole session has an upper 95% bound under +5 bb/100, P and c together (`../planner/read.py`, `modes`).

For `a10` the first is about (0.137 + 0.028) / 3.25 = 0.05, and the second about 0.035. The first one is the harder, and it also covers a table where we sit alone and FILE2 plays nearly every hand.

**P.** Strikes at five councils that are open and play on FILE2, with notes from a session of acting weak, on the deals of the strikes at five strong files. P is the lowest cent for which the planner's upper bound over both modes is under +5. It is never below 0.19 for V and 0.12 for T, and never lets an attacker get more than 0.65 blinds for a blind paid, which is V2's own figure.

*One choice of mine:* V2's 0.65 holds no error. So for P the errors are in the planner's bound, and the 0.65 is read in the middle. For c the two errors go on top, as ordered.

**Each file has prices of its own,** and a gain counts at the price of the file it was read on.

## The files and the honest tables

A file or a model that knows the makers of a table sits out there.

| Table | FILE2 | The council's models |
| --- | --- | --- |
| formula | `td` | T, D, R |
| amateur | `td` | G, T, D |
| learned | `gr` | G, R |
| folk | `gr` | All four |
| gut | `a` | All four |

Three levels: 0.1, 0.2 and 0.4 of the seats were weak in practice (`BOLDER.md` on `claude/weak-seats-1`). Three forms times three levels are nine candidates.

## The first reading: which candidate

On the first lab's files (20 card groups, 12 minutes a training), at **formula, amateur, learned and folk**. `gut` has been used up for choosing, so nobody looks at it before the candidate stands.

1. **The switch in chips.** All forms with `moves=off` at their own prices, the strong file, and FILE2 in every hand as the ceiling. Same seat, same cards. Enough sessions for an error under 1 bb/100 a kind.
2. **The council's changes, priced.** V, T, V2 and today's council V0, each change played out 60 times against the very players at the table, from the home of that hand.
3. **A form's gain over V2** is its switch in chips, plus its priced changes, minus V2's priced changes. The two parts come from different sessions, so their errors add as squares. The chips really won by V and T stand beside it as a check.
4. **Shares:** hands in each mode, hands charged for nothing, by kind of table.
5. **Strong tables** for the candidate: one of ours among five strangers, among five copies of the strong file, and in a mixed seating; and a stranger among five of ours. How often FILE2 plays there, and what it costs.

**The candidate is the one with the largest mean gain at the four kinds among those inside both safety lines** (the planner's bound, and at most 0.4 bb/100 lost among five strangers). The best of nine is always a little too good. That is what the second reading is for.

## The second reading: the rule

One candidate, fresh cards and fresh players, prices worked out anew. Where there are files from other trainings (`SECOND_LAB.md`), on those. Read once.

**The idea goes on if all of this holds:**

1. it is ahead of V2 by at least 3 bb/100, and by 2.5 errors, in the mean of the five kinds;
2. at no kind it is behind V2 by 2.5 errors;
3. the planner's upper bound over both modes is under +5 bb/100;
4. one of ours among five strong strangers loses at most 0.4 bb/100 to the strong file in the same seat.

**Reported beside it, no rule:** the same against today's council V0; thinking time.

If the first reading leaves no candidate that is ahead of V2 at all, it stops there.

## What else could go wrong

| Danger | Why | How it is seen |
| --- | --- | --- |
| **Strong strangers get FILE2 too, and often** | The gate only knows our own copies. A strong player who isn't one is "surely unlike us" after some hands. V2 is safe from them because 0.19 a hand is a lot to pay. c is a quarter of that, and what a stranger is booked a hand nobody has looked at | Strong tables, with the share of hands and what each stranger is booked. This is my biggest worry |
| **Our own copies and an exam's seating** | With several of ours at the table FILE2 plays only once the copies have folded | The mixed seating, with shares |
| **An attacker who chooses hands** | FILE2 may start in few hands, and those may be the dear ones | Every hand is charged that starts with the gate open. Strikes at live modes, not only at plain FILE2 |
| **The council's changes on top of FILE2** | Its strike was measured on the strong file. On a looser file it may be worth more | Strikes on top of FILE2 set P |
| **Booking** | FILE2 plays more hands, so other cards are shown and booked | The payers sit with councils in both modes. Booked a hand is counted at every table |
| **The hedge** | It weighs a change against copies of the strong file, although FILE2 plays our hand | In the priced figures |
| **We sit alone with weak players and one attacker** | FILE2 then plays in most hands with more people still in, and only one price a hand is paid | c covers a fifth of what five FILE2 lose. Checked once with the program for a lone council (`lone`) |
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

The weak players: 1,316,633 of the exam's tuning range for the first reading and 1,316,628 for the second. Both were only used for small runs of attackers so far. The folk's open people of 1,317,854 and 1,317,856, which nobody has used. No judging seed, no sealed people, no held-out table.
