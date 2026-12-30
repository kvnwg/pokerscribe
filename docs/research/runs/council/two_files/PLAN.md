# Two files: a second strategy for hands against players who are surely not like us ($0)

**The plan, written on 25 December 2026, 18:32 UTC, before the switch was built. The rule was changed at 19:20 and at 20:32 UTC, both times after an outside review and before any figure** (list at the end). Nothing is launched and nothing is adopted by this.

> **THE ANSWER, 23:22 UTC: NO.** [`README.md`](README.md)

> **TWO FILES, ONE READING, 21:20 UTC.** The owner asks for speed. So there is one reading instead of two, with two files fixed in advance: `gr10` and `td20`. This was decided at 21:06 UTC, **before anybody had seen a figure of the switch.** 
>
> **One command a machine.** It builds, plays today's bot, waits for the prices, plays the rest on the same cards and packs the rows. Machines 2 and 4 can start now.
>
> ```
> git fetch origin claude/better-reading-1 && git worktree add --detach ~/two-switch FETCH_HEAD && cd ~/two-switch
> ME=M4 nohup bash docs/research/runs/council/two_files/two_files.sh all > ~/two.txt 2>&1 &
> ```
>
> `ME` is `M4`, `M2`, `M5`, `M1` or `kgx9z`. Machines 1 and 5 have their own base: `ME=M5 MWI=/path/mwi-1.bps K60=/path/k60 ...`. Nobody opens a row before everything is played.

**Like you're five.** We have two brains for one player. One is careful. The other has practised with bad players: it takes more money from them, but a clever player can trick it. A referee decides at the start of each hand which brain plays. The second one plays only if everybody still in is surely not like us and has already given money away.

**Where it lies.** The manager asked for the branch `claude/two-files-1`. My session may push only to `claude/better-reading-1`, so it is there.

## The question

A file that practised with weak players wins 6 to 33 bb/100 more at weak tables whose makers it never met (`BOLDER.md` on `claude/weak-seats-1`). As our only file it fails, because attackers win up to 36 bb/100 more from it.

**Does it pay to take that file only for hands against players who are surely unlike us and have paid for it?**

## What is built

New words in a council's name. All are off by default, and a test holds that every old name plays the very same hands.

| Word | What it does |
| --- | --- |
| `second=FILE2` | The practised file. Same card groups as our strong file |
| `second-pays=c` | What a hand of it costs each player's account, in big blinds, for each of us (as `pays=`) |
| `second-gate=0.99` | The second file asks to be surer than 95% that a player is unlike us |
| `moves=off` | The council keeps its notes and accounts and chooses the file, but never changes a move |

1. **When.** At our first decision of a hand. The gate must say "surely unlike us" of everybody still in, by the notes and by what they did in this hand. Everybody's account must cover c. Then FILE2 plays the whole hand. Nobody who has folded comes back, so everybody we meet later was asked.
   **Who is "maybe one of us":** whoever one of three guesses explains well enough: always our strong file, always FILE2, or a switcher who takes either with one half in each hand. A player is unlike us only if he is surely unlike each of the three. This counts for the gate and for the price, in every name with a second file.
2. **What.** FILE2's moves are the home moves. The council's changes are made on top of them as today if the accounts also cover `pays=P`.
3. **What stays with the strong file:** the copies in the play-outs, the reading of hands, what is booked, and the hedge.
4. **The bill.** One account a player. A hand costs P if the council was open, or else c if FILE2 played. As today, every hand that starts with the gate open and the account covering it is charged, also if FILE2 then stays out because somebody else is still in. Otherwise an attacker would choose which hands are charged.
5. **The attackers' way in** (`strategy.rs`) knows from the same function which file plays. So `fcpa6`, `trap6` and `off6` read both modes exactly.

## The candidates

A candidate is a form with **one** file, because we could train only one.

| Form | Words |
| --- | --- |
| **T,** today's rule and the switch | `credit=7.5`, P and c |
| **V,** the next council and the switch | `agree=off&bluffs=agree&credit=5`, P and c |

| File | Practised with | Its honest tables | The other two are related |
| --- | --- | --- | --- |
| `gr` | Formula players and amateurs | learned, folk, gut | formula, amateur |
| `td` | Learned types and doubles of real people | formula, amateur, gut | learned, folk |

- **Levels:** 0.1 and 0.2 of the seats were weak in practice (`gr10`, `gr20`, `td10`, `td20`). 0.4 after that, if there is time.
- At each table the council does without the models that know the makers of its players: T, D, R at formula; G, T, D at amateur; G, R at learned; all four at folk and gut.
- **Nothing is called strength from a related table.** The reading marks them.

**The other arms on the same cards:** our strong file; **today's bot** (T's words at P 0.06, no second file); and **V2=,** V's words without a second file at the lowest P that is as safe as today's bot. V2= is line b for V and a figure of its own. For T, the same council without a second file at the same safety is today's bot itself.

