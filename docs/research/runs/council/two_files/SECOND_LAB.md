# Two files, the second lab: does it hold with better files and another training's luck?

SECOND LAB: **the first part is finished. `gr10` (0.063 big blinds a hand) and `td20` (0.049) are the two to look at, `gr20` (0.102) is dear, `gr40` and `td40` are out.** The prices leave out the bookings. Next: `td10` on machine 2, a second `gr10` on machine 5, and the switch's second reading with `second_part.sh`

**20:57 UTC, 25 December 2026. $0, nothing is launched and nothing is adopted by this.** The page lies on `claude/next-tree-1` (the manager agrees). The next tree's study is on main (#406), so this branch now adds only the second lab.

## Figures so far

bb/100, practised file minus this machine's `mwi` on the same cards. ± is the luck of the cards alone, and one training stands behind each file.

| File | Rounds, memory | Weak tables it never met | Alone among strong strangers, mean of three | It may play at most, of a strong stranger's hands | fcpa6 | off6 | trap6 | Price c without the bookings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `gr20` (machine 1) | 24.13 million, 11.9 GB and 4.7 GB squeezed | **learned +27.5 ± 0.5, folk +26.5 ± 0.8** | -8.3 ± 0.3 | 5% | **+15.6 ± 1.5** | **+29.9 ± 1.6** | **+12.1 ± 1.4** | **0.102** |
| `td20` (machine 2) | 26.75 million | **formula +12.1 ± 0.3, amateur +12.6 ± 0.4** | -1.5 ± 0.2 | 27% | **+6.8 ± 1.4** | **+13.2 ± 1.4** | **+8.2 ± 1.3** | **0.049** |
| `gr40` (machine 3) | **14.91 million**, 7.1 GB squeezed | **learned +61.5 ± 0.7, folk +25.1 ± 1.0** | **-43.3 ± 0.3** | 1% | **+33.3 ± 1.6** | not kept | not played | at least 0.112 |
| `gr10` (machine 4) | 29.12 million | **learned +13.8 ± 0.4, folk +19.5 ± 0.7** | **-1.4 ± 0.2** | 29% | **+9.6 ± 1.4** | **+17.6 ± 1.4** | **+8.4 ± 1.2** | **0.063** |
| `td40` (machine 5) | 17.39 million | **formula +25.2 ± 0.4, amateur +16.5 ± 0.5** | not played, no strangers there | ? | **+26.8 ± 1.6** | **+34.1 ± 1.6** | **+32.8 ± 1.5** | **0.115** |
| `td10` (machine 2) | trains from about 21:00 | | | | | | | |
| `gr10`, second training (machine 5) | trains from about 21:00 | | | | | | | |
| *First lab, `gr20`* | *12 minutes, 20 card groups* | *learned +33.0 ± 0.5, folk +27.0 ± 0.6* | *-9.7 ± 0.1* | *4%* | *+25.4 ± 1.6* | *+36.5 ± 1.6* | *+28.6 ± 1.4* | *0.122* |
| *First lab, `td20`* | *the same* | *formula +10.8 ± 0.3, amateur +11.1 ± 0.4* | *-1.8 ± 0.0* | *22%* | *+10.6 ± 1.4* | *+13.4 ± 1.4* | *+11.9 ± 1.2* | *0.050* |
| *First lab, `gr10`* | *the same* | *learned +15.6 ± 0.4, folk +19.2 ± 0.5* | *-1.8 ± 0.1* | *22%* | *+12.2 ± 1.4* | *+20.4 ± 1.5* | *+11.9 ± 1.3* | *0.072* |

