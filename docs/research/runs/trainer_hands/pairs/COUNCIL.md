# Does the bigger tree still win more once the council sits on both files? ($0)

**RESULT: yes, part C holds. +3.03 ± 0.45 bb/100** for the bigger tree over the exam's three weak kinds, with the safer council on both files. The rule asks for more than 2 errors (0.89). Read once, 24 December, 22:29 UTC, all six machines complete.
The whole output is in `council-reading.txt`, the machines' lines in `lines/`.

| Bigger tree minus today's, bb/100 | Lowest pair | Highest pair | Together |
| --- | --- | --- | --- |
| **Under the council, the three weak kinds** | +1.38 | +4.30 | **+3.03 ± 0.45** |
| `formula` | +1.18 | +6.07 | +4.16 ± 0.75 |
| `amateur` | -0.73 | +5.16 | +2.96 ± 0.92 |
| `learned` | +1.10 | +2.91 | +1.96 ± 0.48 |
| Without the council, the same machines | +1.43 | +2.06 | +1.81 ± 0.09 |
| By the chips instead of the pricing | +2.14 | +4.49 | +3.14 ± 0.56 |
| Half weak kinds under the council, half strangers | +0.70 | +2.26 | +1.57 ± 0.24 |

| What the council adds, priced | To today's tree | To the bigger tree |
| --- | --- | --- |
| The three together | +12.33 ± 0.30 | +13.54 ± 0.32 |
| `formula` | +13.37 ± 0.52 | +14.68 ± 0.53 |
| `amateur` | +13.28 ± 0.60 | +14.67 ± 0.80 |
| `learned` | +10.34 ± 0.45 | +11.28 ± 0.54 |
| Moves changed | 3.2% | 3.3% |

- **The council takes nothing of the lead away.** The worry was that both win the same money. By the figures 167% of the lead is left: the lead without it, +1.81, plus the +1.21 ± 0.46 that the council adds more to the bigger tree.
- **That the lead grows isn't shown.** We asked whether it stays, not whether it grows. The +1.21 is 2.6 errors, and two of the six pairs show about none of it (-0.42 and +0.22). Safe to say: the lead stays. Why it might grow, I didn't look into.
- **The answer doesn't hang on the extra or on the pricing.** Every pair is ahead (+1.38 to +4.30), and the plain chips say the same.
- **The error is the spread between the pairs** (0.45). The luck of the cards alone is 0.37 (worked out afterwards). So the pairs lie apart about as far as the cards explain.
- **It says nothing about a full-size file,** or about the council on strong players with this tree: see "What it can't show".

*Everything below was written before the reading: on 24 December 2026, from 20:15 UTC, before a hand of it was played and before anything of the six pairs was read. The question and the rule are the manager's. The machines started at 20:52 UTC, the last one finished at 22:28.*

**Why.** All of the bigger tree's gain is at weaker players, and there our council already wins about 10 bb/100. If the council takes most of that gain on both trees, a paid training of the bigger tree buys little for the bot we would
field, and today's tree, stronger among strong players, is the better buy.

## What each machine does

After its pair is complete, on the machine that has the pair's files:

```
git fetch origin claude/outside-base-1
P=docs/research/runs/trainer_hands/pairs
git checkout FETCH_HEAD -- engine/crates/council/examples/lab.rs $P/council.sh $P/council.py $P/COUNCIL.md
M=1 bash $P/council.sh
```

