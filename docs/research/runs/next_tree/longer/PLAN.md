# The next tree with four times the training: is it ahead at full size after all? The plan ($0)

**NIGHT'S LOOK: machine 3 is through, machines 1, 2 and 4 train their second file** (03:44 UTC, 26 December). After each training come about 25 minutes of tables for that file, and at the end about 25 minutes of attackers. No difference between the trees has been looked at. The rule is read once, when all four are through, at about 06:30 UTC or a little later. **Start it detached, as under "Commands": a session's background task ends after two hours at most, and one training takes 160 minutes**

| Machine | First file | Second file |
| --- | --- | --- |
| 1 (restarted by its host at 01:45, went on at 01:49) | `mwi`, done 01:41: 129.8 million rounds, 3.61 million a card group (expected: about 2.8), 7.3 GB | `wide`, since 02:09, **on a slower computer than `mwi` had** (below) |
| 2 | `wide`, done 01:34: 102.0 million rounds, 2.83 million a card group (expected: about 2.2), 11 GB | `mwi`, since 01:59 |
| 3, **all played at 03:42** | `mwi`, done 23:42: 100.85 million rounds, 2.80 million a card group (expected: about 2.8), 7.5 GB | `wide`, done 02:48: 74.7 million rounds, 0.74 of its `mwi`, as usual; 10.7 GB |
| 4 | `wide`, done 01:39: 101.5 million rounds, 2.82 million a card group, 10.9 GB | `mwi`, since 02:01 |

The machines aren't equally fast: `mwi` got 100.85 million rounds on machine 3 and 129.8 million on machine 1. That is why every difference is taken inside one machine, whose two files get the same minutes. Normally `wide` then makes 0.76 of `mwi`'s rounds (0.70 to 0.79 in the first look).

**Machine 1's container was restarted at 01:45 UTC,** four minutes after its first training. Nothing of a training is lost. The files are whole: the last table played before the restart, played again after it, gives the same 3,000 figures. **If this happens to another machine, start the same command again.** It keeps what is finished, and only a training that was cut off starts from zero. If the disk check stops it, `ROOM=14` in front is enough after a first `mwi`, `ROOM=10` after a first `wide`: that is the size of the files still to come.

**Something is wrong with machine 1's pair, written at 02:49 UTC, before anybody has seen a difference between the trees.** Since the restart this container runs slower: 6,200 to 7,300 rounds a second for the last ten minutes, after 10,900 at first. Machines 2 and 4 made 10,600 with the same tree. All four cores are busy and nothing is squeezed out, so it looks like a busy neighbour on the same computer. `wide` will end at about 0.55 of its `mwi`'s rounds (03:44 UTC: it is faster again, 0.6 to 0.65). **So this pair is unfair to `wide`.** My guess: 0.1 to 0.2 bb/100 in this pair, a quarter of that in the mean of four.

- **The rule stays as the manager wrote it,** over all complete pairs. I change nothing in it.
- **Beside it, no rule:** `read.py` now also shows every pair "at equal speed", among strangers and at the weak tables. It adds what `mwi` gained in its last doubling (80 to 160 minutes, on the same cards), times the doublings that `wide` is short of 0.76. It works in both directions and for every machine alike.
- **If line 1 or 2 would come out differently that way,** the page says so at the top, and it is the manager's to decide what counts.

Written on 25 December 2026, 20:00 UTC, before any file of it was trained. The manager's order of 19:58 UTC. A lab test: $0, it adopts nothing, launches nothing and changes no rule.

**Like you're five.** We have a small book of bets and a bigger one. In the first look the bigger book was still a little behind, but it was catching up, because a bigger book needs longer to learn. Now both get four times as long. If the bigger one is still not ahead, we stop asking.

## The question

At full size, where more training doesn't help `big-tree` any more: **would a file that knows more bet sizes be ahead?** The first look (`../README.md`) said no at 40 minutes: -0.40 ± 0.15 among strangers. Two things stayed open: it was still catching up (0.83 behind after 20 minutes), and it had 42 card groups against 60.

## What is played

