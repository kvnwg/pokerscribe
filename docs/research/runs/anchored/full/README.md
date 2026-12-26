# D and D2: the full thinker, held to the moves its book knows

**The plan, written on 26 December 2026 before any of its hands was played and while every row of the deciding test was still closed.** $0, free machines with 4 cores. It adopts nothing and changes no gate. ± is one standard error, wins are bb/100 (big blinds per 100 hands).

## D's answer (opened 26 December, 10:09 UTC)

**In very plain words:** D is the thinker that may not make a move its book never makes. Against the strong stranger it wins more than the free thinker `full`, and twice as much as the same rule on the last card alone. So thinking pays most when it stays near the book. At one weak table (`formula`) the free thinker was better, because against those players the moves outside the book seem to have been good ones.

**D is a YES by its rule** (at least +1 and 2.5 errors at `outside`, no brake tripped; also at 2.8 errors, the bar for a second try). bb/100 more than the plain file, one standard error:

| Table | Hands of D | **D** | C, the river alone | **D minus C** | **D minus `full`** (hands of both) |
| --- | --- | --- | --- | --- | --- |
| **`outside`** (decides) | 40,000 | **+3.50 ± 0.37** | +1.61 ± 0.32 | **+1.90 ± 0.39** | **+1.25 ± 0.47** (40,000) |
| `strangers` | 5,000 | +3.84 ± 0.82 | +2.20 ± 0.89 | +1.64 ± 0.99 | +1.95 ± 1.26 (5,000) |
| `formula` | 2,000 | -0.82 ± 1.42 | +0.14 ± 1.36 | -0.97 ± 1.10 | **-2.32 ± 1.08** (9,000) |
| `amateur` | 2,000 | +2.73 ± 4.45 | -1.05 ± 3.94 | +3.78 ± 2.35 | +4.51 ± 5.54 (2,000) |
| `learned` | 2,000 | +2.60 ± 0.67 | +1.77 ± 0.55 | +0.82 ± 0.72 | -1.32 ± 1.55 (3,000) |

- **Where D gains on `full` at `outside`:** on every street. Flop +0.28 ± 0.10, turn +0.57 ± 0.20, river +0.40 ± 0.42. D itself wins +0.67 there on the flop, +1.55 on the turn, +1.28 on the river.
- **Where it loses:** at `formula` on the flop (-2.44 ± 0.58) and the turn (-1.41 ± 0.74), not on the river (+1.53 ± 0.53). There the moves the book hardly makes were worth money.
- **The weak rows are thin.** The three kinds are cut to the same 100 table numbers, 2,000 hands each, because `amateur` had no more. They can't rule out a loss: two errors below, D is at -3.66 (`formula`) and -6.17 (`amateur`).
- **Looked at afterwards, not part of the rule:** with all the numbers each kind has, D wins +1.07 ± 0.67 at `formula` (11,000 hands), +2.49 ± 0.83 at `learned` (3,000) and +3.84 ± 0.82 at `strangers`. So the -0.82 at `formula` above is mostly the small cut. What stays there is the distance to `full`: on the 10,000 hands both have, D +0.66 ± 0.70 and `full` +2.77 ± 1.29, D minus `full` -2.12 ± 1.00.
- **C beside today's river search,** on the same hands: +0.43 ± 0.34 at `outside`, +1.76 ± 0.81 at `strangers`. The exact count on rivers of two (`../README.md`) said +0.88 ± 0.10 and +2.08 ± 0.21, so the two ways of measuring agree within their errors.
- **The table "Who goes to the exam" below, as written before, says `full`:** D is 2.1 errors behind it at `formula`, and the line was 2. The manager's rule of 09:08 UTC takes its place: D sits the exam if it is a yes at `outside` (**it is**) and its best figure with the council on top is above -1 at each weak kind (**not played here, open**).
- **D minus C** says what is second best: thinking on all three streets under the rule beats thinking on the river alone by 1.90 ± 0.39, 4.9 errors.
- **The instrument:** `odd` is 0 everywhere, and `full` played by D's engine is the same bot as in the deciding test (50 table numbers, 0 differ).

