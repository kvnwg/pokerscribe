# Two files, the second lab: does it hold with better files and another training's luck?

SECOND LAB: READY for machines 2 and 4

**18:15 UTC, 25 December 2026. My machine trains `gr20` since 18:15. No figure yet. $0, nothing is launched and nothing is adopted by this.** It lies on the branch `claude/next-tree-1`, because my session may push only there.

**Like you're five.** We have two brains for one player. One is careful. The other has practised with players who play badly, and takes more money from them, but a clever player can trick it. A referee says for each hand which brain plays. Here we make better versions of the second brain and look what each is good and bad at.

## The question

The idea of "two files" is the manager's. The council plays from our strong file. It takes a file that practised with weak players for a hand only if everybody still in is surely unlike us and has paid a small price. Another session builds the switch (`PLAN.md` in this folder, on `claude/two-files-1`), and a third plays it first, on small files of 20 card groups.

One training's luck is large. So this lab repeats it with other trainings and better files: 60 card groups and 40 minutes instead of 20 and 12.

- **First part, this page: the plain files.** What does the practised file win more from weak players, what does it lose to strong ones, and what do attackers win more from it?
- **Second part: the switch** with the same files on fresh cards, once `TWO FILES: READY` stands on its page. That is the second reading of the rule on that page, and I read it once for all machines.

## Who trains what

The base on each machine is its own `mwi` file of the next tree's lab (`../../next_tree/`): the bigger tree `six-mwi`, 60 card groups, 40 minutes. The practised file has the same tree, card tables, trainer and time. The one difference: each other seat is weak for a whole hand with chance 0.2 (`practise`, commit `f60baf531`).

| Machine | File | Who sits at its practice table | Its weak tables | Why these |
| --- | --- | --- | --- | --- |
| 1 | `gr20` | Formula players and amateurs (G, R) | learned, folk | It never met their makers |
| 2 | `td20` | Learned types and doubles of real people (T, D) | formula, amateur | It never met their makers |
| 4 | `a20` | All four | gut | The file that would really be played, at a kind that nobody practised with |

**Then on each machine,** practised file and `mwi` on the same cards:

| Step | Size | Time (estimated) |
| --- | --- | --- |
| Training, by the clock, nothing beside it | 40 minutes | 41 minutes |
| Its weak tables | 24,000 tables of 300 hands, folk 12,000 | 3 minutes |
| One of the file among five strong strangers: the outside bot, `third`, `lean` | 1,000,000 deals each, every deal six times | 5 minutes |
| fcpa6, off6 and trap6 against five of it | 100,000 deals each, with the same strategy of their own before the flop (`lean`) | 35 to 60 minutes |

The strong tables were ordered for machine 4 only. They cost 5 minutes, so all three play them.

## What I expect, written before any figure

From the first pilot (`../../trainer_hands/weak_seats/README.md` on `claude/weak-seats-1`; 20 card groups, 12 minutes), minus its file without weak seats, bb/100:

| | Weak tables it never met | Alone among strangers | Attackers |
| --- | --- | --- | --- |
| `gr10`, p = 0.1 | +15.6 learned, +19.2 folk | -1.8 | fcpa6 +12, off6 +20 |
| `td10`, p = 0.1 | +6.2 formula, +6.4 amateur | -0.1 | fcpa6 +4, off6 +5 |
| `a20`, p = 0.2 | not played at gut | -3.7 | not played |

With p = 0.2 I expect more of everything, gain and price. Better files could make both smaller. **If the gain at the makers it never met is under a third of the pilot's, or an attacker wins more than 30 bb/100 more, I say so at once.** The switch's rule is on its own page, and this part decides nothing.

## Commands

```
echo 1 > /proc/sys/vm/overcommit_memory
git pull --no-edit origin claude/next-tree-1
M=2 nohup bash docs/research/runs/council/two_files/second_lab.sh > ~/two-files.txt 2>&1 &
```

(M=4 on machine 4.)

- **It needs from the next tree's lab,** in `~/next-tree-lab` (or `LAB=...`): `files/mwi-2.bps`, `files/lean-1.bps`, `files/third-1.bps`, `tables/k60`, `tables/k60s`, `b/`. **`wide-*`, `between-*` and `mwi-1.bps` may be deleted there if the disk is short:** it needs 12 GB free. If one of the needed files is gone, it stops at once and says which.
- **Memory:** about 11 GB in training (estimated, `mwi` took 9.2). Nothing else may run beside the training.
- The same command goes on after a stop. Lines go to `claude/next-tree-lines-M`, folder `lines/M` here.
- If another p turns out better: `P=0.1 AS=gr10` in front of the same command trains and plays that one too.

**What was tried (18:10 to 18:16 UTC, in miniature on practice cards):** both builds, a training of one minute, all five tables, all three attackers, the reading and the `gut` table. No illegal move. The program for the tables gets `gut` by a small patch in its own copy of the code (`second_lab/gut.patch`), so the engine on this branch stays as it is.

| Machine | Starts | Trained | Finished (estimated) |
| --- | --- | --- | --- |
| 1 | 18:15 | 18:56 | 19:45 |
| 2 and 4 | about 19:15 (the manager) | 20:05, with the build | 21:00 |

## Trade-offs (safeguard 1)

| Choice | What it may cost | How it is seen |
| --- | --- | --- |
| One training a file, three different files | One training's luck: about 0.2 among strangers. At weak tables and against attackers it isn't known for files this good | The second part has a rule of its own. Here nothing is decided |
| 60 card groups and 40 minutes instead of 200 and hours | A full-size file may gain and pay more or less | Not seen here |
| `gut` sits only at machine 4, `learned` and `folk` only at machine 1, and so on | No file is seen at all tables | Accepted: each is read where it never met the maker |

## Seeds

1,318,701 to 1,318,740 (`docs/research/seeds.json`, `two-files-lab`). Machine M has S = 1,318,701 + 8 (M - 1): training S, deals among strong files S+1, cards at the weak tables S+2, attackers S+3, S+4 to S+7 for a second p. 1,318,733 to 1,318,740: practice, never counted.
The weak players: the exam's kinds from tuning seed 1,316,659 and the folk's open people from 1,317,844, tables 20,000 and up of both (the next tree played lower ones), `gut` 1,317,349. No judging seed, no sealed people, no held-out table.