| | Today's tree, `mwi` | The bigger one, `wide` |
| --- | --- | --- |
| Card groups | **36** | **36** |
| Training | 160 minutes, with files after 40 and 80 on the way | the same |
| Seeds | its own on each machine | its own on each machine |

**One pair a machine, on machines 1 to 4.** The trees are the first look's (`../trees.txt`), the trainer and the discounts too.

### One change to the order: 36 card groups for both, not 60

The order was equal groups, 60 and 60. Equal they are. But fewer groups learn faster, and the question is about files that have **finished** learning. What counts for that is roughly how many rounds each card group gets, in millions:

| | `mwi` | `wide` |
| --- | --- | --- |
| First look, 40 minutes (60 and 42 groups) | 0.41 | 0.46 |
| 160 minutes with 60 groups | about 1.7 | about 1.3 |
| **160 minutes with 36 groups** | **about 2.8** | **about 2.2** |
| Full size, 200 groups, 818 million rounds (where `big-tree` stopped getting better) | 4.1 | about 3.1 in the same time |

- With 60 groups the lab would stand at 0.4 of the full-size training, and a "level" could again mean "not finished". With 36 it stands at about 0.7.
- **Why not fewer still:** 30 groups were tried first (20:43 UTC). They fail one of the 20 checks that our card tables have to pass: A-K and A-Q with the same flush draw land in groups that aren't alike. 36 pass all 20.
- **It also needs less memory,** so squeezed pages won't slow one tree more than the other.
- **What it costs:** both files see the cards more coarsely than at full size. Knowing a bet size could be worth more or less then. I can't measure that here. It hits both files alike.
- **If rounds count and not rounds a group,** the lab is at an eighth of full size with any number of groups. The curve below would show it: `mwi` would then still gain clearly from 80 to 160 minutes.
- `G=60` in front of the command plays the order as it was. All machines must have the same number.

## The rule, written before the first figure (the manager's)

Every figure is `wide` minus `mwi`, both after 160 minutes, on the same cards. **The full-size training may be proposed to the owner if all of this holds:**

1. **Among strangers** `wide` is ahead by at least 0.3 bb/100 **and** by 2.5 errors. The average of three tables (the outside bot, `third`, `lean`) in both seatings, as in the first look.
2. **At the weak tables** it isn't behind by 2 errors in the mean of the four kinds.
3. **At no weak kind** the gap less 2 errors lies under -2.
4. **Neither attacker** (fcpa6, wide-T) wins more from it by 2 errors.

**If not, the question is closed for good,** and the page says so.

- **The error over pairs** is the first look's: the larger of how far the pairs lie apart, and the cards' luck together with 0.2 for the luck of one pair's trainings (0.2 divided by the root of the number of pairs).
- **At least three complete pairs.** Read once by `read.py read`, when all machines that were started are through. Looks at one machine's figures decide nothing.
- **What the rule can see:** with four pairs the error should be about 0.11. A true lead of 0.5 passes line 1 about 96 times in 100, a true 0.3 about half the time, a true 0 less than 1 in 100.
- **Shown, no rule:** each table alone, `lean` with resized bets, and the curve after 40, 80 and 160 minutes.

**What I expect, before any figure:** between 0 and +0.3 among strangers, so more likely a no than a yes. If the gap halves with each doubling as before, it ends at about level.

## Steps and time (estimated from the first look's)

| Step | Size | Time |
| --- | --- | --- |
| Checks, the trainer's build, card tables | | 8 minutes |
| Two trainings | 160 minutes each | 5 hours 25 |
| Three strong tables, both seatings | 4,000,000 deals each for the two last files, 1,000,000 for the curve | 50 minutes |
| `lean` with resized bets | 1,000,000 deals | 2 minutes |
| Four weak kinds | 30,000 tables of 300 hands a kind for the two last files, 8,000 for the curve | 15 minutes |
| fcpa6, wide-T | 100,000 and 6,000 deals a file | 35 minutes |
| **In all** | | **about 7 hours and a quarter** |

With four times the deals the cards' error is about 0.11 a pair, under the 0.2 of the trainings.