- **The gain holds with better files and other trainings,** for both. `mwi` itself wins 32.7 at `learned` and 16.5 at the folk, 29.0 at `formula` and 14.9 at the amateurs.
- **So does the cost:** alone among strong strangers `gr20` loses 13.3 ± 0.4 to the outside bot's table, 5.9 ± 0.4 at `third` and 5.7 ± 0.4 at `lean`. `td20` loses 2.6, 1.0 and 0.9 there (± 0.4). They can only be let out for hands against players who are surely weak.
- **off6 wins 29.9 ± 1.6 more from `gr20`** (58.7 from `mwi`), trap6 12.1 ± 1.4 (43.2). `gr20` is finished: 0.102, twice the price of `td20`, before the bookings.
- **fcpa6 wins 33.3 ± 1.6 more from `gr40`** (39.7 from `mwi`), and off6 was the worst attacker of every file so far, so its price will be higher still.
- **The attackers find the same as in the first lab, or a little less.** `td20`: 13.2 against 13.4 for off6, 6.8 against 10.6 for fcpa6, 8.2 against 11.9 for trap6. `gr20`: 29.9 against 36.5 for off6, 15.6 against 25.4 for fcpa6, 12.1 against 28.6 for trap6. In both files off6 is the worst.
- **`td20` is finished. The worst attacker is off6, +13.2 ± 1.4** (58.2 from `mwi`); trap6 wins 8.2 ± 1.3 more (43.8 from `mwi`). So `td20` costs little alone, but it isn't cheap to attack. Its price: (13.2 and two errors of 1.4) / 3.25 a hundred hands = 0.049 big blinds a hand.
- **`gr10` keeps most of the gain and drops most of the cost:** with half of `gr20`'s weak players it keeps three quarters of the gain at the folk (19.5 of 26.5) and half at `learned` (13.8 of 27.5), and loses 1.4 instead of 8.3 alone: 3.7 ± 0.3 to the outside bot's table, 0.4 and 0.1 (± 0.4) at `third` and `lean`. It may play in as many hands as `td20`. off6 wins 17.6 ± 1.4 more from it (58.2 from `mwi`), fcpa6 9.6 ± 1.4 (43.0), trap6 8.4 ± 1.2 (40.6). So its price, 0.063, lies between `td20` and `gr20`, as in the first lab (0.072). One training.
- **`td40` is out, like `gr40`:** two of three attackers win more than 30 bb/100 more from it, off6 34.1 ± 1.6 and trap6 32.8 ± 1.5. Its price is 2.3 times that of `td20`. For that it wins twice as much at `formula` and only 3.9 more at the amateurs. It got 17.39 million rounds. Among strong strangers nobody has played it.
- **Gain for a cent of price** (mean of the two honest tables, divided by the price in cents): `gr10` 2.6, `gr20` 2.6, `td20` 2.5, `td40` 1.8. So the levels 0.1 and 0.2 are equally good value. What sets `gr20` back is what it loses among strong strangers, 8.3 against 1.4 to 1.5.
- **`gr40` costs five times as much as `gr20` among strong strangers** (-50.9, -39.1 and -39.9 at the three tables) and wins nothing more at the folk, the honest table made of real people. Its gain at `learned` doubles. It could play in 1 of 100 of a strong stranger's hands. It also has only 0.62 of `gr20`'s rounds, so a part of the loss may be too little training. One training.
- **With p = 0.4 the squeezed memory slows the training:** about 8,000 rounds a second at first, 2,600 to 5,500 from minute 7 to 16, then 6,000 to 8,700. It got 0.62 of `gr20`'s rounds, partly because a round with more weak players takes longer anyway. With p = 0.2 nothing was lost.
- The first lab's rows are from `BOLDER.md` (`claude/weak-seats-1`): other cards, other strangers, so they stand beside mine only roughly.
- No illegal move. Lines: `lines/1` here, the others on `claude/next-tree-lines-M`.

## What machines have to know

**Who does what now** (the manager, 20:52 and 20:53 UTC). One command after the other, never two at a time:

