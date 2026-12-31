# The kit: do moves that two files agree on win on the real files too?

31 December 2026, $0, free machines. **Status: tried with lab files; the engine's tests are running. Not started.**

In the lab they win: +6.2 ± 1.2 bb/100 on fresh hands over our thinking bot at two strangers' tables, +4.0 ± 1.2 at the outside bot's ([`../README.md`](../README.md), "Where two files agree"). The lab's files are coarse, and coarse files leave more behind. So: what is it worth on the real ones?

## What is compared

**Our whole best bot of today** ([`../../exam/braver/FROZEN_BRAVER.md`](../../exam/braver/FROZEN_BRAVER.md), to the letter: file, mend, council, thinking) **with the word `adviser=`, less the same bot without it.** Both sit in one chair on the same hands and share each solve (`forks`, `more:A than B`), so the difference is the agreed moves alone.

**Two second files, each less today's bot, on the same cards:**

- **`four-flopturn`:** our file's tree, four times the practice, finer card groups on the flop and the turn, **the same ones on the river**.
- **`near`:** our file's tree, 60 card groups of another making on every street, one hour of practice ([`../near.sh`](../near.sh)). Coarse, but other on the river too, which is where the lab's gain was. An hour's practice never gives the same file twice, so there is no sha256 to ask for: the kit writes the one it played with into its rows.

Neither sits at any of the tables.

- The word's numbers are its defaults: a move that both files put ahead by more than one error, by 1,000 play-outs each; never an all-in; no brake.

| Table: five of | Why |
| --- | --- |
| the outside bot | no relative of ours |
| `second` | our own making, card groups of another kind |
| `small` | our own making, very few groups |
| our own bot, thinking (`minds:`): `five` with its mend, solving on the flop, the turn and the river, its council shut, without the word | somebody who thinks |

## The rule, written before the first counted hand

It is read once, by `read.py`, when all four tables are whole. The clock, never a figure, says when a machine stops. **Before that nobody looks at a figure,** and `read.py` shows none: only how many evenings there are, and the errors.

**For each of the two second files by itself:**

- **YES** if all four tables together, each counted alike, are at least **2.8 errors** over nothing, and no single one is 2 errors behind. (The manager asked for 2.5 for one file. With two there are two chances: 2.8 for each keeps the chance that either passes by luck at 1 in 200, where one file at 2.5 has 1 in 160.)
- **NO** otherwise.

**If both hold,** `four-flopturn` goes into the next exam, unless `near` is ahead of it by 2.5 errors, hand by hand. If one holds, that one. Never both.

**NOT YET** as long as the error of all four together is over 0.5 bb/100 for either of them, or a table has fewer than 8 evenings. Then more evenings are played, and still no figure is shown.