`results/d.txt` is everything the program printed, `results/d-rows.tar.gz` holds the rows. Again: `python3 docs/research/runs/anchored/full/read.py --full FULLS_ROWS --d docs/research/runs/anchored/full/results/d-rows.tar.gz --look docs/research/runs/anchored/full/rows/d-look`.

## In very plain words

Tonight a big test asks: does our bot play better when it stops and thinks on the flop, the turn and the river? That thinker is called `full`. On the river we saw that a thinker sometimes makes moves that our bot's book never makes, and that those moves lose money. So D is `full` with one more rule: **if the book almost never makes a move with this hand, D doesn't make it either.** D plays exactly the hands that `full` played. Then we
can say, hand for hand, whether the rule helps.

**D2** (08:51 UTC, at the end of this page) is D with a smaller fence: only the *bets* its book hardly makes are forbidden. Rare folds, calls and checks stay free, because an attacker would live from it if they weren't.

## Who plays

| | |
| --- | --- |
| **`full`** | The searcher of the deciding test (`../../search_road/PLAN.md`): `over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2@NAME` |
| **D** | The same name with `&known=0.01`: it solves the same game, then takes away those of its own moves that the file makes less than 1 time in 100 with this hand, on all three streets. Their share goes to its other moves; if none is left, it plays the file's |
| **C** | `over:streets=river&blind=0.2&known=0.01@NAME`: the same rule on the river alone. It has its own test (`../README.md`). It costs little and sits beside D on the same hands |
| `NAME` | `big-tree`, the plain file. All are counted as wins over it, as in the deciding test |

**Why only the rule of 1 in 100:** it is C's, chosen and written down before C's confirming seeds. No other number is tried here.

## The hands

The same seeds, table numbers, sizes, options and way of counting as in the deciding test, so only D (and C) has to be played.

| Part | Rows | Seed | Table numbers, 20 hands each | Machines |
| --- | --- | --- | --- | --- |
| `d-outside` | `outside` | 1,318,932 | 0 to 1,999 | three, or five with 400 each |
| `d-weak` | `formula`, `amateur`, `learned` | 1,318,934 to 936, players 1,316,700 | 0 to 999, as far as the clock lets them. Only numbers that `full` has too are compared | one or two; `KIND=` for one kind |
| `d-look` | `outside` again, `full` and D side by side, every fork by itself | 1,318,932 | 0 to 99 | the first that is free after `d-outside`, 1 hour |
| `d-strangers` | `strangers` | 1,318,931 | 0 to 999 | last, and **only the machine that played `strangers` for `full`**: that stranger was trained by the clock and is another one on every machine |

**Time:** `full` and the river searcher needed 2.3 hours for 700 table numbers on 4 cores, so the same for D and C. Building takes 5 to 10 minutes more.

## The one command

On a free machine, from the root of any checkout of this repository. The same command goes on after a stop. It plays with the engine of commit 6f799905d, the one all these rows were played with: the helper stops if the engine is another one, and main's is newer.

```
git fetch origin claude/anchored-1 && { [ -d ~/anchored-d ] || git worktree add --detach ~/anchored-d 6f799905d; } && PART=d-outside FROM=0 TO=700 bash ~/anchored-d/docs/research/runs/anchored/full/helper.sh
```

The others: `PART=d-outside FROM=700 TO=1400`, `PART=d-outside FROM=1400 TO=2000`, `PART=d-weak KIND=formula` (or `amateur`, `learned`, or no `KIND` for the three turn about), `PART=d-look`, `PART=d-strangers`.

