> One of the five independent readers of the review of 31 December 2026 ([the report](../REPORT.md)). Left as the reader wrote it, but for notes about running programs on the reader's machine and for shorter paths. What the report takes from here was checked again; where the two differ, the report counts.

# Robustness: the opponent who has read the public repository

Reviewer `attack`, 31 December 2026. Offline, read only, $0, nothing built, nothing adopted. Labels: **SHOWN** (I ran it or read it in the code, and say how), **HINT** (fits the evidence, not checked), **GUESS**.

What I played with: the real file `five` (`/root/bots/five/small.bps`) with its mend `big-raises.patch?from=1.6`, the Python bindings of `/root/table-target/release/libpokerscribe_engine.so` (built 31 December 05:17), the project's own `PlayTable`. All programs and rows lie in this folder. Seeds 1 to 15, my own; no sealed seed, no held-out table, no `folk`. Total machine time about 1.7 core hours.
bb/100 = big blinds per 100 hands, ± one standard error.

---

## 1. The reading's dice are public: whoever looks them up steers our bot (SHOWN; new)

**What is wrong.** A raise that isn't on the file's menu is read as one of its two neighbours, by a draw. The draw isn't random for somebody who has the code: it is a hash of a constant seed, the moves so far with their exact chips and seats, and the board shown (`engine/crates/blueprint/src/table_play.rs:472` the constant, `fn draw` at about line 594). `with_translation_seed` is called by tests only (grep over `engine`). The randomising is there so that nobody can choose the reading; a public hash lets him choose it to the chip. `ROADMAP.md:1569` (D13) gives the reason for the hash ("so a match repeats exactly") and no risk. I found no page that names it (grep in `IDEAS.md`, `STATE_OF_THE_ART.md:50`, `EVALUATION.md`, `KNOWLEDGE.md`, `brainstorm/`, `waiting.json`).

The engine counts seats from the button (`engine/crates/play/src/table.rs:3`), so one small chart is good for every hand and every chair. A person can use it without a computer: the app takes any whole chip (`app/play/bar.py`, the `QSpinBox`).

**Examples** (`peek.py`): cutoff opens to 2.5, button re-raises. To 7.50: folds 43.5%. **To 7.60: read as 10.63, folds 66.7%.** To 10.53: still read as 7.5. **To 11.26: read as 15.5, folds 82.3%.**

### 1a. Before the flop, end to end at the project's table

`table_peek.py`: chair 0 against five of `five` with its mend. Our file plays chair 0, and beside it, on the same cards and dice, our file that re-raises the hands it would fold (one open, nobody else in) to amounts from the chart, and folds to a further raise. The chart was fixed beforehand from separate play-outs (`confirm.py`, 1,000 training draws).

| Chair 0 plays | Hands | More than our file in the same chair |
| --- | ---: | ---: |
| **The chart, exact chips** | 1,102,903 | **+6.66 ± 0.62** (in chips +6.56 ± 0.65) |
| The same, up to 40 chips (0.4 blinds) beside the chart, same cards | 1,069,373 | **-5.05 ± 0.74** |

- So the same raises lose if the reading is left to chance and win if it is looked up: 11.7 bb/100 apart from five of ours.
- Two leaks are in the +6.66. My split from the table's rows: the eight pairs with looked-up sizes bring +4.1 (and -7.7 beside the chart); the six pairs with the **least re-raise** (to 4, always read as 7.5, no dice needed) bring +2.6 in both runs. The least re-raise is a relative of what `preflop_search/README.md:439` and the learners found; the dice are new.
- A strict floor without any play after the flop (`bound.py`: a call or raise loses everything put in): +1.68 with the dice looked up, +0.07 with dice nobody can look up, 0.00 with the menu's sizes.

The figure repeated on fresh cards: +6.93 ± 0.84 in 608,197 hands (section 3).

**Does our best bot differ here?** Before the flop it doesn't think. Its council, the told form in full from `FROZEN_NEXT.md`, sat as one of the five:

| Council of `next` at the table | Hands | Moves it changed | Its opens re-raised by the chart |
| --- | ---: | ---: | ---: |
| On the cheat's left, among files (`table_council.py`) | 8,721 | **0** | 77 |
| On his right, among files (`table_council5.py`) | 12,507 | **0** | 1,130, it folds 0.55 in the first 50 hands and 0.54 in the last 100 |
| Control: four `formula` instead of files (`table_control.py`) | 1,564 | 7.0 in 100 hands | his result didn't change in one hand |

