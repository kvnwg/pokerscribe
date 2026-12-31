# The kit: do moves that two files agree on win on the real files too?

31 December 2026, $0, free machines. **Status, 08:51 UTC: ready at commit ea08949828dde20d33a6cb2ed1005b72ea019636. Every test of the exam and the searcher passes, and it was tried with lab files. Not read.**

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

Each second file is read once, by `read.py`, when its own four tables are whole (09:05 UTC, before anybody saw a figure: `near` sits on one machine alone and will take hours longer, so `four-flopturn` doesn't wait for it). The clock, never a figure, says when a machine stops. **Before that nobody looks at a figure,** and `read.py` shows none: only how many evenings there are, and the errors.

**For each of the two second files by itself:**

- **YES** if all four tables together, each counted alike, are at least **2.8 errors** over nothing, and no single one is 2 errors behind. (The manager asked for 2.5 for one file. With two there are two chances: 2.8 for each keeps the chance that either passes by luck at 1 in 200, where one file at 2.5 has 1 in 160.)
- **NO** otherwise.

**If both hold,** `four-flopturn` goes into the next exam, unless `near` is ahead of it by 2.5 errors, hand by hand. If one holds, that one. Never both.

**NOT YET,** for a second file, as long as its error of all four together is over 0.5 bb/100, or a table has fewer than 8 evenings with it. Then more evenings are played, and still no figure is shown.

**The errors alone may be looked at once after the first rounds** (the manager's word, 04:45 UTC), and again when the time that this names is over: `read.py` shows them, how many evenings there are, and how many more hours of one machine it needs, and no figure.

**What a YES doesn't say:** nothing about weak tables, where the word works too when the council leaves the file's move alone, and nothing about an enemy who holds both files ([`../README.md`](../README.md), "What a clever enemy makes of it"). Both belong into the exam.

## The sizes

Measured on 31 December with the lab's files on practice seeds. Noise and time are those of one hand at one table, in blinds and in seconds of one core.

| `second` (the lab's stranger B), 1,200 hands | Noise | Time |
| --- | ---: | ---: |
| the dealt last card, a fortieth of our hands | 4.7 | 1.0 |
| the same, a tenth of them | 2.9 | 1.8 |
| **8 last cards**, a twentieth, two second files | 1.2 and 0.9 | 2.4 |
| **24 last cards, a fortieth, two second files** (600 hands; the kit's) | **0.9 and 1.0** | 2.8 |

- **The noise is a few huge rivers.** One hand of 1,200 was worth -155 blinds in the first line: a stranger shoves 90 into 20 on the last card, both our files say fold, and he had nothing. So a figure from few hands says nothing here, and nobody should want to look at one.
- **So every river of two is played with 24 last cards** instead of the dealt one, each to its end and each counting a 24th (`--last-cards`, new in `engine/crates/exam/src/forks.rs`; any of them could as well have been dealt, so the mean stays: a test). A river takes hardly any thinking.
- **And at each decision not only the dealt hand is judged** but a fortieth of all the hands that we could hold, about 30, each against every hand that the others could hold by their own chances (`--own-parts 40`, `--ways all`).
- Together that is a twentieth of the first line's variance, for three times its time and with two arms in place of one.

**The order.** `second` and `small`, which are noisy, come every round; the outside bot and the thinkers every other round, since the thinkers take twice as long and swing half as much. Each table still counts alike in the end.

**So long it takes. This is an estimate, good to a factor of two** (the lab's noise; its times, two and a half times over, which is what the manager's first block on the real files says: 8 minutes against 3.3 here). Two rounds are 4 evenings each of the outside bot and the thinkers and 8 each of `second` and `small`: about 2 hours of one machine, and an error of about 1.1 bb/100 for all four tables.

| Error of all four together | Rounds | Hours of machines |
| --- | ---: | ---: |
| 0.5 (what the rule asks) | 10 | 9 |
| 0.25 | 37 | 37 |

So ten machines from 09:00 UTC are near 0.25 for `four-flopturn` at about 13:00. **`near` on one machine isn't enough by then:** four hours give an error of about 0.75, and 0.5 takes about nine. It needn't cost anybody else an hour of practice: that machine plays on alone until about 18:00 UTC. `read.py` says after the first rounds how it really is.

**The clock:** before its blocks every machine asks both bots the same moves of 30 hands, one after the other, with nothing beside them. In the lab the word adds a tenth of a second to a move on the flop and the turn.

**Seeds** (block 1,321,981 to 1,322,020): the clock 1,321,981; the tables 1,321,982 (the outside bot), 983 (`second`), 984 (`small`), 985 (our own); practice 1,322,001 to 1,322,005.

## The start

**The manager's machine alone** (four cores, 15 GB of memory, 5 GB of disk, $0). It needs `five` in its small form with its mend, `four-flopturn` in its small form, `small`, `second`, the outside bot, and `near` with its cards. All but `near` are found by their sha256 in the exams' usual places (`~/bots/five`, `~/bots/four-flopturn`, `~/bots/stranger`, `~/bots/second`, `~/braver-exam/B`, `~/thinker-exam/B`, `~/bots/outside`); card groups that aren't there are built (20 minutes each). Without `five`, its mend or `four-flopturn` it says so and stops; without `near` that arm is left out, without a stranger his tables, and it says so.

```
git fetch origin <COMMIT>; git worktree add --detach ~/two-files-tree-2 <COMMIT>; cd ~/two-files-tree-2
COMMIT=<COMMIT, whole> MACHINE=1/1 BRANCH=<a branch of its own> SECOND_ADVISER=<near.bps> SECOND_ADVISER_CARDS=<folder k60n> UNTIL=2026-12-31T12:30Z bash docs/research/runs/strong_map/kit/play.sh
bash docs/research/runs/strong_map/kit/play.sh look
bash docs/research/runs/strong_map/kit/play.sh stop
```

- Without `SECOND_ADVISER=` it looks for `~/bots/near/near.bps` and `~/abstraction/k60n`. It has to be the same file after every stop; another one is refused.
- The first line, once, gives it a tree of its own, so nothing that the machine works on is touched. `look` says what it is doing, `stop` stops it when something else goes first; at most the block in play is lost (4 evenings, about 10 to 20 minutes). After that, or after any other stop, the start line goes on where it was. With a later `UNTIL=` it plays longer.
- The four tables come in turn, a block each. The rows are pushed unread every 15 minutes, on top of what the branch holds, one file and nothing else (so before anybody pushes other work there, pull). The last headline says how many blocks are there.
- **The machine with `near` plays rounds of its own: `MACHINE=1/1 FROM=200`** (from commit 74b6c7d9357c2882c9cc7d98d978225437bdfaa7 on). As 1/10 it would get `small` nine times in its first ten blocks (the ten together get every table evenly, one alone doesn't), and `near` has nobody but that machine.
- **More machines:** the same line with `MACHINE=K/N`. Those that have `near` need the very same `near.bps`; those without it leave that arm out, and `near` counts on the others alone. If only some hold the outside bot, its table alone: `ONLY=outside MACHINE=K/N`, on evenings of its own.
- **The first kit (commit ce63a8097) plays other hands with other noise, and its rows are never read here.** This one has a folder of its own (`~/two-files-2`), its own packs (`kit/rows-2/`), and doesn't start as long as the first still runs on the machine: `stop` from that one's tree first. Card groups that the first one built are used.

**How long is enough?** `python3 -B docs/research/runs/strong_map/kit/read.py rows/*.tar.xz` says it after the first two rounds, by the errors alone. **To read it, once,** the same line when it no longer says NOT YET.

## Several files (built 31 December, off; not to be played before the lab has said yes)

**Status, 13:29 UTC: NOT STARTED, by the manager's word: `four-flopturn` and `big-tree` have the same river groups as `five`, so it would ask one mistake three times. A panel of files with their own cards is tested in its place. The lab said yes to the form itself. Ready at commit fc043364f6de9b5078a0bbc2d3340e18ac06ee4c. Every test of the searcher, the exam and the arena passes; tried with lab files as 1/1 with `near` and as 2/2 without it. Not tried here: the real files.**

[`../README.md`](../README.md), "More advisers": in the lab the move that is ahead by the most *on average* over four files beats the pair on hands that had been looked at. On 36,000 fresh hands there it did so again (+4.1 ± 1.1 over the pair, 13:14 UTC), so this asks it of the real files.

**One arm more, `several`:** today's best bot with `five`, `four-flopturn`, `big-tree` and `near` asked together (`adviser=` for the first, `adviser-and=` for the others, `adviser-form=mean`), less today's bot, beside the pairs on the same cards. `SEVERAL=four-flopturn+big-tree` leaves `near` out, for machines without it; all machines of one reading have to ask the same files.

**The rule, before anything of it is counted.** It is a question of its own on evenings that nobody has played (rounds 400 and on), read once by `read.py`, with the same NOT YET as above:

- **YES** if `several` is at least 2.8 errors over nothing at all four tables together, and at no single one 2 errors behind.
- **It goes into the exam in the place of the pair** that this kit's first reading chose only if it is ahead of that pair by **2.5 errors**, hand by hand on these new evenings. Otherwise the pair stays: it asks fewer files and takes less time.

```
SEVERAL=1 COMMIT=<COMMIT, whole> MACHINE=K/N BRANCH=<a branch of its own> SECOND_ADVISER=<near.bps> SECOND_ADVISER_CARDS=<folder k60n> UNTIL=... bash docs/research/runs/strong_map/kit/play.sh
SEVERAL=1 bash docs/research/runs/strong_map/kit/play.sh look        (and stop)
```

`big-tree` is looked for in `~/bots/big-tree` by its sha256; its card groups are `five`'s. The folder is `~/two-files-several-2`, the packs are `kit/rows-several-2/`, and it doesn't start as long as another kit of this kind runs on the machine.

## Tried here

**31 December, 06:15 to 06:45 UTC,** with the lab's files and one second file, blocks of 2 evenings of 20 hands, practice seeds, from a tree of its own, pushing to a copy of the repository: one machine with two rounds of all four tables, stopped on purpose in the middle of the clock and started again; the same once more with its folder gone (it took its rows from the branch and played nothing twice); then one round as 1/2 and 2/2, whose rows are the same to the last digit as the one machine's; then the outside bot's table alone. Every row, push and headline was there, and `read.py` showed errors and no figures.

**07:35 to 09:05 UTC,** with 24 last cards and two second files (the lab's `near` as the first, stranger A's file as the second): blocks of 4 evenings of 100 hands at three tables and of 2 at `small`; stopped in the middle and gone on with; then the shares 1/1 and 2/2, `ONLY=outside MACHINE=2/2`, `FROM=200`, a machine without the second of the files, and one where the first kit still runs (it refuses, and says how to stop that). The reader takes packs of machines with one and with two second files together, and refuses a pack of the first kit.

**What couldn't be tried here:** the real files, their checks by sha256, and the building of their card groups. If one of them isn't the exam's own, the first headline says so.
