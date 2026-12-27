# What could come after `five`? More bet sizes, counted first ($0)

**ANSWER of the count (22:27 UTC, 26 December 2026): not in pots of three or more players, but on the turn and the river in pots of two.** There five sizes instead of three cost 19% more places, and the tree then knows 5 to 11 points more of the weak players' bets. `five` had gained 3 to 6 points over today's tree. **Whether that wins anything is tested next, at $0, with the rule below.** Nothing is proposed, nothing is launched, and `five`'s exam doesn't depend on it.

## The count

`five` knows one bet size in pots of three or more (half the pot on the flop, 0.66 on the turn and river) and three on the turn and river in pots of two (0.5, 1, 1.5). "Known" is the share of all bets and raises of these players, by the chips in the pot, that lie within a tenth of a size of the tree. 200 card groups.

| Tree | Billion places | Against `five` | Known: folk, formula, amateur, learned |
| --- | --- | --- | --- |
| Today's tree | 8.25 | +50% | 42, 33, 37, 38% |
| **`five`** | **5.50** | | **47, 36, 41, 44%** |
| Three or more: two sizes on the flop (0.33, 0.75) | 10.14 | +84% | 46, 37, 42, 44% |
| Three or more: three on the flop (0.33, 0.66, 1) | 12.33 | +124% | 48, 38, 43, 45% |
| Three or more: two on the turn and river (0.4, 0.9) | 13.08 | +138% | 47, 35, 41, 44% |
| Three or more: two on every street | 23.84 | +334% | 46, 36, 42, 44% |
| Three or more: raises of half the pot instead of the pot | 8.08 | +47% | 47, 36, 41, 44% |
| Pots of two: raises of 0.4 and 1 instead of 0.75 | 5.84 | +6% | 47, 36, 41, 44% |
| Pots of two: five sizes on the turn (0.33, 0.5, 0.75, 1, 1.5) | 5.89 | +7% | 50, 41, 45, 47% |
| Pots of two: five sizes on the river | 5.97 | +9% | 50, 42, 46, 46% |
| **Pots of two: five sizes on both (`late`)** | **6.53** | **+19%** | **53, 47, 51, 49%** |

- **Why pots of three or more are so dear:** every size there is followed by the answers of two, three or four others, and the tree of the later streets hangs on each of them. Weak players do bet there often (the folk 22 times in 100 hands on the flop), but the pots are small at that point: 1.9 big blinds a hand, against 4.4 and 5.4 on the turn and river in pots of two.
- **Why the turn and river are cheap:** few places hang on them, and `five` shares its places between pots of like depth.
- **What this can't say:** that knowing more bets wins more. The first look at the next tree found that knowing a size pays mostly against the one who bets it. So it has to be played.
- **The re-raises before the flop are counted alike for all trees here,** so what `five` gained over today's tree there is missing from its row.

Trees: [`trees.txt`](trees.txt), counts: [`results/counts.txt`](results/counts.txt), the share known, place by place: [`results/known.txt`](results/known.txt) (`../sizes.py` with [`menus.txt`](menus.txt)).

## The test: `late` against `five` with 60 card groups *(plan, written before anything was trained)*

**What:** `late` is trained for 160 minutes with 60 card groups on the machine that trained `five` so, with the same card tables, and plays the same cards against the same opponents. $0, one training, about 3 and a half hours.

**The rule, read once when `late60.sh` says "finished".** The errors here are the cards' together with 0.2 for the luck of a pair's trainings, about 0.22 among strangers and 0.25 at the weak tables:

| What comes out | What I say |
| --- | --- |
| Among strangers at least +0.30 and at the weak tables not behind by 2 errors, **or** at the weak tables at least +0.50 and among strangers not behind by 2 errors; and neither fcpa6 nor wide-T wins more by 2 errors of the cards | **Yes: a second pair of trainings is worth it,** with new seeds. Only both pairs together could become a proposal |
| Anything else | **No, closed.** `five`'s sizes stay |

- **One pair can't show a lead of 0.3.** A tree that is no better passes this line by luck about one time in ten. That is why a yes only buys a second pair, which costs nothing but time.
- **What I expect:** +0.2 to +0.5 at the weak tables and about +0.2 among strangers. So a no is at least as likely as a yes.
- **What could go wrong:** `late` gets fewer rounds in the same time, and 60 card groups aren't 200. `five`'s lead over today's tree was still growing after 160 minutes, so a new tree may look a little worse here than it is.
- **The bigger doubt: our best bot thinks** (since 22:05 UTC, 26 December, on the flop, turn and river in pots of two, just where `late` has its new sizes; added at 22:45 UTC, before any figure). There it already puts the others' real bets into its own sum, so what the file gains by knowing them mostly falls away. On the other hand it bets only sizes of its file, and never a move that the file makes less than one time in a hundred. So `late` would give it two more bets of its own. Which of the two weighs more can't be read off this test. **So even two good pairs would first have to show their lead with the thinking switched on.**
- **What it would cost at full size:** 19% more places are about 78 GB in training instead of 66, and about a fifth more time for the same practice. The owner decides that, and only after `five`'s exam.
- **Trade-offs:** none is new. The training goes by the clock, and `late` gives up no size that `five` has.
- **It gives way:** if the manager needs this machine, it is stopped.
- **It runs since 22:38 UTC, 26 December,** done at about 02:15 UTC. The trial went through before it: 13 tables of `five` again, the same hands digit for digit, then two minutes of training and every table.

`LAB=/home/user/lab bash docs/research/runs/next_tree/after_five/late60.sh`, then `python3 late60.py OUT`. The training's seed is 1,319,718 (the trial's 1,319,730), and the deals are 1,318,803 to 1,318,806, as for `five`. The reading was tried with `wide`'s rows in `late`'s place and gave the figures known since 20:33 UTC with the sign turned.