In these hands it never noticed, and it never opened while he was in the hand. So `next` answers the chart with the file's very moves. After a call it isn't the file: it thinks. The looked-up sizes are called 3 to 6% of the time in position and 25 to 31% from the blinds, the least re-raise 29 to 54%. **So from five of `next` the chart brings +1.7 at least (the floor above) and about +6.7 if thinking after the flop changed nothing; the place between is open.**
**How to read the size:** +6.66 is from five of our file (the app's table "Our best bot" seats five copies of B). `next` sits alone, so from it alone it would be about a fifth (HINT: by symmetry, not played).

### 1b. After the flop the thinking is steered too

`keep_known` (`search/src/over.rs:939`, the word `known=0.01`) asks the file which moves are allowed, and the file answers by the drawn reading of the real bet. One river (`river1.py`): a bet of 3.26 is met with 43.0% folds, 3.27 with 47.6%; 5.26 with 49.5%, 5.27 with 44.0%.

`river2.py`: 118 rivers of two that the file's own play came to, our bot has checked, the opponent acts last and knows our bot's strategy exactly, not its cards (the whole thinking part of `next`, council shut; exact sums over all hands, no dice). What he wins more, one who sits among five of ours:

| | Blinds a spot | bb/100 |
| --- | ---: | ---: |
| Sizes between ours, dice secret, over all other sizes | +0.044 ± 0.009 | +0.12 ± 0.02 |
| **Looking the dice up, on top of that** | **+0.241 ± 0.042** | **+0.63 ± 0.11** |

One decision on one street only; our bets being raised, the turn and the flop aren't in it. Small, but 5.7 errors, against the bot that thinks.

### 1c. The mend, and its test

1. **Dice that nobody can look up:** put a number into the hash that belongs to the session or to the bot's own seed of the hand (`View` already carries one). Matches still repeat exactly. The setter exists.
2. Or **no dice:** answer with the mean of both readings by their weights. `decision_points_mapped` and `mapped_action_prob_for_range` do it already for ranges.
3. The least re-raise needs its own answer (like `tiny-first` after the flop).

**Test:** `table_peek.py` once more against the mended file, 1.1 million hands: **0.2 core hours.** Yes if the chart brings no more than +2.6 + 2 errors (what the least re-raise leaves); no if more. Then the exam's ordinary no-worse check, because moves change. For the whole bot: the chart as a rule in `engine/crates/exam/src/tricks.rs`, run by `exam/examples/forks.rs` against five of `next`, 20,000 hands, about 28 core hours by the price in `fuzzing/README.md` (5 core seconds a hand). LBR6 with a grid "for each size the nearest chip of either reading" would say what the best attacker makes of it (`lbr6/src/config.rs`; HINT: more than the chart).

## 2. "Fresh deals" never throw the reading's dice again (SHOWN that it is so; I looked for harm and found none)

The hash has no deal in it. Before the flop a stranger with a fixed foreign size meets **the same coin in every deal, every test and every repeat**: his re-raise to 11.00 is read one way for each pair of seats, for ever. A repeat on fresh deals repeats the coins, and no ± on any page holds them. It cancels when two bots stand on the same file (`next` against the bot before). It doesn't cancel when two **files** are compared at the outside bot's tables or under LBR6's fixed sizes, because the borders between readings move with the tree. `second` and the stranger file use our preflop sizes (their headers: 2.5x, 3x, 2.25x), so there is nothing to draw there.

**How much is it?** `coins.py`: one who plays our file but always re-raises to about 11 (the outside bot's usual 4.4 times) against five of ours, 260,318 hands, the same cards with eight sizes from 10.96 to 11.03, so with eight throws of the coins. The eight results spread by 0.27 bb/100, and the cards alone explain 0.27. **So no effect was seen; my upper bound is about 0.5** (95%, seven degrees of freedom). That is small, but the errors given for comparisons of files are 0.12 to 0.18, so it isn't ruled out that it matters there.

**Test, only if somebody compares files again:** play the outside bot's strong table with every chip amount ten times as large (blinds 500 and 1,000, stacks 100,000). Same game, new coins. Yes, it matters, if the difference between the scales is over 2.5 errors.

## 3. Any fifth raise is taken for an all-in, also the smallest (SHOWN)

The tree knows only "all in" as a fifth raise, and with one raise on the menu every size is that raise (`read_action`, `table_play.rs` about 340 to 425). After its smaller fourth raise the file with its mend folds to the least legal fifth raise 47 to 58% of the time, where 42 to 43.5% make any two cards pay at once; +2.1 to +6.5 blinds a time (`fifth.py`; seven pairs of seats). After its larger fourth raise it doesn't pay (41 to 46%, 51% needed).
With the file's own re-raises this comes up about 0.2 times in 100 hands. On top of the chart it comes up 2.2 times, because the least re-raise (to 4) is answered with a small fourth raise so often.

`table_fifth.py`, 608,197 fresh hands, the same cards for all three, five of `five` with its mend. After the least fifth raise he never puts in another chip:

| Chair 0 plays | More than our file in the same chair |
| --- | ---: |
| The chart alone (a repeat of 1a on fresh cards) | +6.93 ± 0.84 |
| **The chart, and the least fifth raise when he is raised again** | **+14.04 ± 0.95** |
| What the fifth raise adds | +7.11 ± 0.45 |

- After his re-raise to 4 (1.60 times in 100 hands) he raises to 18.3 on average, 14.2 more into 16.9. **Our file folds 48%, calls 52% and never raises.** That brings 4.84 blinds a time. After a looked-up size (0.61 times) it costs him 1.01 a time, so he would leave it out there (seen afterwards).
- **From five of the thinking bot it is less, and I don't know how much.** After the call the plain file believes that all chips are in, so it only checks or calls and gives him five cards for nothing. `next` thinks there. If he lost everything whenever he is called, the fifth raise would still beat giving up, by 0.481 x 16.9 - 0.519 x 14.2 = +0.8 a time; but his re-raise to 4 before it needs some luck after a call to pay at all. So **what is shown for five of `next` is the floor of 1a, +1.7; how much of the +14 is left when it thinks after the flop is open** and is the first thing I would measure.

**Mend:** a fifth raise that leaves chips behind needs an answer of its own. The smallest: never fold more often than the price allows (the words for tiny and small bets do this after the flop; `folds_left`, `table_play.rs`). The better one: two more lines in the next `big-raises.patch`. **Test:** `table_fifth.py` again, 0.15 core hours; yes if the fifth raise adds less than 2 errors. **For `next` itself:** the rule in `tricks.rs` and `forks.rs` as in 1c.

## 4. What the checks can't see (SHOWN from code and pages)

1. **Leaks that all our files share.** BR6, `wide-t` and `fcpa6` are judged by what they win *more than from R+*. R+ has the same dice, the same fifth raise, the same least re-raise. A chart cheat would pass every one of those lines.
2. **`wide-t`'s line has about 150 bb/100 of slack.** He may win 20 more than from R+, but he wins 131.1 ± 35.4 less from `five` (`exam/fourth/RESULTS.md:23`) and 155.3 ± 35.5 less in the braver exam (`RESULTS.md:81`), mostly through `tiny-first`. A new hole of 150 would pass. **Mend, free:** hold him against the bot before, not against R+.
3. **Nobody searches single chips.** LBR6's, the learners' and the hole finder's sizes are fixed shares of the pot.
4. **Nobody raises twice on a street.** `What::at` (`exam/src/habits.rs`) allows a habit one bet or raise a street, `Rule::Raise` in `tricks.rs` needs `!his`. All "again" habits had 0.0 forks in 100 hands (`fuzzing/README.md`). `fcpa6` never attacks before the flop (`lbr6/src/config.rs`).
5. **Nobody who learns ever met the whole bot for long.** BR6 and `abr6` can't meet memory or search at speed. The longest: 100,000 hands against the thinking file, -19 ± 21 and still rising (`adapting/README.md`).
6. **The council's cheats were all measured on the council alone** (no thinking, no mend), one cheat, one name, 300 hands, stacks of 100 blinds refilled. `told_cheat/README.md` says so itself.

## 5. Cheats against the council that nobody has played

I measured none of these; they come from reading the code and the pages.

**A. Two friends at the told door (HINT).** They are known for the old door: about +55 on paper, "no price stops it" (`alone/BREAK_IT.md`, plan 4). The told door wasn't there yet, and it has no purse that matters (900 blinds at 0.19 is about 4,700 hands). What is left, lock and cap, looks at one player at a time and counts hands our bot isn't in. So one friend can dress up in cheap pots against the other. *Test:* the costume `D at 0.05` of `told_cheat/fits`, bought only in hands in which just the two are in. 200 evenings on the lab's council, about 10 to 15 core hours (GUESS from the kit's run times). Yes, a hole, if he keeps over 5 bb/100 after costs, 2.5 errors.

**B. The one who comes late, or keeps changing his name (SHOWN from the code that planning stops; the cost is a HINT).** `trust=` shuts planning in every hand in which somebody is in who came later than the others: fewer than 30 hands of notes and less than half of the longest (`council/src/agent.rs:517-525`). `exam/told/PLAN.md:379` says that nobody has tried it. The exam's tables sat still for 300 hands, so the +13.71 ± 0.81 isn't shown for tables where people come and go. He gains nothing, but we lose the plan. *Test:* the exam's mixed table with one chair changing its name every 30 hands, 64 sessions, two forms: about 20 core hours (GUESS). Accept the claim as it stands if at least three quarters of the gain are left.

**C. Weak for a while, then strong (HINT; partly played).** Notes add up all evening, nothing is forgotten, and nothing compares what an open hand should bring with what it brought. Under the cap a lead of 17 in the notes lasts about 130 hands of calm strong play (my sum, 0.12 to 0.14 a hand). The project's "saver" is this cheat with the lock: +8.4 (upper +13.1) by the sum, and in play NOT DECIDED (`told_cheat/fits/README.md`). *Cheap mend to try:* a stop-loss at the told door, shut for the evening once the open hands against a player have lost more than 2.5 errors against the file's price for them. It uses rows that exist: 0 new hands, about 1 core hour. Yes if it halves the saver's evening and costs under 1 bb/100 at the weak kinds.

**D. Somebody who only watches (GUESS).** The council's change of a move is a function of public things (`salt=1`), our cards and the notes, so a third player can work out when it is open against another. Past cheats knew that about themselves, none used it about others. I have no figure.

## 6. How far the thresholds carry

| Threshold | Where from | A step to either side |
| --- | --- | --- |
| 95% sure (`GATE`, `notes.rs:19`) | Set, not derived; I found no page that picked it among others | 99% costs about nothing, 99.9% perhaps 3 bb/100 (`alone/README.md`) |
| 0.19 a hand | Derived from a planner's best attack at credit 5 (`planner/ACCOUNT.md`); its own page says 0.19 "is on the edge, and 0.20 would be the careful price" (`V2_TEST.md:25`). Today it stands beside credit 60, for which it wasn't derived | At the old door 0.28 was needed for the plan `plans=file` (`rest/fifth_cheat.md`) |
| Credit 60 | Taken because it wins 19.0 ± 1.9 more than 7.5 in the mean of five weak kinds (`alone/README.md:18`) | 40/30/20/10/0 cost 0.7/1.9/2.9/4.2/6.1 of 18.3, and no purse holds the told cheat (`told_cheat/purse`) |
| 10 bits + 0.2 a hand | No line met both bars that were set beforehand; 0.2 came from a later rule about strikes (`exam/told/PLAN.md:376`) | 0.3: +8.6 with two errors on top, over the bar of 7.5. 0.15 costs us 0.17 ± 0.11, 0.1 costs 0.56 ± 0.22 (`fits/README.md`), both in tests on our side only |
| Cap 1 | Picked after the calm cheat broke the lock (+9.8 ± 1.7) | 1.5: +3.5 ± 1.6 for him, costs us nothing to see; 1: +2.2 ± 1.3, costs 1.0 ± 0.6 |
| `ahead=12:2` | First built, then compared | 24:2 +1.3 ± 0.6, 12:4 -1.3 ± 0.7, `deals=2` +5.1 ± 1.2 (`rest/MORE_PLANNING.md`) |

- **"It holds" is a mean of three cheats and six tables.** The wild one alone would take +9.1 ± 2.6 among strong strangers, 77 strikes at 0.35 ± 0.10 blinds (`told_cheat/dice/README.md`, "Said as loudly"), over the limit of 5; the page says so itself and passes the form by the mean. The person who sits down picks the best cheat, not the mean. I would read the bar on the worst cheat with a correction for having picked it.
- **What is tuned on the exam's kinds shows at people it wasn't tuned on:** the line of 0.2 keeps 99% of the told door's gain at the exam's three kinds and 57% at copies of real people, and shuts out `gut`, written blind, in 41% of hands (`told_cheat/upper`).

## 7. A learned attacker against the whole bot (question 6)

- **State:** `abr6`'s 704 values, and what is missing there: how the file would read each amount he can bet, whether the door is open to him (bits, lead, hands of notes).
- **Actions:** fold, call, and for each menu size the nearest chip of either reading, the least raise, all in. That is about 12 columns, no finer grid.
- **Imitate first:** the ten-million-hand learner of `adapting/`, then the chart above.
- **Hands:** the plain file is beaten after about 100,000 hands, +488 ± 9 after a million. The whole bot costs about 5 core seconds a hand with five of it, so 100,000 hands are about 140 core hours; a million isn't affordable here.
- **The cheap version:** train against the lab's small file with these columns (one training of 2^25 decisions took about 50 minutes of one core in S0.2, `s0/abr6/README.md`), freeze him, let him play 10,000 hands against five of `next` (about 14 core hours). What he learns carries over: a learner from a small file of his own won 486 ± 9 from ours, one from ours 488 ± 9. *Line:* a hole if he wins over 0 by 2.5 errors against the whole bot; the best learner so far loses 316 ± 55 to it.

## 8. What I tried and killed

- **"In pots of three a third raise is answered with anything" is no hole.** True in the code when three are *still in*. With two left the file answers properly; I had this wrong at first. 250,043 hands beside three `amateur`: 0.015 such spots in 100 hands, 0.003 beside `formula`, none beside `learned`; an exact price on 38 of them gives +0.8 blinds a time (`multi.py`, `multi_read.py`). Leave it.
- **My first end-to-end runs of the chart were wrong, by my mistakes.** One let him play on after a fourth raise with hands the file never holds there (-9.61 ± 0.92, 763,001 hands). Two counted seats by chair and not from the button, so the chart fitted one chair in six (+0.14 ± 0.74 in 996,001 hands, +0.35 ± 1.05 in 493,529). I corrected the program to do what `confirm.py` had priced, and read the table of 1a on fresh cards. An earlier play-out figure of +8.35 ± 1.44 picked its best sizes from the same draws; with fixed choices it is +6.87 ± 0.64, and the table says +6.66 ± 0.62.
- **A least fourth raise after his own open** doesn't pay at once (24% folds, 46.5% needed).
- **Time as a tell:** planning takes 255 to 270 ms a move against 22 to 30, so the clock may show that the door is open (GUESS; the app's shortest pause is 0 ms at its fastest speed). Not tested.

## 9. Open, with price and line

| Question | Test | Price | Line |
| --- | --- | --- | --- |
| What do the chart and the least fifth raise take from five of `next`, which thinks after the flop? | Both as rules in `tricks.rs`, priced by `forks.rs` | about 28 core hours for 20,000 hands, or 14 for a first look at 10,000 | A hole over 5 bb/100 by 2.5 errors; closed if the upper figure (2 errors) is under 5 |
| Do the mends work (secret dice or the mean of both readings, an answer to small fifth raises)? | `table_peek.py` and `table_fifth.py` against the mended file | 0.4 core hours | Chart no more than +2.6 + 2 errors, fifth raise under 2 errors |
| Two friends at the told door | section 5, A | 10 to 15 (GUESS) | Over 5 after costs, 2.5 errors |
| Tables where people come and go | section 5, B | about 20 (GUESS) | At least three quarters of +13.71 left |
| A stop-loss at the told door | section 5, C, on rows that exist | about 1 | Halves the saver's evening, costs under 1 |
| The cheap learned attacker | section 7 | about 15 | Over 0 by 2.5 errors against the whole bot |

No run of mine is still going.

## 10. Found sound

- The bot's **own** mixing uses a private seed for each seat; the app draws its session seed from `secrets`.
- `next`'s second door is B's to the letter in the code; the council gives nothing away about hidden cards; the river guess is used only where the council is open and gave a faker nothing (-0.006 ± 0.029 and +0.014 ± 0.021 a hand, `council_guess/README.md`, with an older purse).
- There is no time limit in `next`, so no fallback that somebody could force.
- Opens and pots of three have one size on the menu, so there are no dice to look up there.
- The council never opens to the chart cheat, so he can't use it either.
- By the way: the saver's page (20:20 UTC) says that `second` isn't on this machine. A file of that name lies at `/root/bots/second/strategy.bps` (2,048 million rounds, seed 1,317,262). I didn't compare its sha256 with the exam's.
- The cheat pages are careful: rules written first, upper figures shown, failures kept.