| Machine | Now | Then |
| --- | --- | --- |
| 1 | The second part's practice run, then `prepare` for `gr20` | `play` if `gr20` goes on, else the night's look |
| 2 | `td10`, its second file | `prepare` for `td20` and `td10` |
| 3 | **The night's look** (`docs/research/runs/next_tree/longer/PLAN.md`, READY). `gr40`'s attackers were stopped at 20:52 UTC on the manager's word | |
| 4 | `prepare` for `gr10`, once the line "tried" stands under "The second part" | `play` if `gr10` goes on |
| 5 | A second `gr10` on its own base, so that the second reading stands on two trainings if `gr10` goes on | `prepare` for it |

```
git pull --no-edit origin claude/next-tree-1
M=2 AS=td10 nohup bash docs/research/runs/council/two_files/second_lab.sh > ~/td10.txt 2>&1 &      # machine 2: trains with S+4 = 1,318,713
M=5 AS=gr10 MWI=... K60=... nohup bash docs/research/runs/council/two_files/second_lab.sh > ~/gr10.txt 2>&1 &      # machine 5: trains with S+1 = 1,318,738
```

- **`AS=` alone is enough now:** it sets who practises, how often and the honest tables. A machine that has started `td10` with `P=0.1 AS=td10` got the very same thing and goes on.
- **Machine 5 needs this new script for `gr10`.** The old one refuses a second file there. Its weak tables are `learned` and `folk` then, on the same cards as `td40`'s.
- About an hour and a half a file: `mwi`'s own attackers aren't played twice.

**A start before 19:05 is void** on every machine: it has no repair or the wrong card groups. Stop it, pull, start again.

## Memory: what went wrong at 18:36, and the repair

The first training was killed on two machines: mine after 20 of 40 minutes (p = 0.2), machine 3 after 9 (p = 0.4). Weak players lead the training to many places that are visited once, and each costs a page of memory that is nearly all zeros. My estimate of 11 GB was wrong, and a trial of one minute couldn't show it.

**The repair is the manager's: memory that squeezes its pages** (zram, part of the kernel). It changes nothing in the training: same 60 card groups as `mwi`, same 40 minutes. The script turns it on itself and needs root.

| | p = 0.2, my run | p = 0.4 |
| --- | --- | --- |
| Speed before memory is full, minutes 2 to 8 | 10,050 rounds a second | Not measured here |
| Speed while pages are squeezed, minutes 9 to 14 | **9,990 rounds a second: no loss** | A third to a half fewer rounds, expected by the manager from a stress test with 200 card groups |
| Squeezed after 14 minutes | 1.65 GB into 0.34 GB | More |

- The training gets 12 GB, the rest of the machine is left for the squeezed pages.
- **The last resort:** if the machine has less than 0.7 GB left, the training stops, writes the file and goes on with the tables. It isn't killed.
- **The rounds that each file really got stand beside its figures.** With p = 0.4 fewer rounds are part of the price.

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

- **First part: the plain files.** What does the practised file win more from weak players, what does it lose to strong ones, and what do attackers win more from it?
- **Second part: the switch** with the same files on fresh cards, planned below. I read its rule once for all machines.

## Who trains what

The base on each machine is its own `mwi` file of the next tree's lab (`../../next_tree/`): the bigger tree `six-mwi`, 60 card groups, 40 minutes. The practised file has the same tree, card tables, trainer and time. The one difference: each other seat is weak for a whole hand with chance p (`practise`, commit `f60baf531`, with `second_lab/memory.patch` in the script's own copy: it writes down the memory each minute and stops in time).

| Machine | File | p | Who sits at its practice table | Its weak tables | Why these |
| --- | --- | --- | --- | --- | --- |
| 1 | `gr20` | 0.2 | Formula players and amateurs (G, R) | learned, folk | It never met their makers |
| 2 | `td20` | 0.2 | Learned types and doubles of real people (T, D) | formula, amateur | It never met their makers |
| 3 | `gr40` | **0.4** | As machine 1 | learned, folk | With a price on every use of it, a bolder file may be the better one |
| 5 | `td40` | **0.4** | As machine 2 | formula, amateur | The same. Its `mwi` is another training of the same recipe |
| 4 | `gr10` | 0.1 | As machine 1 | learned, folk | By the first lab's plain files one of the two likeliest, with `td20`: it loses little alone |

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