## The prices: as safe as today's bot *(changed)*

One program says how much more somebody wins who plans a whole session around our accounts: he acts weak or pays on purpose, saves up, and strikes in whichever of the two modes pays better (`../planner/read.py`, full freedom, upper 95% bound).

**The price of a candidate is the lowest pair (P, c) at which he wins no more than from today's bot:** in the middle, with the attacker who suits him best, and at the upper bound, attacker by attacker. Same program, same ways of paying, strikes of the same size, and what a strike itself is booked is inside for both. First the lowest P in whole cents for which any c up to P holds, then the lowest c in whole cents.

| What goes in | Where it comes from |
| --- | --- |
| What an open hand wins the attacker | `trap6` and `off6` against five open councils, minus the same against five strong files on the same deals. The worse one counts |
| What a hand of FILE2 alone wins him | `fcpa6`, `off6` and `trap6` against five plain FILE2, minus five strong files, 100,000 deals. The worst one counts |
| What each is booked more | The same strikes, by our own accounts |
| What paying on purpose costs | Three ways of paying: what they give up from 600 earlier sessions, what they are booked from 60 here |

**Beside each pair** stands the pair that would bring the bound under +5. That was the old line, and today's bot is over it. So a candidate that passes here is as safe as today's bot and no safer.

*A shortcut:* an open hand on top of FILE2 isn't struck before the prices. It is taken as the open council's strike plus the plain file's, with both errors. For line c it is measured, on the same deals.

## What a table measures *(changed)*

**The switch is priced like the council's moves.** At our first decision of every hand that FILE2 plays, the whole hand is played 60 times by each file, against the very players and cards at the table. The council's changes are priced as always, from the home of that hand. The two together are all that an arm wins more than our strong file, without most of the luck: in a try-out the switch had an error of 2.4 bb/100 after 16 sessions, where chips needed about 100. The chips really won stand beside it.

## The one reading *(21:20 UTC, in place of the first and the second)*

**Four candidates:** `T:gr10`, `V:gr10`, `T:td20`, `V:td20`. `gr20` loses 8 to 10 among strong strangers, so line f would stop it, and `td10` wins half of `td20`. Both levels were chosen from the plain files' figures alone.

**All machines play this one reading, each its own sessions,** so no two share a hand. Files of both labs count together. Every difference is taken on one machine, on the same cards, and then pooled by session. The machines' own figures stand beside it.

| Machine | Files | Honest tables, blocks of 20 | Related tables | Strangers | The exam's seating |
| --- | --- | --- | --- | --- | --- |
| ...kgx9z | `gr10`, `td20`, first lab | 20, 21 | 20 to 22 | | |
| M4 | `gr10` | 0 to 3 | | 0 to 5 | |
| M5 | `gr10`, second training | 4 to 6 | | | 0 to 3 |
| M2 | `td20` | 10 to 13 | | 10 to 15 | |
| M1 | `td20`, second training | 14 to 16 | | | 10 to 13 |
| **Each file together** | | **180 sessions a kind** | **60** | **120** | **80 a kind** |

- Today's bot and V2= play on all those cards too.
- **Strong strangers:** 80 of the 120 sessions against five of the outside bot, 40 against strangers of our own making, because those hardly ever meet the second file (the review of 21:19 UTC). Line f takes everything a candidate wins or loses there, not only the second file's part.
- **Prices:** the shortcut for everybody (the open council's strike plus the plain file's, both errors in), from the strikes played here, the same on every machine. What attackers win from five plain files is the first lab's figure; it is the higher one of the two labs.
- **The prices (21:58 UTC, `prices.txt`), blinds a hand:**

  | | P | c |
  | --- | --- | --- |
  | Today's bot | 0.06 | |
  | V2= | 0.16 | |
  | T with `gr10` | 0.11 | 0.05 |
  | T with `td20` | 0.11 | 0.04 |
  | V with `gr10` | 0.20 | 0.06 |
  | V with `td20` | 0.20 | 0.04 |

- **A hole I closed at 21:55 UTC, before anybody played with a price.** My few strikes made today's bot look worse than it is (an upper bound of +25.8 instead of about +14), and that would have made every candidate too cheap. So now: (1) what was measured before with more sessions counts too (`known.txt`); (2) a candidate has to be as safe **in the middle** as well, against the attacker who suits him best, and not only at the upper bound. By that today's bot gives a planner +8.1 (+14.5).
- **Line c at the end:** the candidates' own strikes are played beside the tables. If one asks for a higher price than was played, that candidate is played again at its price before anything is read.
- **Line e (22:55 UTC, to save the owner time; no row of it is played yet):** 24,000 deals a file. Machine 5 plays `gr10`, ...KidQF's machine `td20`, each with its own files. One command where the rest was played, with the same variables as before:

  ```
  ME=M5 FILES=gr10 LONE=24000 bash docs/research/runs/council/two_files/two_files.sh lone share
  ```

  My machine plays the strikes until about 23:20 and then whatever of line e isn't there.
