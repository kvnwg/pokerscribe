# The fifth exam, read: `four-flopturn` is adopted by the exam's rule, alone and with today's council

Read once on 28 December 2026, 10:44 UTC, by the exam's own reader (`prepare.py result`) on the owner's Mac. Run `exam-fifth-1` on commit 0ac088e38, one rented 64-core Spot machine, 166 minutes from the launch to the end, no stop, **$4.20 of $5.00**. Judging seeds 1,316,733 to 1,316,735, used up. **The exam itself is sound:** the known reading repeats, all four known bad versions are refused, and the same file under a second name gets exactly 0 everywhere.

**In plain words.** The new playbook practised four times as long as `five` and sorts its cards more finely. Against strong players it wins 1.25 more per 100 hands than `five`, twice on fresh cards. Against weak players the two are about level. No attacker wins more from it.

**It isn't our best bot yet.** The check for holes comes first (`../../next_tree/long_training/holes/PLAN.md`), then the exam of the whole bot with its thinking, then the owner's word.

## The verdicts

| Version | Verdict | Fails | Strong players | Weaker players |
| --- | --- | --- | --- | --- |
| **four-flopturn** (alone, against `five` alone) | **adopt** | nothing | yes | no |
| **four-flopturn-council** (against `five` with the same council) | **adopt** | nothing | yes | not settled |
| four known bad versions | don't adopt | each by the check that must refuse it | | |
| a second name of the fixed file | the same | nothing | no | no |

## The file alone, over `five` alone, bb/100, same seat, same cards, one standard error after the ±

| Table | Test 1 | Test 2 | Both | Over the fixed file (R+), both |
| --- | --- | --- | --- | --- |
| Five of `five` | +1.06 ± 0.33 | +1.54 ± 0.33 | +1.30 ± 0.23 | +4.63 ± 0.30 |
| Five of our smaller stranger | +0.56 ± 0.36 | +0.74 ± 0.36 | +0.65 ± 0.25 | +2.72 ± 0.29 |
| Five of our bigger stranger | +1.28 ± 0.36 | +1.32 ± 0.36 | +1.30 ± 0.26 | +4.63 ± 0.29 |
| Five of the outside bot | +1.59 ± 0.32 | +1.90 ± 0.33 | +1.74 ± 0.23 | +4.05 ± 0.29 |
| **All strong files** | **+1.12 ± 0.17** | **+1.38 ± 0.17** | **+1.25 ± 0.12** | +4.01 ± 0.15 |
| Weak: formula | +0.19 ± 0.30 | +0.19 ± 0.30 | +0.19 ± 0.21 | +4.39 ± 0.25 |
| Weak: amateur | +0.53 ± 0.35 | +0.27 ± 0.34 | +0.40 ± 0.24 | +7.45 ± 0.30 |
| Weak: learned | -0.19 ± 0.33 | +0.00 ± 0.33 | -0.09 ± 0.24 | +1.33 ± 0.29 |
| **All weak tables** | +0.18 ± 0.19 | +0.15 ± 0.19 | +0.17 ± 0.13 | +4.39 ± 0.16 |

9,000,000 hands at each strong table, 10,800,000 at each weak one. **The other seating** (what one strong file wins from five of the new one, less what it wins from five of `five`; less is better): -1.32 ± 0.24, -1.02 ± 0.26, -1.55 ± 0.26, -1.25 ± 0.24, **together -1.29 ± 0.13**.

`five` counts as a stranger here, because the two files sort cards differently.

## With today's council, over `five` with the same council

| Table | Test 1 | Test 2 | Both |
| --- | --- | --- | --- |
| **All strong files** | +0.99 ± 0.25 | +1.20 ± 0.24 | **+1.09 ± 0.17** |
| `five` / smaller stranger / bigger stranger / outside bot | | | +1.28 ± 0.24 / +0.60 ± 0.44 / +0.91 ± 0.36 / +1.58 ± 0.32 |
| **All weak tables** | +0.72 ± 0.46 | +0.14 ± 0.45 | **+0.43 ± 0.32** |
| formula / amateur / learned | | | +0.04 ± 0.52 / +0.65 ± 0.61 / +0.60 ± 0.53 |
| The other seating, strong files (less is better) | -1.31 ± 0.28 | -1.40 ± 0.27 | -1.36 ± 0.19 |

Over the fixed file it wins 17.63 ± 0.30 more at the weak tables (20.23, 21.13 and 11.53) and 4.08 ± 0.17 among strong files.

## The attackers

| Attacker | Wins more from it than from the fixed file | Allowed |
| --- | --- | --- |
| fcpa6 | +0.02 ± 3.30 | under 10 |
| wide-T | -148.08 ± 19.35 at a tenth of the deals, -127.73 ± 11.69 at a quarter | under 20 |
| BR6 | not asked here: its tree is another one than the fixed file's. The check for holes asks it | 5 |

**Passing wide-T says little:** the file reads a tiny first bet as a check, as `five` does (-131 ± 35 in the fourth exam), and the fixed file doesn't.

## What this exam can't see

- Nothing here thinks, and nothing has the mend for very big raises. Both sat without them.
- B0, the old rule engine, hasn't sat these tables, so nobody may say from this page that the file beats weak players.
- Somebody who has our file, knows the council and fakes weakness doesn't sit here.

**It did better than expected.** The lab and the direct test had led us to expect +0.58 ± 0.08 among strangers and a chance of 0.66.

The reader's whole page: [`results/reading.txt`](results/reading.txt). The raw results lie on the owner's Mac and in the run's storage and follow here in a later pull request.
