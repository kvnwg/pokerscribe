# The next tree with four times the training: is it ahead at full size after all? The plan ($0)

**ANSWER: YES, the bigger tree passes all four lines.** (Read once with all four machines, 05:37 UTC, 26 December 2026.) Among strangers `wide` is **+1.26 ± 0.11** bb/100 ahead of today's tree at equal card groups, at the weak tables +0.31 ± 0.12, and neither attacker wins more from it. By the rule its full-size training may be proposed to the owner. All figures: [`results/reading.txt`](results/reading.txt)

**That is four times what I expected (0 to +0.3), so I checked it. The figure stands, and it has a condition.** On the same cards, machine 1 alone, against today's tree of the first look (60 card groups, 40 minutes). ± is the luck of the cards; one training stands behind each row, and its luck is about 0.2 more:

| | Card groups | Training | Among strangers | Weak tables |
| --- | --- | --- | --- | --- |
| Today's tree | 36 | 40 minutes | **-0.70 ± 0.21** | +0.24 ± 0.30 |
| Today's tree | 36 | 160 minutes | -0.60 ± 0.22 | +1.35 ± 0.31 |
| The bigger tree | 36 | 40 minutes | -0.09 ± 0.23 | -0.34 ± 0.32 |
| The bigger tree | 36 | 160 minutes | **+0.55 ± 0.22** | +1.63 ± 0.32 |

- **Why the first look said no:** it gave the bigger tree 42 card groups against 60, so that both needed equal memory. Coarser cards cost today's tree about 0.7 here. At equal groups the lead was there after 40 minutes already (+0.90 ± 0.14).
- **So the yes holds for equal card groups, and at full size both have 200.** It costs 1.4 times the memory and a bigger machine. **At equal memory it is no yes.**
- **The doubt that was left:** does the lead shrink when the cards get finer? 36 groups are far from 200. **Tested with 60 groups on two machines (14:34 UTC): it lasts, +0.97 ± 0.16** (next).

**All figures of the look** (four pairs; `results/reading.txt` has every machine):