- A file that is written on the way (40, 80) isn't quite the same as a training that ends there: the discounts are set for the whole 160 minutes and end after about 43. It is good enough for a curve, and no training is paid twice.
- **If a machine runs short of memory,** the training stops early and writes its file (as in the second lab). The rounds and minutes stand beside every file.
- **If a machine is stopped in a training,** that training starts again from zero. What was played stays.
- **Machine 5 sits this out:** it has no strangers. To get them it would need two downloads of 28 GB and two trainings first, over an hour more. Four pairs are enough for the rule.

## The trial, 20:40 to 20:56 UTC

Two minutes a training instead of 160, on practice cards (1,318,833 and up). Every step ran: card tables, both trainings with their files on the way, all tables, both attackers, the reader.

- **Found and mended:** 30 card groups fail a check, so it is 36. The disk needs 25 GB, not 21 (three files of 3.1 GB and three of 4.4). My own machine nearly ran full in the trial, because the trial asked for too little room; now it asks for the same.
- **What a trial of two minutes can't show:** memory after 160 minutes. The first look took 9.2 GB (`mwi`, 60 groups) and 10.5 GB (`wide`, 42 groups) in 40 minutes, and grew by about half a GB with each doubling at the end. With 36 groups I expect about 8 and 11 GB after 160 minutes. The training gets 12 GB, and beyond them pages are squeezed, which cost no speed at p = 0.2 in the second lab. If it still gets short, the training stops early and writes its file.

## Trade-offs (safeguard 1)

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| 36 card groups instead of 200 | Not known | Nothing here. That is why a yes only allows a proposal, and the exam would judge the real file |
| Equal minutes, so fewer rounds for `wide` | It is the same at full size: a bigger tree is slower there too | The rounds stand beside every file |
| The machines may differ in speed during the night | One tree may meet a busy neighbour | Odd machines train `mwi` first, even ones `wide`. The minutes' lines are kept |

## Commands

**On every machine from 1 to 4 that has nothing left to play in the second lab.** From a checkout of `claude/next-tree-1`, as root, here for machine 3:

```
git pull --no-edit origin claude/next-tree-1
M=3 setsid nohup bash docs/research/runs/next_tree/longer/longer.sh > ~/night.txt 2>&1 < /dev/null &
sleep 20; tail -3 ~/night.txt      # says "build", or what is missing
```

- `LAB=...` if the lab's folder isn't `~/next-tree-lab`.
- **It checks first** that nothing else of the lab runs, that all files are there, 13 GB of memory and 25 GB of disk. If something is missing it stops within seconds and says what.
- **If it says "another part of the lab still runs here":** since 22:52 UTC it names the program that it found. Before, a waiting command with a script's name in its own text was enough to stop it (machine 4 at 22:51). `git pull` and start again.
- **If the disk is short:** it deletes no old file by itself. In the lab's folder these may go once the second lab is over: `files/mwi-*`, `files/wide-*`, `files/between-*` and `two/files/*`. **`files/lean-1.bps`, `files/third-1.bps`, `tables/k60s` and `b/` must stay.**
- It builds only the trainer (a small patch, `files_at.patch`, in its own copy) and uses the second lab's other programs.
- **Detached, with `setsid nohup`, never as a session's own background task:** those are stopped after two hours, and a training that is cut off starts again from zero. A second command that only waits keeps the container awake.
- Nothing else may run beside it. The same command goes on after a stop.
- Its lines go to `claude/next-tree-lines-M`, folder `next_tree/longer/lines/M`.

## Seeds

1,318,801 to 1,318,840 (`docs/research/seeds.json`, "next-tree-longer"). Machine M (1 to 4) has S = 1,318,801 + 8 (M - 1): trainings of `mwi` S and `wide` S+1, deals among strong files S+2, cards at the weak tables S+3, fcpa6 S+4, wide-T S+5, S+6 and S+7 held. Practice, never counted: 1,318,833 to 1,318,840.
The weak players: the exam's kinds of tuning seed 1,316,659 and the folk's open people of 1,317,844, tables 50,000 and up of both. The first look played the numbers under 11,000 and the second lab 20,000 to 44,000. The card tables have seed 1 as before. No judging seed, no sealed people, no held-out table.