- `gut` is played like the others.
- **The holes I see.** Each training is one draw of luck, and the errors hold only the luck of the cards. Two or three trainings a file stand beside each other; if they disagree by more than their errors, I say so. And with four candidates the best one's figure is a little too good.

## The rule

Read once, when everything is played. **A candidate passes if all of this holds:**

| | Line |
| --- | --- |
| a | Minus **today's bot,** plain mean of its file's three honest kinds: at least +3 bb/100 and 2.5 errors. At no kind of all five, related or not, behind it by 2.5 errors |
| b | Minus **the same council without the second file at the same safety,** same mean: at least +3 bb/100 and 2.5 errors. For T this is line a |
| c | As safe as today's bot against somebody who plans a session (see the prices), by strikes at its own open councils |
| d | Among five strong strangers: what FILE2 loses in **every** hand (exact, 400,000 deals) times the share of hands it plays there is at most 0.4 bb/100 |
| e | One FILE2 alone with weak players and an attacker loses at most 0.06 blinds a hand more to `fcpa6` and to `off6` than one strong file. `trap6` too |
| f | The exam's own seating (all four kinds of model sit; formula, amateur, learned) minus today's bot: `chances.py by-kind`, with the strong side in it (`strong=` is everything it wins or loses among strong strangers, `strong-apart=` the spread of a session there), says one half or more |

- **If more than one passes:** the better chance in f. Within two errors there, the larger honest gain in b. Still level: T.
- **Line f beside its figure:** `gr` is honest at learned only, `td` at formula and amateur.
- Reported beside it, no rule: V2= against today's bot; how much of a strong stranger's hands FILE2 plays; thinking time.

## What else could go wrong

| Danger | Why | How it is seen |
| --- | --- | --- |
| **P empties the account that FILE2 lives on** | In V nearly every hand of FILE2 costs P. On paper FILE2 then plays 4 to 31% of the hands (`../planner/TWO_FILES_REVIEW.md`) | The share and the paper figure, after the first block |
| **Strong strangers get FILE2 too** | The gate only knows our own copies. A strong player who isn't one is "surely unlike us" after some hands | Strong tables, line d, and the strong side of f |
| **FILE2 looks like a weak player** | Whoever plays like FILE2 is "maybe one of us" now. So weak players pass the gate later | The share of hands, by kind |
| **Our own copies lose each other** | They would open to each other, and the price would fall from 5c to c | Two of ours and four weak players, 300 hands: neither may be "surely unlike us" to the other at the end in more than 5% of the sessions. ...KidQF played it (`../planner/two_files_review/mates.txt` on `claude/outside-base-1`): with a 0.2 file 2 of 80 lose each other under the old rule, so the rule "one of us if either file explains him" stays |
| **An attacker who chooses hands** | FILE2 may start in few hands, and those may be the dear ones | Every hand is charged that starts with the gate open. Strikes at live modes |
| **The strike pays for itself** | A gift is counted against people who play the strong file. Against FILE2 the same move can be right | What a strike is booked is inside the prices |
| **We sit alone with weak players and one attacker** | FILE2 then plays in most hands with more people still in, and only one price a hand is paid | Line e |
| **A deeper hole that these three attackers miss** | They are fixed programs. A learned one finds more | Only BR6 at full size, below |
| **Luck of the training, small files** | 20 card groups and 12 minutes | The second lab |

## Trade-offs (safeguard 1)

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| FILE2 keeps the hand even if the gate shuts later in it | A strong player who acted oddly once meets it for a hand | Strong tables |
| Every hand that starts open is charged, also where FILE2 stays out | Some gain at weak tables | Counted; it is on the safe side |
| As safe as today's bot, not under +5 | An attacker who plans may win up to today's bound, about +11 | The pair for +5 stands beside every price |
| Added strikes for the prices | A wrong price | Line c, measured at the candidates' own open councils |
| One reading, and the levels chosen without it | The better level may be another one | Nothing in this test. `gr20` and `td10` can be tried later |

## Before anything of this goes to an exam (not now)

- **BR6, the strongest learned attacker, has to set FILE2's price at full size.** It can only run on a plain file, so on FILE2 alone in every hand.
- **A full-size FILE2 costs one more training, about $6.** That needs the owner's yes.
- `gut` and `folk` count in this rule. How the exam counts them isn't settled.

## Seeds

1,318,651 to 1,318,700 (`docs/research/seeds.json`, `council-two-files`).

