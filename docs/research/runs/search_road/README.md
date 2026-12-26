# The road to full search on `big-tree`

25 and 26 December 2026, $0. Nothing here adopts a version or changes a gate, and nothing paid is started from here. ± is one standard error, wins are bb/100 (big blinds per 100 hands).

**The question:** what is the fastest and cheapest road to full search (flop, turn, river; pots of two first, bigger pots after that) on `big-tree` that wins against strangers, not only against copies of ourselves, and what does each step cost?

@@PLAIN@@

## 1. Leaf values for `big-tree`

Search on the flop stops at the turn card. For "the hand goes on from here" it needs a number for every pair of hands: the leaf value. Until now these numbers came from tables on disk, made for each file by a paid job.

| Way | On the disk | Making it, once | One flop, thinking time | What a perfect opponent wins from the flop's play |
| --- | --- | --- | --- | --- |
| **(a) Today's tables, all of them** | 304 GB | 10 to 13 hours, $17 to $20 (reckoned) | @@T_TABLE@@ | @@E_TABLE@@ |
| (a2) The same in half precision | 152 GB | the same | the same | +0.35 ± 0.77 worse in an old match, so not seen |
| (b) Half as many card groups | 76 GB, half precision 38 GB | about 3 hours, $5 (reckoned) | the same | not measured |
| (b2) Only the starts that training reached | about 107 GB on the lab file's count (35 of 100) | about a third | the same | the same, but the rest is checked down |
| (c) Solve the turn and river to the end inside the flop | 0 | 0 | hours (reckoned: 48 turn cards times 14 to 31 s, for every end of the flop) | the best there is |
| **(d) On the spot: play the file out on a few drawn cards** | **0** | **0** | @@T_LIVE@@ | @@E_LIVE@@ |

@@STEP1@@

- **Does the trainer's six-fold speed-up of 24 December help the tables?** By reading the code, no. That speed-up came from threads that no longer fight over the same rows. The table job never shared rows: each piece adds up its own sums. Not measured.
- **Where the prices in (a) come from:** R4's job was measured in a dry run and reckoned at 45,999 starts, 249 core hours, 5.0 hours, $7.64. `big-tree` has 118,590 starts of the turn with two players (counted, `leaf_ways count`) and more decisions behind each.
- **The turn needs help too.** Solved to the end of the hand it takes 14 to 31 s on one core. `live-turn=` stops it at the river card with the same kind of values: @@TURN@@

## 2. The weak point: what search believes about the others' hands

**Which guess it uses.** Everybody starts with every hand. At each move of another player, each hand is weighted by how often **our own file** makes that move with it. A strange bet size is read as a mix of the two nearest sizes our file knows. In the rounds that search played itself, our own hand is
weighted by what the search really played. Then the others' hands are mixed with 20% "could be anything".

**So a stranger is read as if he played our file.** Among copies that is right, among strangers it is wrong.

| What is known | Figure | Where |
| --- | --- | --- |
| What the wrong guess costs river search | 0.6 to 5.2 | the truth test, `../search_next/river/truth/RESULTS.md` |
| With the true hands known, search on a coarse lab file wins over it | 1.1 to 6.0 | the same |
| With the true hands known, search on the outside bot's fine file wins over it | 0.2 ± 0.2 at `learned`, 1.3 ± 0.3 among strong files | the same |
| Three better guesses for the river | all failed | `../search_next/river/better/RESULTS.md` |

**Why did full search hold up among strangers in the lab (X32), when river search didn't on the outside bot's file?** Not because of the guess: that is the same. The two tests had different **files in the seat**.

- X32's file had 10 card groups and a short training. It plays badly after the flop, so search had much to repair, more than the wrong guess costs. River search on such a file wins among strangers too (+1.8 ± 0.3), and among five of the outside bot (+2.2 ± 0.5).
- The outside bot's file has 200 groups and a long training. On its river little is left to repair (0.2 to 1.3 at the very most), and the wrong guess eats it.
- `big-tree` is a fine file. So the honest forecast for its **river** is the outside bot's, not X32's.
- **The flop and the turn are the hope.** On paper they hold 63% of what search repairs. The guess is younger there, and nobody has measured them on a fine file. That is what the lab test below asks.

**Is X32's +4.33 ± 1.69 worth believing?** As "search helps a coarse file among strangers", yes: 2.6 errors, and river search has shown the same with a much smaller error. Its size, no: with its 16 pairs of trainings as the unit the error is 1.9, two of its four strangers gave nothing (0.0 ± 4.2 and -1.1 ± 3.5), the file was
coarse, and no attacker played. For `big-tree` it says next to nothing.

**What would make full search fail in the exam:**

1. The gain is smaller than the exam can see (its chips are noisy, and search is slow). The new way of counting only the forks takes most of that away (section 4).
2. One kind of stranger loses clearly, as the small stranger did with R4's river (-1.74 ± 0.39). The more a file's play is unlike ours, the worse the guess.
3. The attackers. Search with leaf tables was never put before them after the flop (the run was priced at $8.88 and not bought). Search on the river passed.
4. The council: its weak-player models were priced against the file. With search under it they have to be measured again.

## 3. The lab test

@@LAB@@

## 4. What the real thing costs

**The first line, measured on 26 December, 00:28 UTC, on `big-tree` itself** (`big-tree-small`, sha256 05a2ae68...), on one core of a free machine with other programs beside it, among five copies, practice seeds, 430 hands:

| | Full search, values on the spot | River search |
| --- | --- | --- |
| A decision | 1.3 s on one core | 0.01 s |
| A hand, all its decisions together | 0.6 s | 0.005 s |
| Memory | 3.4 GB, no tables | the same |

@@PRICES@@

## 5. After that: what a world-class version still needs

@@AFTER@@

## Seeds

Block 1,318,911 to 1,318,960, "search-road", in `docs/research/seeds.json`, registered before the first counted hand.

| Seeds | Use |
| --- | --- |
| 1,318,911 | training the lab file to try programs on (10 card groups) |
| 1,318,912 | training the lab file that gets search (60 card groups) |
| 1,318,913 and 1,318,914 | training the stranger, and its own card groups |
| 1,318,921 to 1,318,925 | comparing ways to get leaf values |
| 1,318,931 to 1,318,940 | the lab test, a seed a row (`PLAN.md`) |
| 1,318,951 to 1,318,960 | practice and speed, never counted |
| the rest | held |
