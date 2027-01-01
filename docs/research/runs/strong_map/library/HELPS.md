# Does the library help?

**Plan and rule, 1 January 2027, 03:18 UTC, before the first counted hand.** $0, one container of four cores. It adopts nothing.

**Like you're five:** our robot thinks better on the last card when it half believes that the other one plays like one of its playbooks. It has five of them. Last night we made six more, each with a habit of its own ([README.md](README.md)). Does it win more when it may look into all eleven? Or are five enough, and the rest only takes up room?

## What is asked

Our best bot's file `five` with its mend sits among five of a strong player, by the manager's rulers on `claude/gifted-hypatia-gvgjrh` (engine of its commit f0763a460):

1. **The river, pots of two** ([`brake.sh`](https://github.com/kvnwg/pokerscribe/blob/claude/gifted-hypatia-gvgjrh/docs/research/runs/lean_on_several/brake.sh), `truth`): the bot thinks and leans with three quarters of trust and **without the brake** (`lean=0.75&lean-known=0`, [BRAKE.md](https://github.com/kvnwg/pokerscribe/blob/claude/gifted-hypatia-gvgjrh/docs/research/runs/lean_on_several/BRAKE.md)), all files alike. *Changed before the first counted hand:* the manager had named `whom.sh` (`strong_map`) for this. On practice hands it needs about 40 times the machine time of `truth` for the same error of "b less a" (sd a hand 167 bb/100 at 0.023 s against 17 at 0.05 s), because it pays the one hand that was dealt, while `truth` works out each river over all hands of both. It is the program that BRAKE.md was decided with, and it plays whole rivers by each form, not one decision at a time.
2. **Before the flop, facing a raise** ([`before.sh`](https://github.com/kvnwg/pokerscribe/blob/claude/gifted-hypatia-gvgjrh/docs/research/runs/strong_map/before.sh)): it plays the move with the largest mean lead over its files, wherever that is ahead of its own mix by more than the error of that mean.

| Form | Leans on | Files | Asked |
| --- | --- | ---: | --- |
| **a** | `five` and the four (`near`, `elder`, `other`, `coarse`): as it is now | 5 | river, before the flop |
| **b** | `five`, the four and the six | 11 | river, before the flop |
| **c** | `five` and the six | 7 | river; before the flop as a look |
| **d** | `five` and the two of the six that lie furthest from everybody | 3 | river; before the flop as a look |

**Which two are in d** is settled before the first counted hand, by spread alone: how far a file's mix of moves on the river is from each of the other ten files (0 the same, 1 never the same move), the mean of the ten; the two with the largest mean. My page had this against `five` only, so it was measured for all pairs (100 sessions of 300 hands each way round, seed 1,323,259, [`spread.sh`](spread.sh)). **They are `drip` and `hammer`:**

| | five | near | elder | other | coarse | pot | drip | hammer | quick | careful | caller | mean of the ten |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| five |  | 0.21 | 0.21 | 0.40 | 0.27 | 0.32 | 0.46 | 0.40 | 0.38 | 0.26 | 0.25 | 0.315 |
| near | 0.21 |  | 0.18 | 0.38 | 0.25 | 0.32 | 0.45 | 0.39 | 0.37 | 0.23 | 0.23 | 0.301 |
| elder | 0.21 | 0.18 |  | 0.38 | 0.25 | 0.33 | 0.45 | 0.39 | 0.37 | 0.25 | 0.22 | 0.303 |
| other | 0.40 | 0.38 | 0.38 |  | 0.39 | 0.40 | 0.47 | 0.40 | 0.39 | 0.40 | 0.38 | 0.399 |
| coarse | 0.27 | 0.25 | 0.25 | 0.39 |  | 0.35 | 0.46 | 0.38 | 0.39 | 0.25 | 0.25 | 0.324 |
| pot | 0.32 | 0.32 | 0.33 | 0.40 | 0.35 |  | 0.50 | 0.34 | 0.38 | 0.32 | 0.36 | 0.363 |
| drip | 0.46 | 0.45 | 0.45 | 0.47 | 0.46 | 0.50 |  | 0.50 | 0.46 | 0.48 | 0.44 | 0.468 |
| hammer | 0.40 | 0.39 | 0.39 | 0.40 | 0.38 | 0.34 | 0.50 |  | 0.38 | 0.37 | 0.40 | 0.393 |
| quick | 0.38 | 0.37 | 0.37 | 0.39 | 0.39 | 0.38 | 0.46 | 0.38 |  | 0.39 | 0.39 | 0.389 |
| careful | 0.26 | 0.23 | 0.25 | 0.40 | 0.25 | 0.32 | 0.48 | 0.37 | 0.39 |  | 0.27 | 0.321 |
| caller | 0.25 | 0.23 | 0.22 | 0.38 | 0.25 | 0.36 | 0.44 | 0.40 | 0.39 | 0.27 |  | 0.320 |

- `hammer` is ahead of `quick` by a hair (0.393 and 0.389), so another sample could have picked `quick`. The rule was written first and it stays.
- Two bets of different size count as different moves here, so a menu of one's own makes a file look far away. The leaning takes a file's bet for the nearest size in the solve, so there these files are nearer to each other than the table says.
- **Four of the six are far from everything that was there; the two with a leaning aren't:** `near`, `elder`, `coarse`, `five`, `careful` and `caller` lie close together (0.18 to 0.27), and `drip`, `other`, `hammer`, `quick` and `pot` each far from nearly everybody (0.32 to 0.50).

**The tables:** five of `small`, five of `second`, five of `big-tree` (ours, before `five`, with the same 200 card groups as `five`, so it is a relative). `small` and `second` also sit in our exams. The six files were made without a look at them, and no file is chosen by them here; but a yes from this page has seen them once, and an exam with them is a little less fresh for it.

Seeds: the river 1,323,241 (`small`), 242 (`second`), 243 (`big-tree`); before the flop 244 to 246; 247 to 249 not needed (the enemy is asked on the river's own hands); if it is between, 251 to 256; the spread 259; practice 271 to 279, never counted.

## The rule

Each figure is a form less **a** on the same decisions, bb/100 over all hands, the three tables alike; e is one standard error. Read once, when all three tables of a place are there.

- **A form goes on** at a place if it is ahead of a by 2.5 errors at the three tables together and behind by 2 errors at none. On the river b, c and d are read by this line (that one of three passes by luck alone: under 2 in 100), before the flop only b.
- **If several go on at the river,** the one with the largest lead; among those within one error of each other the one with the fewest files.
- **More files cost memory and time, so a tie means the four stay.** What b costs is written beside its figure.
- **Between:** the best form of a place is 1.5 to 2.5 errors ahead, and behind by 2 errors at no table. Then as many fresh hands once more for that form alone, both together at 2.7 errors, no third time.
- **The headline:** *yes* if a form goes on at one of the two places; *between* if none does and one is between; else *no*. River and before the flop are two parts of the bot, so each keeps its own answer.
- **Only after a yes on the river:** what an enemy who knows everything wins from a and from the form that goes on, on the same 20,000 hands a table with `attack` ([`brake.sh`](https://github.com/kvnwg/pokerscribe/blob/claude/gifted-hypatia-gvgjrh/docs/research/runs/lean_on_several/brake.sh)). If he wins more from it by 2 errors, that stands in the headline and the manager decides.

**How many hands,** set from the practice's errors without a look at a mean (800 practice hands at `second`, seed 1,323,272): **the river 20,000 hands a table,** as in BRAKE.md. By the practice that gives an error of about 0.07 for b less a, 0.12 for c and 0.18 for d, the three tables together. Before the flop the number follows from its own practice, and is written here before its first counted hand.

**What I expect:** hardly anything on the river. In the lab the right family of files was worth far more than a wrong one, but the bot counts all files alike, and among eleven the right one has a smaller voice than among five. Before the flop perhaps +0.1 to +0.3 from calmer means.

## What it can't say

- Before the flop it is one decision at a time: everything after the changed move is played by the file. On the river it is the whole river. Nothing about the flop, the turn, three or more in, or whole evenings.
- **All files count alike here.** Listening more to the file he plays like is another question ([WHOM.md](https://github.com/kvnwg/pokerscribe/blob/claude/gifted-hypatia-gvgjrh/docs/research/runs/strong_map/WHOM.md)), and a library could help there even if it doesn't here.
- Three strangers, two of them cousins of our own trainer, one a relative of our file. Nobody here thinks, and nobody is weak.
- Files with habits of their own are made for strangers who have such habits. None of the three is known to have one.

## Where it stands

- **All files are here** and are the right ones by their sha256, and all card groups are the same as the manager's.
- **The programs:** [`helps.sh`](helps.sh) plays the rows, [`helps_read.py`](helps_read.py) reads them by the rule above. On made-up rows it finds a lead that was put in, and on rows of five files it says the same as the manager's `before_read.py` to the last digit.
- **04:44 UTC: the river begins.** One program needs 13 GB of memory with all eleven files, and four minutes to open them. About 20 minutes a table, `second`, `big-tree`, `small`. Nobody reads before all three are there.