- It needs `big-tree` at `~/bots/big-tree/strategy.bps` (or `BIG_FILE=`) and checks its fingerprint. The card groups and the outside bot's small file are taken from `~/search-road` if they are there (only read), otherwise made anew (10 minutes, and about an hour).
- **It touches nothing of the deciding test:** a checkout of its own (`~/anchored-d`), its own build, its own folder for rows (`~/anchored-d-files`). If a helper of that test, or another count of hands, runs on the machine, it waits.
- It first plays 80 practice hands (seed 1,319,651), never counted. `odd` must be 0, otherwise it stops. It prints how long a hand takes and a mark of what was played, not what anybody won. **The mark must be the same on every machine that plays the same table.**
- The log says after every piece of 50 numbers how long it took and how long the rest will take. No new piece after 10:50 UTC (`UNTIL=` changes that).
- At the end the rows are packed unread in `docs/research/runs/anchored/full/rows/PART.../` of the checkout where the command was given. Commit that folder there.

## How it is read (written before any of its hands)

**When.** All rows of D are opened once and together, after the deciding test's verdict is out. Which moment: when `d-outside` has its 2,000 numbers and each weak kind has as many as `full` has, or whenever the manager says so, but without having looked at any of D's rows. 11:00 UTC on 26 December at the latest, with the numbers there are.

**The program:** `read.py` here does all of this and refuses before 09:00 UTC: `python3 read.py --full (the deciding test's packed rows) --d (d-outside, d-weak, d-strangers) --look (d-look)`. Its tests are `app/tests/test_full_known.py`, on made-up rows. `verdict.py` beside it is `main`'s, unchanged.

**First the instrument.** `odd` is 0 everywhere, the plain chips lie within 3 errors of the forks (as in the deciding test), and `full` in `d-look`, played by this engine, gives the same figures as `full` in the deciding rows on the same table numbers. If the last one fails, "D minus `full`" isn't read before it is explained.

**D's own figure** is read by the five points of the deciding test, word for word, by the same program (`../../search_road/programs/verdict.py`), with C in the place of the river searcher. So its point 3 asks more here: thinking on the flop and the turn has to earn something beside a river that is already mended.

**D is better than `full`** if, on the same table numbers,

1. D minus `full` at `outside` is at least 2 errors above zero, and
2. D minus `full` is at none of the brakes 2 errors or more below zero. The brakes are the three weak kinds, and `strangers` if it was played with the same stranger.

| `full` by its own test | D by the same lines | D is better than `full` | Who goes to the exam |
| --- | --- | --- | --- |
| YES | YES | yes | **D** |
| YES | YES | no, or it can't be told | **`full`**: it was tested first, and nothing shows that D earns its place |
| YES | anything else | | **`full`** |
| anything else | YES at 2.8 errors instead of 2.5 (outside and brakes) | | **D**. The bar is higher because it is the second candidate on the same hands |
| anything else | AGAIN at those bars | | nobody yet. D gets one second look, below |
| anything else | anything else | | nobody. If D's word is THE RIVER, C is the one to look at, by its own test |

**A second look:** if the deciding test plays fresh table numbers, D plays the same ones, so that the two stay side by side. If it doesn't, D plays as many again on its own seeds (1,319,652 `outside`, 653 to 655 the weak kinds, 656 `strangers`). Both halves together are read at 2.8 errors, the floor of +1 holds, and there is no third time.

**What else the page prints:** D, `full` and D minus `full` for each street, at every table. From `d-look`: how often `full` bets or raises where the file hardly ever does, on which street, and what that wins or loses. It explains and decides nothing.

## What it can't say

- **How sharp it is:** the two play the same cards and differ only where `full` makes a rare move. I expect an error of 0.25 to 0.35 for D minus `full` at `outside`. So a gain under about 0.6 can't be shown, and then `full` stays although D may be a little better.
- The rule comes from the river. On the flop and the turn a rare move can be right more often, because the file's sizes there are few. If D loses there, the split by street will show it, and a rule on the river alone would be a new candidate with new hands.
- Nothing about attackers, and nothing about the council beside it.
- A yes here is a yes about one strong stranger. The exam judges.

