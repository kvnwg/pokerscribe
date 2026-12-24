# Which tree should the next full-size file use? (step 4.2 of the audit's plan, $0)

Written on 23 December 2026, before any of these files was trained. The owner approved the step the same day
(decision 2). It adopts nothing: the full-size file must still pass the new exam.

**The question.** The tree is the list of moves the bot knows. Three are left: today's (S), MW (limps from every
seat, and a pot-size raise in pots of three or more) and MWI (MW, and raises that grow with the limpers). The
audit trained each once. Lab files from one recipe differ by 1 to 4 bb/100 at weaker tables from training luck
alone, so one training each can't settle it.

## The runs

Four free machines, 4 cores each. Each one trains S, MW and MWI once with the fast trainer: 10 card groups, the same
40 minutes on 4 threads, one after the other. Then it plays them all on the same deals. `run.sh` does everything.

| Test | Against | Size on each machine | Error over four machines |
| --- | --- | --- | --- |
| Strong strangers | Five files of today's tree with **other card groups** (Sb) | 4 million deals a tree | about 0.1 |
| Strong strangers that limp | Five files of tree M with those other card groups (Mb) | 4 million deals a tree | about 0.1 |
| Weaker players | Ten tables: four of invented amateurs, two of the simulator's bots, four learned from recorded hands | 400,000 hands a table | 1 to 2 a table |
| Attackers | fcpa6 and wide-T against each tree | 100,000 and 6,000 deals | 0.6 and 3 to 4 |

**Why two kinds of strangers.** Today's tree has no limps except from the small blind, so its files read a limp as a raise. A
limping tree could then win just because the others misread it. Strangers of tree M know limps. A gain has to hold
as the average of both kinds, and both are shown.

Matches among relatives (the same card groups) are played and shown, and never decide.

## The rule

Every difference is one tree minus another on the same machine, then the average over the machines. Its error is the larger
of two: the cards' luck, and how far the four trainings lie apart.

1. **MW or MWI qualifies** if it is ahead of today's tree by 2 errors among strangers or over the ten weaker tables, and
   - among strangers, the lower 95% bound is above -0.75;
   - at none of the ten weaker tables is it behind by 3 errors;
   - fcpa6 and wide-T don't win more from it: the upper 95% bound is under +10 and under +20.
2. **If both qualify:** the one ahead by 2 errors among strangers. If neither is, the one ahead by 2 errors at the weaker tables.
   If neither is, MWI, because it's smaller: 2.81 times today's tree against 3.46 (17 against 20 GB a file, about 100
   against 122 GB to train).
3. **If neither qualifies:** today's tree stays, and the training of a bigger one (up to $25) isn't bought.

The files after 13 minutes of training play the strangers too. If a bigger tree gains on today's between 13 and 40 minutes, it
will probably gain more at full size, and the report says so. It doesn't change the rule.

## What this can't show

- Whether the lab's order holds with 200 card groups and 20 times more situations.
- Anything about search: its tables grow with the tree.
- Anything about real strong players. The strangers are ours, with other card groups.

## Seeds

1,317,001 to 1,317,100 (`docs/research/seeds.json`, "audit-tree-choice"), i = 1 to 4 for the machine. Training: S 1,317,000 + i,
MW 1,317,010 + i, MWI 1,317,020 + i. The strangers' card tables 1,317,030 + i, their trainings 1,317,040 + i and 1,317,050 + i. Matches
1,317,060 + i, weaker tables 1,317,070 + i, fcpa6 1,317,080 + i, wide-T 1,317,090 + i. The rest is held.

## Files

`run.sh` (one machine's part; it skips what is done), `read.py` (`one`: a machine's numbers, `pool`: all of them and the choice).
The programs and the tree files are the audit's: `docs/research/runs/audit_2026_12_23/programs/` (`vec`, `x21/specs`, `x22`, `x24`, `pops`).
