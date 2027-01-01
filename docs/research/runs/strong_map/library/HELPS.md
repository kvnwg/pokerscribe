# Does the library help?

**Plan and rule, 1 January 2027, 03:18 UTC, before the first counted hand.** $0, one container of four cores. It adopts nothing.

**Like you're five:** our robot thinks better on the last card when it half believes that the other one plays like one of its playbooks. It has five of them. Last night we made six more, each with a habit of its own ([README.md](README.md)). Does it win more when it may look into all eleven? Or are five enough, and the rest only takes up room?

## What is asked

Our best bot's file `five` with its mend sits among five of a strong player, one decision at a time, as in the manager's two rulers on `claude/gifted-hypatia-gvgjrh`, which are taken as they are (engine of its commit f0763a460):

1. **The river, pots of two** ([`whom.sh`](https://github.com/kvnwg/pokerscribe/blob/claude/gifted-hypatia-gvgjrh/docs/research/runs/strong_map/whom.sh), `strong_map`): the bot thinks and leans with three quarters of trust and **without the brake** (`lean=0.75&lean-known=0`, [BRAKE.md](https://github.com/kvnwg/pokerscribe/blob/claude/gifted-hypatia-gvgjrh/docs/research/runs/lean_on_several/BRAKE.md)), all files alike.
2. **Before the flop, facing a raise** ([`before.sh`](https://github.com/kvnwg/pokerscribe/blob/claude/gifted-hypatia-gvgjrh/docs/research/runs/strong_map/before.sh)): it plays the move with the largest mean lead over its files, wherever that is ahead of its own mix by more than the error of that mean.

| Form | Leans on | Files | Asked |
| --- | --- | ---: | --- |
| **a** | `five` and the four (`near`, `elder`, `other`, `coarse`): as it is now | 5 | river, before the flop |
| **b** | `five`, the four and the six | 11 | river, before the flop |
| **c** | `five` and the six | 7 | river; before the flop as a look |
| **d** | `five` and the two of the six that lie furthest from everybody | 3 | river; before the flop as a look |

**Which two are in d** is settled before the first counted hand, by spread alone: how far a file's mix of moves on the river is from each of the other ten files (0 the same, 1 never the same move), the mean of the ten; the two with the largest mean. My page had this against `five` only, so it is measured first for all pairs.

**The tables:** five of `small`, five of `second`, five of `big-tree` (ours, before `five`, with the same 200 card groups as `five`, so it is a relative). `small` and `second` also sit in our exams. The six files were made without a look at them, and no file is chosen by them here; but a yes from this page has seen them once, and an exam with them is a little less fresh for it.

Seeds: the river 1,323,241 (`small`), 242 (`second`), 243 (`big-tree`); before the flop 244 to 246; the enemy 247 to 249; if it is between, 251 to 256; the spread 259; practice 271 to 279, never counted.

## The rule

Each figure is a form less **a** on the same decisions, bb/100 over all hands, the three tables alike; e is one standard error. Read once, when all three tables of a place are there.

- **A form goes on** at a place if it is ahead of a by 2.5 errors at the three tables together and behind by 2 errors at none. On the river b, c and d are read by this line (that one of three passes by luck alone: under 2 in 100), before the flop only b.
- **If several go on at the river,** the one with the largest lead; among those within one error of each other the one with the fewest files.
- **More files cost memory and time, so a tie means the four stay.** What b costs is written beside its figure.
- **Between:** the best form of a place is 1.5 to 2.5 errors ahead, and behind by 2 errors at no table. Then as many fresh hands once more for that form alone, both together at 2.7 errors, no third time.
- **The headline:** *yes* if a form goes on at one of the two places; *between* if none does and one is between; else *no*. River and before the flop are two parts of the bot, so each keeps its own answer.
- **Only after a yes on the river:** what an enemy who knows everything wins from a and from the form that goes on, 5,000 hands a table ([`brake.sh`](https://github.com/kvnwg/pokerscribe/blob/claude/gifted-hypatia-gvgjrh/docs/research/runs/lean_on_several/brake.sh)). If he wins more from it by 2 errors, that stands in the headline and the manager decides.

**How many hands** is set from the practice's errors, without a look at a mean, and written here before the first counted hand.

**What I expect:** hardly anything on the river. In the lab the right family of files was worth far more than a wrong one, but the bot counts all files alike, and among eleven the right one has a smaller voice than among five. Before the flop perhaps +0.1 to +0.3 from calmer means.

## What it can't say

- One decision at a time: everything after the changed move is played by the file. Nothing about the flop, the turn, three or more in, or whole evenings.
- **All files count alike here.** Listening more to the file he plays like is another question ([WHOM.md](https://github.com/kvnwg/pokerscribe/blob/claude/gifted-hypatia-gvgjrh/docs/research/runs/strong_map/WHOM.md)), and a library could help there even if it doesn't here.
- Three strangers, two of them cousins of our own trainer, one a relative of our file. Nobody here thinks, and nobody is weak.
- Files with habits of their own are made for strangers who have such habits. None of the three is known to have one.

## Where it stands

- **All files are here** and are the right ones by their sha256: `small` since 03:19 UTC, `second` and the four before it. The missing card groups are being built.
- **The programs:** [`helps.sh`](helps.sh) plays the rows (the manager's two scripts with other files, forms, tables and seeds), [`helps_read.py`](helps_read.py) reads them by the rule above. On made-up rows it finds a lead that was put in, and on rows of five files it says the same as the manager's `before_read.py` to the last digit. [`spread.sh`](spread.sh) and [`spread_read.py`](spread_read.py) settle which two files are in d.
- Next: the card groups, the spread, then practice hands for the errors, then the first counted hand.
