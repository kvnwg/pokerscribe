# Leaning on whom he plays like

**Status, 1 January 2027, 11:55 UTC: done and read. By the written rule neither form goes on: `notes` +0.31 ± 0.14 bb/100 over equal weights among three strangers (2.2 errors, 2.5 asked), `hand` +0.10 ± 0.08. An enemy who steers the weights gets more than that back (part 3).** $0, one container, lab files. A look: it adopts nothing.

**Like you're five.** When our bot thinks a hand through, it reckons that half the time the other one plays like one of our books, and is as nasty as can be the rest of the time. Today all books count the same, whoever sits there. But if somebody has played like the red book all evening, shouldn't the red book count more?

**Why:** `lean=0.5` on several files wins +1.14 ± 0.07 bb/100 on the river and +0.53 ± 0.11 on the turn at the three real strangers' tables, and an enemy who knows everything gets only 2.2 back (`../lean_on_several/README.md` on `claude/search-road-1`). And [`../siblings/README.md`](../siblings/README.md) says that knowing the family is worth a lot, that it isn't known fast, but that going with the likeliest at once costs next to nothing when it is wrong.

## The word

`lean-weigh=` (`engine/crates/search/src/lean.rs` on the branch claude/yardstick-2; neither form went on, so the word isn't in main), off unless named:

| | How much a file counts at the start of a round |
| --- | --- |
| `same` (today, to the last bit) | all alike |
| `hand` | by how likely his moves so far in this hand are by that file, over all hands that he could hold |
| `notes` | by that and by his earlier hands of the session. Beside a council only: it takes a chair that knows who is who |
| `only:K` | file K has all but the floors. Nobody plays this: it is what the weights look like when somebody has steered them as far as they go |

- **A move counts by its kind** (fold, check, call, raise), never as less likely than 0.002, as in `families.rs` and in the council's notes. So nobody is told apart by his list of bets, which a real stranger wouldn't share with a lab file anyway.
- **Our own two cards aren't used** there: the solve has to be the same for every hand that we could hold.
- **The floor, `lean-floor=0.25`: no file goes under a quarter of its equal share.** With six files the likeliest one gets at most 79%, each other one at least 4.2%. Why a quarter: the likelihoods are too sure of themselves, because nobody at the table *is* one of our files, and who plays like one file for an evening to steer us must still find the others there. And with it one file can't be more than 19 times another, which a single big surprise could still turn round. It is chosen now, before any figure, and isn't tuned here.
- **Inside the round** nothing new: there `lean=` already weighs the files by his moves of the round, hand by hand.
- **Tests:** `same` is the solve without the word; a floor of 1 is too; the likelihoods are those worked out slowly by hand; the counts keep the floor and are 1 on average; however sure the notes are, the play is that of `only:K`; before the first street that leans nothing changes; the chair's sums are those added up beside it, by player and not by seat, and a new session forgets them.

## 1. The library doesn't know the strangers

Ours, A and B are the siblings' files. **New:** a third stranger, C, and five files with wrongly guessed recipes, chosen by spread before anything was looked at ([`trees.txt`](trees.txt), [`files.sh`](programs/files.sh)):

| | Bets | Card groups | Practice |
| --- | --- | ---: | ---: |
| *Strangers:* A | `six-mwi`: `six-lean` with limps from every seat and a raise more | 60 | 35 min |
| B | `third`, odd sizes, 3 blinds to open | 40 | 4 min |
| C | `wide`, five bets and two raises | 20 | 15 min |
| *Library:* 0 | ours: `five` | 60 | 60 min |
| 1 | `six-lean`, few bets | 25 | 8 min |
| 2 | `six`, opens to 6 blinds too | 15 | 10 min |
| 3 | `rich2`, opens to 2 blinds too | 30 | 10 min |
| 4 | `low`: 2.2 blinds to open, bets of a quarter to 0.8 | 40 | 3 min |
| 5 | `high`: 3.6 blinds to open, bets of 0.8 to 2.2 pots | 10 | 8 min |

None has a stranger's bets or his number of groups. (B's 40 groups are file 4's number too, with other groups and other bets.)

**Changed at 21:45 UTC, before any figure:** C was to have 35 groups and a tree of its own for every stack depth; that needs over 17 GB. Now 20 groups, and depths near each other share their play, as in our file and in A.

## 2. Whole sessions

Our whole best bot (`next`, on the lab file with its mend) with `lean=0.5` on these six files on the turn and the river, in one chair, 300 hands a session, by the exams' ruler (`forks`, rivers worked out as a whole): **what one form wins more than equal weights**, bb/100. Five of A, five of B, five of C, five of ours ([`weigh.py`](programs/weigh.py)).

| Arm | |
| --- | --- |
| `hand` | |
| `notes` | |
| `roof` | `notes`, and the stranger's true sibling is a seventh file. At ours' table there is none |

**The rule (the manager's):** a form goes on to the real files if it is **at least 2.5 errors better than equal weights over the three strangers' tables together (alike) and nowhere 2 errors behind**, ours' table among them. If both pass, it is `notes` only if that is ahead of `hand` by 2 errors too, else `hand`, the simpler one. The roof decides nothing; it says how much of the gain a better library could still bring.

**How many (fixed at 23:40 UTC, 31 December 2026, before the first counted hand): 60 sessions at each of the four tables.** The practice (8 sessions a table, seeds 1,322,711 to 714, never counted) ran without an error, at 150 to 450 core seconds a session. From its spread, 60 sessions give the three strangers' tables together an error of about 0.12 bb/100 for `notes` and 0.06 for `hand`, so a gain of about 0.3 for `notes` would be seen; a smaller one can be missed, and the page will say so. That is about 7 hours on this container. Read once, when all are there.

### Read, 1 January 2027, 11:48 UTC

60 sessions of 300 hands a table, all there, read once ([`results/sessions.txt`](results/sessions.txt)). What a form wins more than equal weights, bb/100:

| | A | B | C | **The three alike** | Errors | Ours |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `hand` | +0.09 ± 0.12 | -0.06 ± 0.13 | +0.26 ± 0.16 | **+0.10 ± 0.08** | 1.2 | +0.31 ± 0.19 |
| `notes` | +0.39 ± 0.18 | +0.41 ± 0.25 | +0.11 ± 0.28 | **+0.31 ± 0.14** | 2.2 | +1.74 ± 0.24 |
| `roof` | +0.76 ± 0.26 | +0.93 ± 0.25 | +0.30 ± 0.31 | **+0.67 ± 0.16** | 4.2 | (none) |
| `notes` less `hand` | +0.31 ± 0.18 | +0.48 ± 0.23 | -0.16 ± 0.24 | +0.21 ± 0.13 | 1.7 | +1.43 ± 0.21 |

**By the rule neither form goes on to the real files.** `notes` is 2.2 errors ahead and 2.5 were asked; `hand` is 1.2. Nowhere is either behind.

- **That isn't "no gain".** `notes` is ahead at every table, and the test was known beforehand to miss gains under about 0.3. To see a true gain of 0.3 with a chance of 0.8 it takes about 140 fresh sessions a table, some 21 hours on a container like this one. More sessions are not added to these 60: that would be looking until it passes.
- **A library that holds his recipe would be worth about twice as much** (+0.67 ± 0.16): part of what is missing is the files, not the telling apart.
- **At ours' table `notes` wins +1.74 ± 0.24**, but there the library holds exactly the file that sits there. A win over copies of our own file is no strength; it only shows that the weights do find the right file when it is there.
- **With part 3:** the gain among strangers is about 0.3, and who knows all of it and steers us takes 2.3 more with one file all evening, up to 9.3 if he could steer each river anew. So today equal weights are the better bargain.

## 3. The enemy who steers

Real rivers of two at A's, B's and C's table worked out over every hand, no luck in them (`truth attack`, as for `lean=`): what somebody who knows our whole way of playing wins from us, with today's thinking, with equal weights, and with **each** `only:K`, K from 0 to 5.

- **The bound:** for every river the K that is worst for us there. Nobody can steer better than that, because nobody can put more on a file than all but the floors.
- **More real:** one K for all rivers, the worst of the six. Who steers us with an evening's moves can't choose anew for each river.
- **Beside it, what each K wins from who really sits there.** If no K wins more than equal weights, there is nothing for `notes` to find at that table, however well it tells people apart.

**How many (fixed at the same time): 8 thousand hands at each table**, about 650 rivers each: errors of about 0.15 for what we win and 0.4 for what the enemy wins, a table. These run first, about two and a half hours; they are read when whole, and nothing about the sessions changes by what they say.

No line here, as the manager asked for the figure. My own yardstick, said beforehand: equal weights gave an enemy +2.2 on the real files; if the bound is over 2.2 more than that, I will say that the floor is too low.

### Read, 1 January 2027, 02:50 UTC

24 thousand hands, 2,050 rivers, none left out ([`results/enemy.md`](results/enemy.md)). bb/100 over all hands, the three tables alike:

| Against equal weights | We win from who sits there | An enemy who knows everything wins |
| --- | ---: | ---: |
| `only:0`, ours | -0.39 ± 0.18 | **+2.30 ± 0.24** |
| `only:1` | -0.05 ± 0.11 | +1.40 ± 0.19 |
| `only:2` | +0.09 ± 0.09 | +0.40 ± 0.19 |
| `only:3` | -0.29 ± 0.10 | +0.77 ± 0.17 |
| `only:4` | -0.03 ± 0.14 | +1.88 ± 0.20 |
| `only:5` | -0.93 ± 0.19 | +2.19 ± 0.28 |
| the worst K for each river | -3.63 ± 0.21 | **+9.31 ± 0.39** |
| the best K for each river, seen afterwards | +2.74 ± 0.18 | -4.22 ± 0.18 |

Equal weights themselves win 2.52 ± 0.19 more than today's thinking here, and give the enemy nothing more (+0.03 ± 0.17).

- **The floor is too low, by the yardstick written above.** Steered anew on every river, the weights would give the enemy 9.31 ± 0.39 more than equal weights do; the line was 2.2. The share of 0.5 doesn't hold him to what he gets from equal weights.
- **Steered with one file for the whole evening**, the more real case, it is 2.30 ± 0.24 at the worst file, which is ours: about at the line, not clearly over it.
- **There is little for `notes` to find.** The best single file is +0.32 ± 0.23 at A's table (ours), +0.29 ± 0.26 at B's (file 4) and +0.68 ± 0.12 at C's (file 2), each picked afterwards as the best of six, so the truth is rather less. Only C's stands clear of its error. The wrong file costs up to 1.3.
- **From river to river there would be more** (+2.74 with the best file each time), but that is with hindsight, so it is a roof for `hand` and no forecast.

**What this can't say:** rivers of two only, without the council, on lab files. And "the worst K" tries the six corners, not the weights in between, so it is the steerer's figure as far as it was tried and not a proof that nothing is worse.

The sessions went on as planned; nothing about them was changed.

## Seeds

1,322,681 to 1,322,720 are this page's: 681 to 694 the files, 701 to 704 the counted sessions at A's, B's, C's and ours' table, 706 to 708 the enemy's rivers, 711 to 720 practice, never counted. The rest is held.