**The errors alone may be looked at once after the first rounds** (the manager's word, 04:45 UTC), and again when the time that this names is over: `read.py` shows them, how many evenings there are, and how many more hours of one machine it needs, and no figure.

**What a YES doesn't say:** nothing about weak tables, where the word works too when the council leaves the file's move alone, and nothing about an enemy who holds both files ([`../README.md`](../README.md), "What a clever enemy makes of it"). Both belong into the exam.

## The sizes

Measured on 31 December, 05:15 to 05:55 UTC, with the lab's files on practice seeds (`near` as the second file), evenings of 150 hands:

| Table | Hands | Noise of one hand, blinds | Seconds of one core a hand |
| --- | ---: | ---: | ---: |
| `second` (the lab's stranger B), a fortieth of our hands asked | 1,200 | 4.7 (1.5 without its largest hand) | 1.0 |
| the same, a tenth of them | 1,200 | 2.9 (1.7) | 1.8 |
| `small` (the lab's stranger A), a fortieth | 600 | 2.2 (1.8) | 0.8 |
| the outside bot, a fortieth | 600 | 0.9 (0.8) | 0.7 |
| five of ours, who think, a fortieth | 600 | 0.4 (0.3) | 1.9 |

- **The noise is a few huge pots.** One hand of 1,200 was worth -155 blinds: a stranger shoves 90 into 20 on the river, both our files say fold, and he had nothing. So a figure from few hands says nothing here, and nobody should want to look at one.
- **So at each decision not only the dealt hand is judged** but a twentieth of all the hands that we could hold (`--own-parts 20`, about 60 hands), each against every hand that the others could hold by their own chances (`--ways all`).
- **48 rounds,** each a block of 8 evenings of 150 hands at every table: 57,600 hands a table. By the noise above that is an error of about **0.35 bb/100 for all four together.** The bar for reading is 0.5.
- **What it can see:** a gain of 1.5 passes in 19 of 20 kits, one of 1.0 in 2 of 3. Under 0.9 the kit will most likely say no.

**The clock:** before its blocks every machine asks both bots the same moves of 30 hands, one after the other, with nothing beside them. In the lab the word adds a tenth of a second to a move on the flop and the turn.

**How long:** a round of all four tables took 31 minutes of one machine at the lab's speed. The real files are bigger; at half the speed 48 rounds are 50 machine hours: **8 machines, about 6 hours,** at best 3.

**Seeds** (block 1,321,981 to 1,322,020): the clock 1,321,981; the tables 1,321,982 (the outside bot), 983 (`second`), 984 (`small`), 985 (our own); practice 1,322,001 to 1,322,005.

## For the free machines

Four cores, 15 GB of memory and 5 GB of disk, $0. Each needs **`five` in its small form with its mend, `four-flopturn` in its small form, `small`, `second` and the outside bot.** Without `five`, its mend or `four-flopturn` it says so and stops; without one of the strangers it leaves out his tables and says so. The program finds them by their sha256 in the exams' usual places (`~/bots/five`, `~/bots/four-flopturn`, `~/bots/stranger`, `~/bots/second`, `~/braver-exam/B`, `~/thinker-exam/B`, `~/bots/outside`), and builds card groups that aren't there (20 minutes each).

**On machine K of N:**

```
git fetch origin <COMMIT>; git worktree add --detach ~/two-files-tree <COMMIT>; cd ~/two-files-tree
COMMIT=<COMMIT, whole> MACHINE=K/N BRANCH=<the machine's own branch> bash docs/research/runs/strong_map/kit/play.sh
bash docs/research/runs/strong_map/kit/play.sh look
bash docs/research/runs/strong_map/kit/play.sh stop
```

The first line, once, gives it a tree of its own, so nothing that the machine works on is touched. The second one starts it. `look` says what it is doing, `stop` stops it when something else goes first; at most the block in play is lost (10 to 20 minutes). After that, or after any other stop, the start line goes on where it was. It ends by itself when its share is played, or after 10 hours (`MINUTES=`, `UNTIL=`). The rows are pushed unread every 15 minutes, on top of what the machine's own branch holds, one file and nothing else (so before it pushes work of its own it pulls), and the last headline says ALL ITS ROWS ARE THERE.

**If too few machines hold the outside bot,** its table alone goes to those that do, on fresh evenings: the same start line with `ONLY=outside MACHINE=K/N` (8 machine hours at half the lab's speed).

**Tried here on 31 December, 06:15 to 06:45 UTC,** with the lab's files, blocks of 2 evenings of 20 hands, practice seeds, from a tree of its own, pushing to a copy of the repository: one machine with two rounds of all four tables, stopped on purpose in the middle of the clock and started again; the same once more with its folder gone (it took its rows from the branch and played nothing twice); then one round as 1/2 and 2/2, whose rows are the same to the last digit as the one machine's; then the outside bot's table alone. Every row, push and headline was there, and `read.py` showed errors and no figures.

**What couldn't be tried here:** the real files, their checks by sha256, and the building of their card groups. If one of them isn't the exam's own, the machine's headline says so at once.

**To read it, once, when all are done:** `python3 docs/research/runs/strong_map/kit/read.py <all the packs, rows/*.tar.xz of each branch>`.