(The two git lines aren't needed once these files are on `claude/trainer-average-1`.) The same command goes on after a stop. It pushes to `claude/pair-lines-M`, as `run.sh` does, and says `council M finished` at the end.

**A machine that may push only to a branch of its own** (at 20:52 UTC no `claude/pair-lines-M` was on the server) starts it with `NOPUSH=1` in front. After every part `~/pair-lab/council.json` is up to date. It goes into `lines/council-M.json`, beside the
pair's `pair-M.json`, with `~/pair-lab/council-steps.txt` as `council-steps-M.txt`. The council's figures are in it, so nobody looks inside before the reading.

| | |
| --- | --- |
| The files | `mwi-2.bps` and `lean-2.bps` of that machine, with its card tables `k60` |
| The council | The safer version, with exactly the options of `../../exam/outside/council-pays-first.json` |
| The tables | The exam's three weak kinds, on the machine's own tuning seed 1,316,685 + M: the players, cards and dice that both plain files met in the pair's own test |
| Step 1 | The council and the plain file beside it on each of the two files, **200 sessions** of 300 hands a kind |
| Step 2 | Both plain files, **20,000 sessions** a kind. The first 4,000 are the pair's own |
| Time | 40 to 45 minutes on 4 cores: 39 in the rehearsal, build included. The 24 parts of 50 sessions take 65 to 112 seconds each. A slower machine only takes longer, nothing goes by the clock |

**How it is read: in two steps, as the exam does.** The bigger tree's lead under the council is its lead without the council (step 2), plus what the council adds to it more than to today's tree (step 1). That is the same figure as a
direct comparison, with less luck in it. What the council adds is taken *priced*, as in the trial on the outside bot's file: each changed move is played out against the file's own, here 240 times instead of 60, because it costs nothing here.
The error counts that the two steps share sessions, and the three kinds of one machine are averaged session by session, because they share their cards.

**Two choices of mine:** 20,000 plain sessions instead of the 4,000, because they take 3 minutes and bring the rehearsal's error from 0.59 to 0.51, and the 240 replays. The longer plain step changes nothing in the pairs' own rules, which are read
on their own 4,000.

## The rule

Over the six pairs. "Error" is the larger of two, as in `README.md`: how far the pairs lie apart, and the luck of the cards.

**The bigger tree counts as useful under the council if it is ahead over the three weak kinds together by 2 errors. If not, the paid training isn't proposed as it is.**

- **Read once,** with `python3 council.py read LINES`, when all six machines have everything. Before that the reader shows nothing. LINES holds the six `pair-M.json` and the six `council-M.json`.
- **Shown beside it, no rule:** each kind alone; the lead without the council on the same machines; what the council adds to each file; the same in chips; and the average of this figure and the pairs' own gap among strangers, because the exam weighs strong and weak half and half.
- **The reader refuses the reading** if a machine played other hands than its pair did, or if the machines differ in their sizes, options, card tables or program, or if a move was illegal.

**What it can see.** I expect an error of 0.4 to 0.6. The rehearsal's tiny files give 0.51 for the cards over six machines (0.8 to 1.1 for one kind alone, 0.7 in chips). On top comes how
much two trainings of one tree differ. With an error of 0.5, a true lead of 1.0 passes about 4 times in 10, one of 1.5 7 times, one of 2.0 9 times, and no lead at all 2 times in 100 (simulated). "Not shown" therefore doesn't mean that the council takes the whole gain. The table says how much is left.

## Checked first: does the council understand a file that limps?

Yes. Six players who all play one file: in the first two rows one of them has the council on top, in the others five. The files are trial ones (40 seconds of training; one `mwi` file of 270 seconds). `mwi` limps with about 1 in 9 hands under the gun.

| | Today's tree | Bigger tree |
| --- | --- | --- |
| Moves that a council among five copies of its file changed, 100 sessions of 300 hands | 1 of 41,692 | **0 of 44,823** |
| The version without the account, the same | 3 | 0 |
| Another player counted as "surely not our file": after 50, 100, 200, 300 hands (12 sessions) | 0% each | 0% each |
| Ever, for a moment, within the first 50 hands (80 sessions) | 0.4% ± 0.3 | 2.3% ± 0.7 |

- **The gate is shut where it counts.** If the council misread limps, its doubt would grow with every hand and stay. It goes away instead: after 50 hands and later nobody was doubted in the 12 sessions, on either file, nor on the longer trained `mwi` (8 sessions of 100 hands).
- **For a moment in the first hands it opens more often on the bigger tree.** That is under the 1 in 20 it promises. Nothing came of it: all players still in the hand have to be doubted, and all four kinds of model have to agree.

## What it can't show

- **60 card groups and 40 minutes of training.** The council wins more from a weak file than from a good one (its first version: +16 on our lab file, +14 on the outside bot's), so what it takes away may be another share at full size.
- **Strong players.** With the gate shut the council plays the file there, so the pairs' own gap among strangers stands for it. That is assumed here, not measured.
- **Tuning tables,** and three kinds that the council was chosen with.

## The rehearsal

24 December, 20:10 to 20:49 UTC, on the tiny pair (M = 7, its own test at the weak kinds played again with 4,000 sessions first), at full size, with these scripts. **Everything was complete, 39 minutes.** From it I took times, sizes, errors and faults, no figure of strength.

- The plain files' first 4,000 sessions give the pair's own figures (to 0.001), and the plain file beside the council plays the same hands as without it. No illegal move.
- The same command again does nothing twice, and a part that is gone is played again, with the same rows, also on another number of threads.
- The push was tried against a throwaway repository: new lines, nothing new, and a branch that somebody else had moved on.
- **Changed after it, and tried again:** the check that all machines run the same program now looks only at the files that play these tables. Before, one helper with a newer checkout would have stopped the whole reading.
- Leave the machine's `~/pair-lab` where it is until its council has finished. The lines need about 30 KB.

## Seeds

Players and cards: the pairs' own weak-kind seeds, 1,316,686 to 1,316,691, sessions 0 to 19,999. The check of the gate: cards 1,317,199, on the tiny pair (M = 7) and on trial files trained on 1,317,597. The rehearsal: 1,316,699. Nothing of these was read for strength.