| Seeds | Use |
| --- | --- |
| 1,318,651 to 1,318,653 | The strikes: acting weak, the deals, the ways of paying |
| 1,318,658 to 1,318,662 | Today's bot at the first plan's tables (one machine). Thrown away unread |
| 1,318,679 to 1,318,683 | The tables: formula, amateur, learned, folk, `gut` |
| 1,318,684 and 1,318,685 | Strangers, line e |
| 1,318,686 to 1,318,688 | The exam's own seating |
| 1,318,691 to 1,318,700 | Practice and speed, never counted |
| The rest | Held |

The weak players: 1,316,628 of the exam's tuning range, only used for small runs of attackers so far. The folk's open people of 1,317,856, which nobody has used. No judging seed, no sealed people, no held-out table.

## What changed, and why

All of it before the first figure. The reviews are in `../planner/TWO_FILES_REVIEW.md`. The manager decided.

| Time | Change | Why |
| --- | --- | --- |
| 19:20 | "Maybe one of us" is judged by both files | Copies that play FILE2 would have looked strange to each other |
| 19:20 | What a strike books counts | The attacker was paid for the strike |
| 19:20 | Today's bot is the yardstick, not V2 | V2 is behind it at the amateurs in the exam's seating |
| 19:20 | The switch alone (S) is no candidate | It has no council, so it can't win at `gut` |
| 19:20 | Lines d, e and f | They can be read, and f says whether an exam would see the gain |
| 20:32 | A candidate has one file, and a and b are read at its three honest kinds | We can train only one |
| 20:32 | The `a` files, which practised with all four kinds, are out | Only `gut` is honest for them |
| 20:32 | **Line c: as safe as today's bot, not under +5.** The floors of 0.12 and 0.20 are gone, and P and c come from the planner alone | The candidates had to be twice as safe as the bot they are compared with, and that alone cost T 3.6 |
| 20:32 | The strong side counts in f | The exam's strong files are its tighter limit |
| 20:32 | The switch is priced, not counted in chips *(my choice)* | A sixth of the sessions gives the same error |
| 21:06 | **One reading instead of two, `gr10` and `td20` only, on six machines** | The owner asks for speed. The levels come from the plain files' figures |
| 21:19 | 80 of 120 sessions among strangers against the outside bot | Strangers of our own making hardly ever meet the second file |
| 21:19 | Line f takes everything a candidate wins or loses among strong strangers | V's own changes may cost something there too |
| 21:06 | `trap6` strikes in line e too. Beside it, no rule: one account alone, and new names | Somebody who sits with one of ours alone pays once, not five times |
| 22:10 | The figures on new names come from `../planner/EQUAL_SAFETY.md` on `claude/outside-base-1` (40 councils), not from my reader (10). For one account alone a strike is worth what `claude/cheaper-safety-1` measured there, not a fifth of five | Both stand beside the result and are no rule. No figure of the reading was seen |
| 22:51 | Line c, read for `gr10` alone, so that a replay could start at once: both forms are as safe as today's bot at the played prices. T: `trap6` +7.2 (+10.3), `off6` +7.1 (+16.2). V: +4.8 (+7.7), +4.7 (+6.6). Today's bot: +8.1 (+14.5), +5.1 (+23.8). `td20` follows | Nobody has to play `gr10` again. No row of the tables was opened |
| 23:06 | Every table is here and complete (machine 1 on `claude/next-tree-1`, 2 on `claude/next-tree-lines-2`, 4 on `claude/next-tree-lines-4`, 5 on `claude/trainer-average-1`, ...kgx9z on `claude/weak-seats-1`, ...KidQF on `claude/outside-base-1`), 180 sessions a file at each honest kind. ...KidQF's strangers are 120 sessions instead of the 160 agreed; 40 more would only make the errors smaller, so the reading doesn't wait for them. If they come before it, they count | Nothing was opened; only sessions, prices and illegal moves (none) were counted |
| 23:10 | **When the rows may be opened:** as soon as line c is decided for all four candidates. Line e may still be playing then and is added when it comes. Nobody passes without it | Line c can ask for a replay, so it has to come first. In line e nothing is left to choose: the files, the 24,000 deals, the seeds and the limit of 0.06 stand here, and no table can move them |
| 23:22 | **Read, once (`reading.txt`): nobody passes.** Line c held for all four at the played prices, so nobody was played again (`own.txt`). T:gr10 passes a to e (+3.36 ± 1.17 more than today's bot at its honest tables) and fails f: chance 0.10, one half asked. The other three fail a or b | |
| 21:55 | **As safe as today's bot in the middle too, and earlier measurements count** *(my choice)* | Few strikes made today's bot look worse than it is, and the candidates too cheap |

**My choice at 19:20:** the review and the manager suggested the sum of the three guesses with equal starting weight. I take the best of the three instead, each with full weight. The sum would give our strong file only a third of its weight, and a player whom only the strong file explains would pass the gate more easily than today.