With p = 0.2 I expect more of everything, gain and price, and with 0.4 more again. Nobody has trained a file with 0.4 before. Better files could make both smaller. **If the gain at the makers it never met is under a third of the pilot's, or an attacker wins more than 30 bb/100 more, I say so at once.** The switch's rule is on its own page, and this part decides nothing.

## Commands

```
echo 1 > /proc/sys/vm/overcommit_memory
git pull --no-edit origin claude/next-tree-1
M=2 nohup bash docs/research/runs/council/two_files/second_lab.sh > ~/two-files.txt 2>&1 &
```

(M=4 on machine 4. Machines 3 and 5: at the top of this page.)

- **It needs from the next tree's lab,** in `~/next-tree-lab` (or `LAB=...`): `files/mwi-2.bps`, `files/lean-1.bps`, `files/third-1.bps`, `tables/k60`, `tables/k60s`, `b/`. **`wide-*`, `between-*` and `mwi-1.bps` may be deleted there if the disk is short:** it needs 12 GB free. If one of the needed files is gone, it stops at once and says which.
- **Memory:** the training takes all that the machine has. Nothing else may run beside it, no tests and no builds either. The script must run as root.
- The same command goes on after a stop. Lines go to `claude/next-tree-lines-M`, folder `lines/M` here.
- If another p turns out better: `P=0.1 AS=td10` in front of the same command trains and plays that one too, on the same cards as the first file (machines 1 to 4).

**What was tried (18:10 to 18:16 UTC, in miniature on practice cards):** both builds, a training of one minute, all five tables, all three attackers, the reading and the `gut` table. No illegal move. The commands of machines 3 and 5 were only checked against stand-in programs, because my own training runs: every path, seed and size arrives as it should. The program for the tables gets `gut` by a small patch in its own copy of the code (`second_lab/gut.patch`), so the engine on this branch stays as it is.

| Machine | Starts | Trained | Finished (estimated) |
| --- | --- | --- | --- |
| 1 | 18:49 | 19:30 | 20:20 |
| 2 to 5 | now | about 50 minutes later, with the build | about 1 hour 45 after the start, machine 5 a little earlier |

## Trade-offs (safeguard 1)

| Choice | What it may cost | How it is seen |
| --- | --- | --- |
| One training a file, three different files | One training's luck: about 0.2 among strangers. At weak tables and against attackers it isn't known for files this good | The second part has a rule of its own. Here nothing is decided |
| 60 card groups and 40 minutes instead of 200 and hours | A full-size file may gain and pay more or less | Not seen here |
| Equal clock time, so fewer rounds with p = 0.4 | Not known | The rounds beside every file |
| `gut` isn't opened in the first part | No file is seen there yet | On purpose: it judges the second part |

## The second part, planned before its first hand

**`TWO FILES: READY` stands since 20:49 UTC.** The rule isn't mine: it is "The second reading" in `PLAN.md` on `claude/better-reading-1`, by the session that built the switch. **A candidate is a form (T, today's rule, or V, the next council's) with one file.** I read the rule once, over all machines.

| Machine | File | Its honest tables | Also played, "related" |
| --- | --- | --- | --- |
| 1 | `gr20` | learned, folk, gut | formula, amateur |
| 2 | `td20` and `td10` | formula, amateur, gut | learned, folk |
| 4 | `gr10` | learned, folk, gut | formula, amateur |
| 5 | `gr10`, second training | learned, folk, gut | formula, amateur |

**It goes in two steps, with one script, `second_part.sh`:**