| `wide` minus `mwi`, both 36 groups, 160 minutes | bb/100 | The line | |
| --- | --- | --- | --- |
| **1. Among strangers** | **+1.26 ± 0.11** (+1.34, +1.14, +1.22, +1.32) | at least 0.3 and 2.5 errors | yes |
| The outside bot, `third`, `lean` | +1.36, +1.07, +1.34 (± 0.12 each) | | |
| **2. Weak tables, mean** | +0.31 ± 0.12 | not behind by 2 errors | yes |
| **3.** Folk, formula, amateur, learned | +0.36 ± 0.28, +0.11 ± 0.15, **-0.36 ± 0.19**, +1.13 ± 0.17 | none under -2 with 2 errors | yes |
| **4.** fcpa6 wins more | -0.0 ± 0.6 (38.3 outright from both) | not by 2 errors | yes |
| wide-T wins more | **-29 ± 4** (306.6 outright, 335.7 from today's tree, ± 4) | not by 2 errors | yes |
| Among strangers after 40, 80, 160 minutes | +0.90, +1.17, +1.31 (± 0.14) | no rule | |
| `lean` with resized bets | +2.11 ± 0.19 | no rule | |
| At equal speed (machine 1 was slow) | +1.26 ± 0.11, weak +0.36 ± 0.12 | no rule | the same answer |

- **It wins everywhere, not only from the bot whose sizes it knows:** `third` bets sizes that neither tree knows, and `lean` only sizes that both know.
- **The learners' hole stays open.** An attacker with many sizes still wins 307 outright. This tree also knows no raise to 6 blinds before the flop, where most of that comes from (`runs/adapting/` on `claude/people-kind-1`). **Before anybody pays for a full-size training: decide whether big raises go into the tree first.** Otherwise it may have to be paid twice.
- **At the amateurs it is 1.9 errors behind.** In the first look it was 1.83 ± 0.30 behind there.
- **What a full-size training costs:** about $6, and $12 to $13 with the exam and BR6 (`../full_size/README.md`, the kit is built and parked). It needs the owner's yes.
- **For the waiting list:** the event `night-look-read` has happened. Marking it frees `card-groups-again` and `trainer-more-per-round`. I haven't marked it, because somebody has to be put on both in the same change, and that is the manager's. The 60-group test is a first step of `card-groups-again`.
- **My own mistake, found and mended before this table was written:** I first played the check with the first look's 20-minute file instead of the 40-minute one. Playing the first look's own table again showed it: with the right file all rows are the same bit for bit.

## The test that is left: 60 card groups for both *(plan, 05:49 UTC, 26 December, before it started)*

The same script on machine 1, the same seeds and cards, only `G=60`. $0, about 7 hours. **It runs since 07:49 UTC and is done at about 14:40 UTC** (later than planned: the kit's first dry run needed the same four cores before it, and this training goes by the clock. The dry run with `wide` was to come between its two trainings. Another machine does that since 10:45). It has no rule and closes nothing. It says how far tonight's yes can be trusted at full size:

| The lead among strangers at 60 groups | What it means |
| --- | --- |
| 0.8 or more (it is +1.34 with 36 groups on this machine) | Finer cards don't eat it. The full-size training is a good bet |
| 0.5 to 0.8 | Open: some of it goes with every step to finer cards |
| under 0.5 | At 200 groups little may be left. I would not pay for it yet |

- **Its error is about 0.22:** one pair, cards 0.10 and the trainings' luck 0.2. With three more machines it would be 0.11: `M=2 G=60 W=$LAB/longer-60 setsid nohup bash docs/research/runs/next_tree/longer/longer.sh > ~/night60.txt 2>&1 < /dev/null &` after a `git pull` (M = 2, 3 or 4, 38 GB of disk). **That is the manager's to decide.**
- **It reads a little low for the bigger tree:** with 60 groups each group gets fewer rounds, and the bigger tree is the one that still gains at the end (+0.20 ± 0.12 from 80 to 160 minutes, today's +0.06 ± 0.12). It also needs about 17 GB, so some of its pages are squeezed.
- **What I expect:** 0.9 to 1.2.
- **It is a condition for the launch** (`../one_tree/README.md`, 4 and 5): under 0.5, no launch. It is read together with machine 3, which plays the same test (`claude/shared-tree-lines-3`), and the error stands beside the figure. My tests ran beside its first training from 08:01 to 08:07 and from 08:36 to 08:43 UTC, and the count of `five` at 09:26 for a minute. Together that cost it at most 1.3 of about 95 million rounds, with the tries of the memory's repair 1.9. That speaks for `wide`, by about 2%.
- **It also answers at equal memory:** today's tree with 60 groups against the bigger one with 36, both after 160 minutes, on the same cards. **READ at 11:10 UTC: level, no longer a loss.** The next section.

### How it is read at about 14:40 UTC *(written at 11:20 UTC, before `wide` had played a hand with 60 card groups)*

One command, once, when both machines have all their rows: `python3 ../one_tree/condition4.py OUT OUT` (mine, and `lines/60-3/out.tar.xz` of `claude/shared-tree-lines-3` unpacked). It prints the lead over both machines, whether condition 4 holds, and condition 5 for `wide`. With `five`'s figures from the long test behind it, condition 5 for `five`.

- **Tried on the 36-group rows of machines 1 and 3, which were read long ago:** the same figures as then, +1.34 and +1.22, together +1.28 ± 0.16.
- **If machine 3 isn't ready by 14:40,** I read my machine alone at once and say so. Its error is then about 0.22. When machine 3 comes, both together are the answer, whatever mine said alone.
- **The rounds stand beside it.** After 21 minutes `wide` has 8.1 million here, about 6,400 a second. If that lasts it ends at about 0.6 of today's tree's 93.5 million, the same share as with 36 groups on this machine (0.61). The usual is 0.76, so that is a handicap for `wide`. The command prints what it would be without it (no rule; with 36 groups it made +0.01).
- **What ran beside it:** my tests, at the lowest priority, and at 11:18 UTC twice 16 seconds of one core at the usual one.
- **The error of `five`'s figure** has both errors in it, its own lead's and that of the share that finer cards leave.

### The answer with 60 card groups *(read once with both machines, 14:34 UTC, 26 December)*

**ANSWER: YES, the lead lasts. With 60 card groups `wide` is +0.97 ± 0.16 bb/100 ahead of today's tree among strangers; 0.5 was asked for.** The two machines say +0.95 and +0.99. All figures: [`results/finer.txt`](results/finer.txt)

| `wide` minus today's tree, 160 minutes each, the same two machines | 36 groups | **60 groups** |
| --- | --- | --- |
| **Among strangers** | +1.28 ± 0.16 | **+0.97 ± 0.16** |
| The outside bot, `third`, `lean` | +1.33, +1.04, +1.47 | +0.94, +0.86, +1.10 (± 0.2) |
| Weak tables, mean | +0.11 | +0.29 ± 0.18 |
| Folk, formula, amateur, learned | -0.08, +0.03, **-0.48**, +0.96 | +0.41 ± 0.28, +0.53 ± 0.22, **-0.88 ± 0.24**, +1.10 ± 0.24 |

**Are the 1.26 the bigger tree's, or did 36 groups hurt today's tree more? Mostly the bigger tree's.** (No rule, worked out after the reading.)

- **At equal minutes finer cards bring today's tree more than the bigger one:** +1.09 and +0.82 against +0.70 and +0.59. So the lead gets 0.31 smaller, with an error of about 0.2.
- **But that is the training, not the cards, as far as two pairs can say.** With 60 groups each group gets fewer rounds in the same minutes, and the bigger tree needs them more. Its lead with 60 groups was still growing fast when the clock ended: +0.02, +0.68, +1.05 after 40, 80 and 160 minutes here, and +0.35, +0.67, +0.91 on machine 3. **At equal training per card group the lead loses nothing: -0.04, with an error of about 0.25** (`equal_training.py`). That is the lead, not the worth of finer cards: those bring both trees about 0.9 there.
- **At full size each group gets more training, not less:** 818 million rounds for 200 groups are 4.1 million a group. `wide` had 1.2 and 1.5 million here.
- **What I expect with 200 groups, for `wide` and for `five`: a lead of about 1.0, with an error of about 0.6.** Drawn on in a straight line at equal minutes it would only be about 0.25. I think that is too dark, because it books the missing training as if the cards had taken it. But two pairs can't rule it out, and nobody had trained `five` for 160 minutes with 60 groups (done since, 20:33 UTC: +1.19 ± 0.22, below).
- **Rounds:** `wide` made 69.6 million here against today's tree's 93.5 (0.74 of them), and 92.4 against 138.9 on machine 3 (0.66). 0.76 is usual, so that is a small handicap for `wide`. Without it: +0.99.

**Two things that aren't good:**

- **`wide` gets worse at the amateurs, -0.88 ± 0.24.** The exam refuses a loss of 2 at any kind, so there is room. `five` was **ahead** there in the long test (+0.80 ± 0.20 with 36 groups).
- **With 60 groups the attacker with ordinary bets (fcpa6) wins 3 to 4 more from both trees** (+3.1 ± 1.3 and +4.2 ± 1.4 from today's, +3.1 and +3.4 from the bigger one) at equal minutes. It doesn't touch the choice of the tree. **It may matter for finer cards at full size:** no attacker plays in `../../shared_tree/FINER_FIVE.md`. The exam has room for about 5 more than today, so 3 to 4 alone wouldn't stop a file. It is being measured with the real numbers of card groups since 14:40 UTC (`../finer_attack/README.md`).

### Equal memory after 160 minutes: level *(read once, 11:10 UTC, 26 December)*

One pair on this machine, `python3 finer.py OUT36 OUT60`. The cards' errors stand behind the figures. Two trainings add about 0.2, so **the first figure is +0.25 ± 0.23 with everything.**

| bb/100 | Among strangers | `b` | `third` | `lean` | Weak tables | folk | formula | amateur | learned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **The bigger tree with 36 groups less today's with 60** | **+0.25 ± 0.11** | +0.88 ± 0.16 | -0.17 ± 0.16 | +0.04 ± 0.17 | +0.23 ± 0.16 | +1.16 ± 0.36 | -0.04 ± 0.25 | -1.52 ± 0.30 | +1.29 ± 0.30 |
| What finer cards bring today's tree (60 less 36) | +1.09 ± 0.10 | +0.56 ± 0.15 | +1.19 ± 0.14 | +1.51 ± 0.15 | -0.09 ± 0.15 | -0.96 ± 0.34 | +0.09 ± 0.23 | +0.78 ± 0.28 | -0.26 ± 0.28 |

- **After 40 minutes the bigger tree lost at equal memory (-0.40 ± 0.15). After 160 it is level.** That was with 42 groups against 60, now it is 36 against 60, so the longer training helps the bigger tree more than its coarser cards cost it. The whole small lead comes from one stranger, `b`.
- **Finer cards are worth as much to today's tree as the bigger tree is:** +1.09 against +1.34, on this machine. So at equal memory it doesn't matter much on which of the two the memory is spent.
- **It says nothing about condition 4.** The question there is the lead when both have 60 groups. This row must not be read as a hint: it is known since the first look that finer cards help today's tree. Whether they help the bigger one as much is what the running training shows at 14:40.
- **Machine 3 says the same (14:34 UTC, `results/finer.txt`): +0.41 ± 0.12.** Both machines together: +0.33, with an error of about 0.16.
- **For the full size:** there both have 200 groups, and the bigger tree gets more memory. That is what the money buys. `five` needs less memory than today's tree, so this comparison doesn't bind it.

### `five` itself with 60 card groups: THE ANSWER *(read once, 20:33 UTC, 26 December)*

**ANSWER: nothing changes, the exam stays a good bet. With 60 card groups `five` is +1.19 ± 0.22 bb/100 ahead of today's tree among strangers, and the exam's program gives it a chance of 0.96 in the row that counts (0.50 was asked for).** The stand-in had said +1.05 and 0.95. All figures: [`results/five60.txt`](results/five60.txt)

| 160 minutes each, the same machine and the same cards, bb/100 | **`five` less today's tree** | `five` less `wide` | `wide` less today's tree |
| --- | --- | --- | --- |
| **Among strangers** | **+1.19 ± 0.10** | +0.25 ± 0.09 | +0.95 ± 0.10 |
| The outside bot, `third`, `lean` (± 0.15) | +0.96, +0.98, +1.63 | -0.00, +0.20, +0.54 | +0.97, +0.78, +1.09 |
| **Weak tables, mean** | **+0.96 ± 0.15** | +0.64 ± 0.14 | +0.31 ± 0.15 |
| Folk, formula, amateur, learned (± 0.25 to 0.34) | +1.20, +0.73, +0.17, +1.73 | +0.75, +0.30, +1.14, +0.39 | +0.46, +0.43, **-0.97**, +1.34 |
| fcpa6 wins more | +0.9 ± 1.3 | +0.6 ± 1.2 | +0.3 ± 1.3 |
| wide-T wins more | **-78 ± 8** | -57 ± 7 | -21 ± 7 |

- **The errors in the table are the cards' alone.** One training stands behind each file, and the luck of a pair's trainings adds about 0.2. So `five` less `wide` (+0.25 ± 0.22 with everything) isn't shown.
- **`five`'s lead hardly shrank with finer cards:** +1.36 ± 0.13 with 36 groups on three other machines, +1.19 ± 0.22 here.
- **It was still growing when the clock ended:** +0.40, +0.95 and +1.16 (± 0.2) after 40, 80 and 160 minutes.
- **It is level at the amateurs, where `wide` was behind.** At no weak kind is it behind.
- **If half of the lead is lost at full size, the exam takes the file 70 times in 100, if three quarters are lost 22 times.** (By the stand-in: 63 and 19.)
- **Rounds:** 68.1 million against `wide`'s 69.6 and today's tree's 93.5.
- **What it can't say:** what 200 card groups and the full training do. The full-size file runs since 19:39 UTC, and only its exam answers that.

### The plan it followed *(16:54 UTC, 26 December, before it was trained)*

**Why:** the exam's chance of 0.95 for `five` rests on a stand-in. `five` had its long training only with 36 card groups. How much of its lead finer cards leave was read off `wide`. This closes that gap: `five` is trained here for 160 minutes with 60 groups, on the same card tables, and plays the same cards as `wide` and today's tree did. $0, one training, about 3 and a half hours, done at about 20:45 UTC (estimated).

**It changes nothing about the launch.** The tree, its 200 groups and the kit are settled, whatever comes out here.

**What it can change: the order of the steps after the training.** Written before anything was trained:

| The exam's chance by `../one_tree/chances.py`, in the row that counts (a quarter of the lead is lost), with `five`'s own figures from here | What I say |
| --- | --- |
| 0.50 or more | Nothing changes: training, then the exam |
| Under 0.50 | The exam isn't a good bet by its own rule. I advise to let the finished file play against `big-tree` on free machines first. The manager and the owner decide |

- **It runs since 17:10 UTC.** The trial went through before it: 26 tables of `wide` and today's tree again, the same hands digit for digit, then two minutes of training and every table. The first start stopped at 17:09, because the trial's own files had filled the disk. They are deleted.
- **How it is read:** once, when `five60.sh` says "finished", with `python3 five60.py OUT`. It was tried with `wide`'s rows in `five`'s place and gave the figures known since 14:34 UTC.
- **Its error is about 0.22 among strangers:** cards 0.10, the luck of a pair's trainings 0.2. It is one machine and one training. The estimate it stands beside is +1.05 ± 0.20.
- **What I expect:** 0.9 to 1.3 among strangers, and at the weak tables level or a little ahead. `five` holds fewer numbers than today's tree, so each gets more training than `wide`'s.
- **What could go wrong:** the machine is slower or faster than on the night when `wide` and today's tree were trained. The rounds of all three stand in the reading.
- **The same hands:** the programs are those that played `five` with 36 groups. Before the training they play some of `wide`'s and today's hands again, and if one digit differs the script stops.
- **It gives way:** if the manager needs this machine, it is stopped.
- **Trade-offs:** none is new. The training goes by the clock and the bets are the tree's own.

`LAB=/home/user/lab bash docs/research/runs/next_tree/longer/five60.sh`. The training's seed is 1,318,808, which machine 1's block holds for `five`. The deals are 1,318,803 to 1,318,806, as for the two files beside it.

### The memory: machine 3's `wide` was killed after 30 minutes, and the repair *(09:52 UTC, 26 December)*

**What happened** (`lines/60-3/wide-first-try-kernel.txt` on `claude/shared-tree-lines-3`). `wide` with 60 card groups is larger than its limit of 12 GB, as planned, and the rest goes into compressed swap. It stood at the limit for 7 minutes, and then the kernel killed it, with 1.2 of 28 GB of the swap in use. Every page counted as "just used" at that moment, four threads asked for room at once, and the kernel found nothing to move out and gave up. Huge pages have no part in it: there were none.

**Seen again here in 4 seconds** with a small program that fills memory the same way (`hold_try.c`: 800 MB of limit, growing to 1.5 GB).

**The repair is `hold.sh`,** a small program beside the training:

- Once a second it looks how close the training is to its limit. From 98% on it moves pages out itself, down to 96%. So the training never stands at the limit.
- If it does all the same, it waits for a second instead of being killed.
- The limit is 13 GB instead of 12. The machine had 3.7 GB of room when it was killed.

**Tried:** the same small program, twice, goes through to its end with it (40 and 30 seconds, 1.5 and 1.8 million pages brought back, every page checked). It had to wait 2 and 5 times: each of those would have been a kill. The program asks for pages 25 times as fast as the trainer did. It also took over my own running training for 9 seconds and left it alone.

**Not tried:** `wide` itself for 160 minutes. I expect it to end at about 16 GB, 13 in memory and 3 squeezed into a good 1 GB, with about 1.4 GB of room left. The trainer writes its file early if less than 0.7 GB is left, and that shows in its line (`"full":true`).

**Machine 3, now. Nothing has to be stopped, and the minutes since 09:45 count:**

```
cd YOUR/CHECKOUT && git fetch -q origin claude/next-tree-1 && git show FETCH_HEAD:docs/research/runs/next_tree/longer/hold.sh > ~/hold.sh
setsid nohup bash ~/hold.sh > ~/hold.txt 2>&1 < /dev/null &
sleep 8; cat ~/hold.txt        # "holds .../training at 13000000000 bytes"
```

If the training has died before that: start it again as before, and then the same lines. It waits for the training. Every five minutes `~/hold.txt` says how often it moved pages out and how often the training waited. Please push it with the lines.

- **What doesn't change:** minutes, threads, seeds, cards, the reading rule. `mwi` never met its limit (10.9 GB at the end), so today's tree is as it was.
- **Does squeezing slow `wide` down?** In the first try it didn't show: 10,600 rounds a second in the seven minutes at the limit, 10,000 in the ten before. If it does later, that is a handicap for `wide`, and its rounds will stand beside `mwi`'s here (with 36 groups it made 0.61 to 0.75 of them).
- **50 card groups for both** would have been the way out if nothing held. It isn't needed, and it would have said less about 200.
- **On this machine** `hold.sh` waits for `wide`'s training (about 11:00 UTC). My three tries took about 0.6 million rounds from `mwi` here (09:48 to 09:50), 1.9 of about 95 million with the earlier ones.

## How the look ran

| Machine | `mwi`, million rounds | `wide`, million rounds | `wide`'s share | |
| --- | --- | --- | --- | --- |
| 1 | 129.8 | 79.7 | **0.61** | Restarted by its host at 01:45, between the trainings; `wide` had a slower computer |
| 2 | 136.2 | 102.0 | 0.75 | |
| 3 | 100.85 | 74.7 | 0.74 | All played at 03:42 |
| 4 | 147.9 | 101.5 | 0.69 | |

A million rounds a card group is 36 million in this table: 2.1 to 4.1 of them each, 2.8 and 2.2 were expected. No training was stopped early. A restart loses nothing but a training that was cut off: start the same command again (`ROOM=14` in front after a first `mwi`, `ROOM=10` after a first `wide`, if the disk check stops it).

**Machine 1's pair is unfair to `wide`, written at 02:49 UTC, before anybody had seen a difference between the trees.** Normally `wide` makes 0.76 of `mwi`'s rounds in the same time (0.70 to 0.79 in the first look). After the restart this container ran slower, down to 6,200 rounds a second after 10,900 at first, with all four cores busy and nothing squeezed out: probably a busy neighbour on the same computer. My guess: 0.1 to 0.2 bb/100 in this pair, a quarter of that in the mean of four. The files are whole: a table played again after the restart gave the same 3,000 figures.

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
- **If the disk is short:** it deletes no old file by itself. **Delete nothing in the lab's folder (taken back on 26 December, 06:40 UTC):** an earlier form of this line said that `files/mwi-*`, `files/wide-*` and others may go. They are needed again: `rich6` meets this look's finished `wide` and `mwi` on machines 2, 3 and 4 (`claude/shared-tree-1`). So `files/`, `longer/files/`, `tables/`, `b/` and every row stay.
- It builds only the trainer (a small patch, `files_at.patch`, in its own copy) and uses the second lab's other programs.
- **Detached, with `setsid nohup`, never as a session's own background task:** those are stopped after two hours, and a training that is cut off starts again from zero. A second command that only waits keeps the container awake.
- Nothing else may run beside it. The same command goes on after a stop.
- Its lines go to `claude/next-tree-lines-M`, folder `next_tree/longer/lines/M`.

## Seeds

1,318,801 to 1,318,840 (`docs/research/seeds.json`, "next-tree-longer"). Machine M (1 to 4) has S = 1,318,801 + 8 (M - 1): trainings of `mwi` S and `wide` S+1, deals among strong files S+2, cards at the weak tables S+3, fcpa6 S+4, wide-T S+5, S+6 and S+7 held. Practice, never counted: 1,318,833 to 1,318,840.
The weak players: the exam's kinds of tuning seed 1,316,659 and the folk's open people of 1,317,844, tables 50,000 and up of both. The first look played the numbers under 11,000 and the second lab 20,000 to 44,000. The card tables have seed 1 as before. No judging seed, no sealed people, no held-out table.
