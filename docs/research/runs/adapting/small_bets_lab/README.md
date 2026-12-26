# What do the two free rules for small bets cost elsewhere? ($0)

**Written on 26 December 2026, 06:50 UTC, before a hand was played. The rows aren't in yet.** Nothing here changes a gate or adopts a version.

**News from 07:09 UTC, before these rows were in:** against ordinary people the second rule costs 3.0 ± 0.3, so `small-bets` is out by the rule of `runs/adapting/` (step N), and a narrower form, `tiny-bets`, is judged there. This test is read all the same, once and by its own rule: it says what the wider form does among strangers.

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

## What it can't see

- **These are lab files.** The same rules on `big-tree` are counted in `runs/adapting/` (step N), against people who play the trick and people who don't.
- The council isn't at the table.

## Files

- `small_bets_lab.sh`: one machine, one command (needs the file, its card tables, the strangers' folder and the outside bot's small file).
- `read.py`: the reading.
- Seeds: block `small-bets-lab`, 1,319,761 to 1,319,780. Machine 2 uses the first four, machine 4 the next four, machine 3 the four after them.