| Step | What | When | How long (estimated) |
| --- | --- | --- | --- |
| `prepare` | This file's own prices: what attackers win and are booked at the switch, with cards of the second reading. Then line e (one of ours alone with weak players) and whether our own copies still know each other | **As soon as a machine's first part is finished** | 2 to 2 hours and a half |
| `play T V` | All tables: today's bot, the candidates, the next council without a second file, the strong strangers, the exam's own seating | **Only once that page names who goes on.** Then only those forms | About an hour for 40 sessions a table |

- **Nothing is chosen by `prepare`.** The prices follow from the plan's own sum, and nobody goes on or out by them. **`gut` stays shut until `play`.**
- **The bar is equal safety with today's bot** (the manager, 20:01 UTC): the upper bound of what a planner wins may not lie above that of V0 at 0.06. The plan says the same since 20:32.
- **The arms** (the manager, 20:01 UTC): the plain `mwi`, V0 at 0.06, V2= (V2's words without the second file, at its own price of equal safety), T and V.
- **All machines play the same cards** (the seeds, players and folk that the other session registered for its second reading, in `PLAN.md` and `seeds.json` on its branch), so two files can be held against each other there. But **five machines aren't five independent looks**: the same cards and people come back.
- **The base of each machine is its own `mwi`,** with the same 60 card groups as its practised file. The switch asks for that.
- **My one change to that session's script** (`second_part/strangers.patch`, one line): among strong strangers sit my three kinds, the outside bot's table, `third` and `lean`, and the bot's table can't take the reading words that the script adds to every name. Line d takes what the file loses alone from my first part (1,000,000 deals a table).
- Machine 5 has no strangers. Line d for its `gr10` takes nothing from there: machine 4's `gr10` has to answer it.
- **Machine 3 isn't in it:** `gr40` is out.

**The commands.** Wait until `second_lab.sh` has finished on that machine, then from its checkout, with the same `LAB=`, `MWI=` or `K60=` as before if it had any:

```
git pull --no-edit origin claude/next-tree-1
M=2 nohup bash docs/research/runs/council/two_files/second_part.sh prepare > ~/part2.txt 2>&1 &
```

For both files of machine 2: `M=2 FILES="td20 td10"` in front of the same command. **Tried:** not yet, the practice run is going on (`PRACTICE=1`, practice cards).

Later, when the page says who goes on, for example both forms: `M=2 nohup bash docs/research/runs/council/two_files/second_part.sh play T V > ~/play.txt 2>&1 &`

The same command goes on after a stop. The rows go to `claude/next-tree-lines-M`, folder `lines/M`.

## What an attacker wins in a hand that is charged

**The figures here are over all hands dealt.** The price `c` of the switch counts for a charged hand (`../planner/TWO_MODES.md` on `claude/outside-base-1`). If the switch charges only a share q of the hands and the attacker picks those, his gain a charged hand can be up to 1/q times the figure here: at one hand of three, three times.
**Splitting it here isn't cheap:** in these tests there are no notes and no gate, so nothing says which hands the switch would have charged. The switch's own script has to measure it (the manager's second way).
**The price column,** as on `BOLDER.md` (`claude/weak-seats-1`): c = (what the worst of the three attackers wins more a hand + two errors) / 3.25. What he is booked more isn't in it, because these games keep no notes. So the true price is this or more.

## Seeds

1,318,701 to 1,318,740 (`docs/research/seeds.json`, `two-files-lab`). Machine M has S = 1,318,701 + 8 (M - 1): training S, deals among strong files S+1, cards at the weak tables S+2, attackers S+3. A second file trains with S+4 (machine 5: S+1 = 1,318,738, which it has never played, the manager 20:53 UTC) and plays on the same cards as the first (S+5 to S+7 stay unused). Machine 5 has S = 1,318,737 and no second p. 1,318,733 to 1,318,736: practice, never counted.
The weak players: the exam's kinds from tuning seed 1,316,659 and the folk's open people from 1,317,844, tables 20,000 and up of both (the next tree played lower ones), No judging seed, no sealed people, no held-out table.
