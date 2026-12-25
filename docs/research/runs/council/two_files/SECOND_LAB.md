# Two files, the second lab: does it hold with better files and another training's luck?

SECOND LAB: STOP, NOT READY. Machines 2, 3, 4 and 5: don't start, and stop `second_lab.sh` if it runs

**18:37 UTC: the training needs more memory than a machine has.** Mine was killed after 20 minutes at 13.9 GB (p = 0.2, 60 card groups), machine 3 after 9 minutes (p = 0.4). My estimate on this page was 11 GB, and that was wrong: the trial of one minute couldn't show it. Weak players lead the training to many more places of the tree, and each new place takes memory. I look for the repair now and write READY here again.

**18:23 UTC, 25 December 2026. My machine trains `gr20` since 18:15. No figure yet. $0, nothing is launched and nothing is adopted by this.** The page lies on `claude/next-tree-1` (the manager agrees). Machines 3 and 5 are new, with p = 0.4 (the manager's word of 18:22 UTC, before any figure).

## Commands for machines 3 and 5

Both first: `echo 1 > /proc/sys/vm/overcommit_memory` and `git pull --no-edit origin claude/next-tree-1` (or a checkout of that branch).

```
M=3 nohup bash docs/research/runs/council/two_files/second_lab.sh > ~/two-files.txt 2>&1 &
```

```
M=5 MWI=/full/path/mwi-1.bps K60=/full/path/k60 nohup bash docs/research/runs/council/two_files/second_lab.sh > ~/two-files.txt 2>&1 &
```

**Machine 5** puts in its own paths: `MWI` is its lab file of the tree `six-mwi` (60 card groups, 40 minutes), `K60` the folder of that file's card tables. From `planner/weak.sh train` they are `$OUT/mwi-1.bps` and `$OUT/k60`.
It has no strangers, so it leaves the strong tables out. **Before the flop its attackers play its `mwi` file itself** instead of `lean`. So its attackers' figures can be read against each other, not beside another machine's.

**Like you're five.** We have two brains for one player. One is careful. The other has practised with players who play badly, and takes more money from them, but a clever player can trick it. A referee says for each hand which brain plays. Here we make better versions of the second brain and look what each is good and bad at.

## The question

The idea of "two files" is the manager's. The council plays from our strong file. It takes a file that practised with weak players for a hand only if everybody still in is surely unlike us and has paid a small price. Another session builds the switch (`PLAN.md` in this folder, on `claude/two-files-1`), and a third plays it first, on small files of 20 card groups.

One training's luck is large. So this lab repeats it with other trainings and better files: 60 card groups and 40 minutes instead of 20 and 12.

- **First part, this page: the plain files.** What does the practised file win more from weak players, what does it lose to strong ones, and what do attackers win more from it?
- **Second part: the switch** with the same files on fresh cards, once `TWO FILES: READY` stands on its page. That is the second reading of the rule on that page, and I read it once for all machines.

## Who trains what

The base on each machine is its own `mwi` file of the next tree's lab (`../../next_tree/`): the bigger tree `six-mwi`, 60 card groups, 40 minutes. The practised file has the same tree, card tables, trainer and time. The one difference: each other seat is weak for a whole hand with chance p (`practise`, commit `f60baf531`).

| Machine | File | p | Who sits at its practice table | Its weak tables | Why these |
| --- | --- | --- | --- | --- | --- |
| 1 | `gr20` | 0.2 | Formula players and amateurs (G, R) | learned, folk | It never met their makers |
| 2 | `td20` | 0.2 | Learned types and doubles of real people (T, D) | formula, amateur | It never met their makers |
| 3 | `gr40` | **0.4** | As machine 1 | learned, folk | With a price on every use of it, a bolder file may be the better one |
| 5 | `td40` | **0.4** | As machine 2 | formula, amateur | The same. Its `mwi` is another training of the same recipe |
| 4 | `a20` | 0.2 | All four | gut | The file that would really be played, at a kind that nobody practised with |

**Then on each machine,** practised file and `mwi` on the same cards:

| Step | Size | Time (estimated) |
| --- | --- | --- |
| Training, by the clock, nothing beside it | 40 minutes | 41 minutes |
| Its weak tables | 24,000 tables of 300 hands, folk 12,000 | 3 minutes |
| One of the file among five strong strangers: the outside bot, `third`, `lean` | 1,000,000 deals each, every deal six times | 5 minutes |
| fcpa6, off6 and trap6 against five of it | 100,000 deals each, with the same strategy of their own before the flop (`lean`) | 35 to 60 minutes |

The strong tables were ordered for machines 3, 4 and 5. They cost 5 minutes, so all play them but machine 5, which has no strangers.

## What I expect, written before any figure

From the first pilot (`../../trainer_hands/weak_seats/README.md` on `claude/weak-seats-1`; 20 card groups, 12 minutes), minus its file without weak seats, bb/100:

| | Weak tables it never met | Alone among strangers | Attackers |
| --- | --- | --- | --- |
| `gr10`, p = 0.1 | +15.6 learned, +19.2 folk | -1.8 | fcpa6 +12, off6 +20 |
| `td10`, p = 0.1 | +6.2 formula, +6.4 amateur | -0.1 | fcpa6 +4, off6 +5 |
| `a20`, p = 0.2 | not played at gut | -3.7 | not played |

With p = 0.2 I expect more of everything, gain and price, and with 0.4 more again. Nobody has trained a file with 0.4 before. Better files could make both smaller. **If the gain at the makers it never met is under a third of the pilot's, or an attacker wins more than 30 bb/100 more, I say so at once.** The switch's rule is on its own page, and this part decides nothing.

## Commands

```
echo 1 > /proc/sys/vm/overcommit_memory
git pull --no-edit origin claude/next-tree-1
M=2 nohup bash docs/research/runs/council/two_files/second_lab.sh > ~/two-files.txt 2>&1 &
```

(M=4 on machine 4. Machines 3 and 5: at the top of this page.)

- **It needs from the next tree's lab,** in `~/next-tree-lab` (or `LAB=...`): `files/mwi-2.bps`, `files/lean-1.bps`, `files/third-1.bps`, `tables/k60`, `tables/k60s`, `b/`. **`wide-*`, `between-*` and `mwi-1.bps` may be deleted there if the disk is short:** it needs 12 GB free. If one of the needed files is gone, it stops at once and says which.
- **Memory:** about 11 GB in training (estimated, `mwi` took 9.2). Nothing else may run beside the training.
- The same command goes on after a stop. Lines go to `claude/next-tree-lines-M`, folder `lines/M` here.
- If another p turns out better: `P=0.1 AS=gr10` in front of the same command trains and plays that one too (machines 1 to 4).

**What was tried (18:10 to 18:16 UTC, in miniature on practice cards):** both builds, a training of one minute, all five tables, all three attackers, the reading and the `gut` table. No illegal move. The commands of machines 3 and 5 were only checked against stand-in programs, because my own training runs: every path, seed and size arrives as it should. The program for the tables gets `gut` by a small patch in its own copy of the code (`second_lab/gut.patch`), so the engine on this branch stays as it is.

| Machine | Starts | Trained | Finished (estimated) |
| --- | --- | --- | --- |
| 1 | 18:15 | 18:56 | 19:45 |
| 2 | about 18:25 | 19:15, with the build | 20:10 |
| 3 and 5 | when they are told | about 50 minutes later | about 1 hour 45 later, machine 5 a little earlier |
| 4 | about 19:10 | 20:00 | 20:55 |

## Trade-offs (safeguard 1)

| Choice | What it may cost | How it is seen |
| --- | --- | --- |
| One training a file, three different files | One training's luck: about 0.2 among strangers. At weak tables and against attackers it isn't known for files this good | The second part has a rule of its own. Here nothing is decided |
| 60 card groups and 40 minutes instead of 200 and hours | A full-size file may gain and pay more or less | Not seen here |
| `gut` sits only at machine 4, `learned` and `folk` only at machine 1, and so on | No file is seen at all tables | Accepted: each is read where it never met the maker |

## What an attacker wins in a hand that is charged

**The figures here are over all hands dealt.** The price `c` of the switch counts for a charged hand (`../planner/TWO_MODES.md` on `claude/outside-base-1`). If the switch charges only a share q of the hands and the attacker picks those, his gain a charged hand can be up to 1/q times the figure here: at one hand of three, three times.
**Splitting it here isn't cheap:** in these tests there are no notes and no gate, so nothing says which hands the switch would have charged. The switch's own script has to measure it (the manager's second way).

## Seeds

1,318,701 to 1,318,740 (`docs/research/seeds.json`, `two-files-lab`). Machine M has S = 1,318,701 + 8 (M - 1): training S, deals among strong files S+1, cards at the weak tables S+2, attackers S+3, S+4 to S+7 for a second p. Machine 5 has S = 1,318,737 and no second p. 1,318,733 to 1,318,736: practice, never counted.
The weak players: the exam's kinds from tuning seed 1,316,659 and the folk's open people from 1,317,844, tables 20,000 and up of both (the next tree played lower ones), `gut` 1,317,349. No judging seed, no sealed people, no held-out table.