## What each choice may cost (safeguard 1)

| Choice | What it may cost | How it is seen |
| --- | --- | --- |
| Rare moves forbidden on the flop and turn too | unknown, more than 2 bb/100 is possible if such moves are good there | the split by street, against `full` on the same hands |
| The same hands as the deciding test instead of fresh ones | two candidates on one set of hands: a lucky set would flatter both | the bar of 2.8 when only D says yes; the exam's own hands |
| Weak tables only as long as the clock allows | a small loss there isn't seen | each brake is printed with its lower end |

## Seeds

Block 1,319,651 to 1,319,680, "anchored-full", in `../../../seeds.json`: practice 1,319,651, the second look 1,319,652 to 656, the rest held. The counted hands are the deciding test's own (1,318,931 to 936).

## Checked before anybody else runs it

The helper was tried here with a stand-in that plays no hands (shares, turns, a stop and a second start, packing, refusing without the stranger) and once with the real program on 6 practice hands: `odd` 0. The option `known=` has its tests on all three streets (`engine/crates/search/tests/live.rs`).

## D2: only the bets are held back (written 08:51 UTC, before any of its hands and before any row of `full` or D was opened)

**Why:** `known=0.01` closes the leak of today's search, but it also opens holes. On the river an attacker who knows our play finds 61% of the plain file's holes in `known=0.01` and 25% in `known=0.01&only=raises` (`../README.md`, "How many holes does the rule leave open?"; today's search 0%). The leak was in the bets, the holes are mostly in the folds and calls. So D2 forbids only the bets and raises that the file makes less
than 1 time in 100 with this hand.

| | |
| --- | --- |
| **D2** | `over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01&only=raises@NAME` |
| **C2** | `over:streets=river&blind=0.2&known=0.01&only=raises@NAME`, beside it on the same hands: cheap, and it explains |

**The hands:** the same as D's, parts `d2-outside`, `d2-weak` (`KIND=`), `d2-strangers`, `d2-look`. No new piece after 14:00 UTC.

```
git fetch origin claude/anchored-1 && { [ -d ~/anchored-d2 ] || git worktree add --detach ~/anchored-d2 6f799905d; } && PART=d2-outside FROM=0 TO=700 bash ~/anchored-d2/docs/research/runs/anchored/full/helper.sh
```

The plan, the rule and the helper are commit e9a48ccc6 of this branch. A machine that still plays D may start D2 in its own checkout at once: it waits until D is through. The outside bot's small file and the card groups that D's helper made are used again.

**Practice marks** (80 hands, seed 1,319,651): D2 `outside` 212575dd504d, `formula` 10cb4d2469c5; D `outside` ce0ac6116b03, `formula` 55dd49ff075a. The new engine gives D the same marks as the old one gave on two other machines, so D is the same bot in both. The helper stops if a mark is another one. All tests of the `search` and `exam` code pass with the new engine: 52 programs, 416 passed, 0 failed, 12 left to the nightly run as ever (08:57 UTC).

**The rule** (the manager's, 08:26 UTC). D2 is the third try on the same hands, so its own bar is higher:

1. At `outside` D2 is at least **2.9 errors** above zero **and** at least +1.
2. At none of the four brakes is D2 2.5 errors below zero.
3. At `outside` D2 isn't 2 errors or more behind the better of `full` and D (the one with the higher figure there, on the same table numbers).
4. At no weak kind is D2 2 errors or more behind that one.

If all four hold, **D2 sits the exam**, in the place of `full` or D, also if neither of them passed its own test. If one fails, D2 is out and the table above decides as it stands. The exam judges the chosen one on hands of its own, so choosing the best of three here fools nobody.

**The program:** `read.py`, with `--d2` for D2's packed rows beside the others. **When:** D2's rows are opened once and together, after D's, when `d2-outside` has its 2,000 numbers and each weak kind has as many as `full` has, or whenever the manager says so without having looked at them.

**What it may cost:** points 3 and 4 don't ask that D2 is better, only that it isn't shown to be worse. With an error of 0.3 a D2 that is truly 0.3 worse than `full` passes point 3 most of the time. That is the price for fewer holes than D and fewer bad bets than `full`. And the holes were counted on the river alone: what the flop and the turn leave open isn't known for any of the three.

**The clock, set by the manager at 08:52 UTC, before anybody had seen a row:** D and D2 are both opened at 11:15 UTC at the latest, with the numbers that are there by then, earlier if everything is in: first D by its rule, then D2 by its own. If D2 has fewer than 1,200 numbers at `outside`, or fewer than 250 at one of the brakes, the manager hears it before anything is opened. `strangers` is read for each of the two on the numbers it has. Who plays what: `outside` 0 to 599 here, 600 to 1,099, 1,100 to 1,549 and 1,550 to 1,999 on three
other machines; `formula` 0 to 499, `amateur` and `learned` 0 to 449, as many as `full` has.

**What the exact attacker says about the turn: not known, and too big for tonight.** The program works on the river only. For the turn it would have to work out our river play after every line of the turn and for each of 48 river cards. The 407 rivers above took 0.8 core hours for eight ways to play, so about 0.8 core seconds for one river and one way. Three ways, 150 turns, about 8 lines and 48 cards each make about 40 core hours, 7 with a sample of 8 cards, and new code with tests before that. So for D2 the flop and the turn
are a guess from the river: the same solve and the same fence, so I expect the same order (fewer holes with only the bets held back), but nobody has measured it.

## The deciding test said yes: where does `full` win? (09:10 UTC)

`full` won its test at 09:00 UTC (`claude/search-road-1`): +2.25 ± 0.47 at `outside`, no brake. Its rows, street by street (`streets.py`), bb/100 more than the plain file:

| Table | Everything | Flop | Turn | River | The river's search alone |
| --- | --- | --- | --- | --- | --- |
| `outside`, 40,000 hands | **+2.25 ± 0.47** | +0.40 ± 0.12 | **+0.98 ± 0.17** | +0.87 ± 0.42 | +1.18 ± 0.45 |
| `strangers`, 20,000 | **+1.70 ± 0.60** | +0.31 ± 0.11 | **+1.29 ± 0.26** | +0.09 ± 0.53 | +0.24 ± 0.56 |
| `learned`, 9,000 | **+5.48 ± 1.03** | **+3.15 ± 0.59** | +1.77 ± 0.53 | +0.56 ± 0.65 | +0.44 ± 1.02 |
| `formula`, 10,000 | +2.77 ± 1.29 | **+2.69 ± 0.68** | +0.98 ± 0.71 | -0.90 ± 0.63 | +0.97 ± 0.88 |
| `amateur`, 9,000 | -0.45 ± 1.50 | -0.63 ± 0.30 | +1.33 ± 0.68 | -1.15 ± 1.27 | -0.53 ± 0.86 |

- **The turn wins at every table,** the flop at every table but `amateur`.
- **The river is the weak street:** no clear win outside `outside`, and below zero at two weak tables (within the errors). That is where C's rule won most in the exact count (`../README.md`: `amateur` +2.72, our stranger +2.08 over today's river search). So if D is better than `full`, I expect it there first.

**The order of reading, changed by the manager at 09:08 UTC, before anybody had seen a row of D or D2:** D is opened as soon as its `outside` rows are whole (about 10:00 UTC), with the weak rows it has by then, by the rule above. D2 stays as planned. **And who sits the exam is decided anew, because the bot that sits it has the council on top:** with the council, `full` loses 3.47 ± 1.03 at `amateur` (`claude/one-bot-1`), so it doesn't sit the exam as it is. D sits it if D is a yes at `outside` by the rule above **and** its best figure with the council on top is above -1 at each of the three weak kinds.
The table "Who goes to the exam" above is read all the same and printed, but the manager's rule decides. Those rows with the council aren't played here.
