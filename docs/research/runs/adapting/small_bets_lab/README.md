# What do the two free rules for small bets cost elsewhere? ($0)

**Read once, 26 December 2026, 07:20 UTC, all three machines together. The answer is no:** folding less to every small bet costs 0.37 ± 0.01 bb/100 among strangers and 2.42 ± 0.06 at weak tables. $0. Nothing here changes a gate or adopts a version.

The rule was written at 06:50 UTC, before a hand was played. At 07:09 UTC, before these rows were in, `runs/adapting/` (step N) had already dropped `small-bets` against ordinary people (the second rule costs 3.0 ± 0.3 there). Both tests say the same. A narrower form, `tiny-bets`, is judged there.

## Like you're five

Our file knows no bet smaller than a third of the pot. Somebody who bets one chip therefore gets far too many folds from it. Two free rules mend that: a tiny bet is answered like a check, and against any other bet smaller than the ones it knows the file folds less often (`read=never-all-in+near-all-in+small-bets`, on `claude/people-kind-1`, commit c57637a0b). They were built against people who play that trick. Here we ask the other question: **does the mend cost anything against everybody else?**

## What is played

The same file twice, with and without the rules, on the same cards. Three free machines, about 35 minutes each.

| | |
| --- | --- |
| **Files** | Two of today's tree (the shared tree's lab, machines 2 and 4, after half of their training: 20 minutes, 60 card groups) and one of the bigger tree `wide` (the longer look's machine 3, 160 minutes, 36 card groups) |
| **Strangers** | The outside bot's small file, `third` (sizes that nobody else has) and `lean`, five of them round our file and our file among five of ours: six tables, 1,000,000 deals each |
| **Beside them, no rule** | `lean` with every bet resized to 0.4 to 2.3 times, 500,000 deals |
| **Weak players** | Formula, amateur, learned and folk, 10,000 sessions each |
| **Attackers** | fcpa6 (50,000 deals) and wide-T (3,000) against five of the file |

## The rule

`small-bets` minus the plain reading, bb/100, both machines with today's tree together. The error is the larger of the cards' luck and how far the machines lie apart. **The rules cost nothing if all of this holds:**

1. **Strangers:** the mean of the six tables isn't 2.5 errors below zero, and less 2 errors it is above -0.25.
2. **Weak players:** the mean of the four kinds isn't 2.5 errors below zero, and less 2 errors it is above -0.5. No single table is 2.5 errors below zero.
3. **Attackers:** neither wins more by 2 errors.

The machine with the bigger tree is told beside it. Read once, by `read.py`, when all three are in.

## What came out

`small-bets` minus the plain reading, bb/100. The error is the larger of the cards' luck and how far the machines lie apart.

| | Today's tree, two files | The bigger tree, one file |
| --- | --- | --- |
| **Strangers, six tables** | **-0.37 ± 0.01** | -0.20 ± 0.02 |
| Five of the outside bot round our file; our file among five of ours | -0.26 ± 0.02; -0.24 ± 0.02 | -0.26 ± 0.03; -0.23 ± 0.03 |
| The same with `third` | -0.91 ± 0.04; -0.78 ± 0.04 | -0.42 ± 0.04; -0.32 ± 0.04 |
| The same with `lean` | 0.00; 0.00 | 0.00; 0.00 |
| `lean` with every bet resized (no rule) | -0.48 ± 0.29 | -0.03 ± 0.12 |
| **Weak players, four kinds** | **-2.42 ± 0.06** | -2.00 ± 0.08 |
| Amateur | -5.26 ± 0.12 | -4.62 ± 0.16 |
| Folk | -3.86 ± 0.19 | -2.60 ± 0.25 |
| Learned | -0.35 ± 0.10 | -0.54 ± 0.12 |
| Formula | -0.22 ± 0.04 | -0.22 ± 0.05 |
| **fcpa6 wins more** | +0.45 ± 0.23 | -0.42 ± 0.42 |
| **wide-T wins more** | -80.86 ± 5.66 | -99.91 ± 8.23 |

1. Strangers: no. 2. Weak players: no. 3. Attackers: yes. **All three were needed.**

**In plain words:** most people who bet small mean it. Somebody who calls them more often pays them. Only wide-T, who bets any size on purpose, wins far less (81 of his 329). So the hole is real and large, but this mend is too wide. What may stay is what touches only bets that nearly nobody makes: `tiny-check`, and perhaps `tiny-bets`.

## What it can't see

- **These are lab files.** The two of today's tree are half trained. The same rules on `big-tree` are counted in `runs/adapting/` (step N), against people who play the trick and people who don't.
- The council isn't at the table.

## Files

- `small_bets_lab.sh`: one machine, one command (needs the file, its card tables, the strangers' folder and the outside bot's small file).
- `read.py`: the reading, `reading.txt`: what it printed, `rows.tar.xz`: the rows of the three machines (`python3 read.py 2/rows 4/rows bigger 3/rows`).
- Seeds: block `small-bets-lab`, 1,319,761 to 1,319,780. Machine 2 uses the first four, machine 4 the next four, machine 3 the four after them.
