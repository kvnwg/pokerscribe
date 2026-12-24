# The bigger tree with 128 hands a deal: six pairs on six free machines ($0)

Written on 24 December 2026, 18:46 UTC, before any of the six machines started and before anything of the bigger tree with 128 hands was read. The idea of the six pairs and the two sets of rules are the manager's.
It replaces the test in `../NEXT.md`. **RESULT: open.**

**The question.** Is `six-mwi` (today's tree, plus limps from every seat and two extra raises) worth a paid full-size training with the new trainer? Its gain has to come from weaker players, without a clear loss
among strong ones.

## Why six machines, and why 60 card groups

- **One pair can't tell the tree from luck.** In the lab with 10 groups one training of each tree could be 0.66 off over the ten tables. Six pairs, each trained on its own machine, show that luck by
  themselves: how far they lie apart is the error.
- **200 groups don't fit.** This tree would need about 20 to 25 GB there; a free machine gives 14.3. With 100 groups it stood at 8.15 GB after 3 minutes, with 60 at 5.97 (measured). It grows by about 1.7 times until the
  end (from the runs with 200 groups), so 60 is what stays near 10 GB. The step from 60 to 200 groups stays open. The paid job's two early looks meet it first.

## What each machine does (`run.sh`, M = 1 to 6)

| Step | What | Minutes (estimated) |
| --- | --- | --- |
| Build, card tables | 60 groups for the pair, 60 of another kind for the stranger. The same on every machine | 7 |
| Its own stranger | Today's tree, 128 hands, other card tables, 15 minutes on 4 threads | 15 |
| **Its own pair** | `six-mwi` and today's tree, 128 hands, 40 minutes on 4 threads each, a file at half time. Odd machines begin with the bigger tree, even ones with today's | 82 |
| Among strangers | One seat among five, and a stranger alone among five of the file: 3 million deals each way | 8 |
| Ten weaker tables | The seven old tuning tables and the exam's three weak kinds, 4,000 sessions of 300 hands each | 15 |
| fcpa6 | 100,000 deals against each file, the same deals, with every pot's kind | 7 |
| Bets off the menu | Resized bets (4,000 sessions), bots that always make the smallest raise or always raise the pot (1,500 each) | 6 |
| Among strangers, half-time files | 1.5 million deals each way, shown only | 4 |

**About 2 hours 25 minutes in all.** The whole script ran on my machine with tiny sizes (18:31 to 18:45 UTC, build included), and the same command again did nothing twice. From that trial I took only times, memory and errors: with these sizes the cards'
luck over six machines is about 0.15 over the ten tables, 0.10 among strangers, 0.5 for fcpa6 and 1.6 at the bots that always raise the pot (estimated).

Both files of a pair meet the same cards. No two machines share a card or a training seed. After every step the figures go to the branch `claude/pair-lines-M`.
The held-out tables and LBR6-wide-H aren't used.

## The rules

**A paid training of `six-mwi` needs all three parts, A, B and C.**

**A. The older rules stay in force:** `../../big_tree/PLAN.md`, "What could settle it, for $0", on #302's files at 256 million iterations, read there. Nothing here replaces them.

**B. These, over the six pairs.** "Error" is the larger of two: how far the pairs lie apart (which holds the luck of the trainings), and the luck of the cards.

1. The bigger tree is ahead of today's by 2 errors over the ten weaker tables, and over the exam's three weak kinds.
2. Among strangers its gap less 2 errors is above -0.75.
3. fcpa6 doesn't win more from it by 2 errors.
4. It isn't behind by 3 errors at any single one of the ten tables.
5. If it is behind by 3 errors and by more than 2 at any of the bets off the menu, the owner sees that figure before anything else. **The bots that always raise the pot will probably be such a case:** with today's trainer this tree
   was 29.6 ± 1.0 behind there. So the owner gets that figure in any case, whatever it is.
6. If more than 5% of its decisions at one of the three weak kinds are off its own tree, the owner sees that first.

If 1, 2, 3 or 4 fails, there is no paid training of this tree with this trainer, and one page says so.

**Read once,** with `python3 pairs.py read LINES`, when all six are complete, or at 23:30 UTC with at least five. With fewer nothing is read, and the missing pairs run first. The reader looks at no figure of an incomplete pair.
Until then only the steps and the missing files are looked at.

**Shown beside it, no rules:** what fcpa6 wins in flops of three or more players and in limped ones among them, whether the bigger tree gains on today's in the second half of the training, how often each file limps, and the memory.

**Part C, added by the manager at 19:18 UTC, before any figure of the pairs was read.** This tree's gain is all against weaker players, and there the safer council already wins on any file. So the safer council plays on `mwi-2.bps` and
on `lean-2.bps`, on the same cards, at the exam's three weak kinds, on each machine right after its pair (`council.sh`, written by the session that tested the council on the outside bot's file; about 45 minutes a machine).
**The rule: the bigger tree has to be ahead by 2 errors there too, or this training isn't proposed as it is.** The other purchase is then today's tree with the same trainer (`../full_size/PLAN.md`).

**The machines may differ in nothing but their seeds** (and in which tree they train first). The reader checks it from their lines and refuses the whole reading otherwise: the same card tables, each machine's own seeds, the same
number of sessions and seconds of training, and errors of the cards that fit the same number of deals (the number itself isn't in the lines). How many rounds each made in its time is shown.

**Stopped once, and why (19:03 UTC).** The first `train mwi` failed at once on machines 1, 3 and 5: `memory allocation of 17179869184 bytes failed`. The trainer asks for one block of 17.2 GB of address space and touches only part
of it, and Linux refuses a single request larger than the machine's memory. It is my omission: my own machine had `vm.overcommit_memory=1` since the morning, so the trial didn't show it, and `run.sh` doesn't say it. The machines set
it for themselves (`echo 1 > /proc/sys/vm/overcommit_memory`) and gave the same command again; 2, 4 and 6 were to set it before. No figure had been made. Script, sizes and seeds are unchanged, and it changes no result: only when memory is granted.

## What it can't show

- **200 card groups**, and a long training. A full-size file gets about 20 times these rounds for 3.3 times the groups (estimated).
- The strangers know no limps and read one as a raise. The exam's strong files are of the same kind.
- A pair that I started on my own machine at 18:25 UTC was stopped for the trial of this script. It isn't read and isn't part of this.

## Seeds (`docs/research/seeds.json`, "trainer-pairs")

Machine M has S = 1,317,461 + 20 (M - 1): the stranger S, the bigger tree S+1, today's S+2, strangers' matches S+3, fcpa6 S+4, the seven old tables S+5 to S+11, bets off the menu S+12 to S+14. The exam's weak kinds:
1,316,685 + M in its tuning range, one seed for the three kinds (that range is nearly full; 1,316,685 itself went to another test at 18:19 UTC, before any pair played), so they share a machine's cards. The strangers' card tables: 1,317,477. M = 7 is the trial with tiny sizes (weak kinds on 1,316,699), never read for strength.
