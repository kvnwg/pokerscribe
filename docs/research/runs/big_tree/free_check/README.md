# The free check of the bigger tree ($0, one free machine)

Safeguard 2 of `../PLAN.md`. The questions and the rules below were written on 24 December 2026, before any result. The plan changed
trainer that day, so the files are made again with **today's trainer**. A first check on the new trainer's files was stopped
half way and nobody read it.

**The files**, all with 10 card groups and 2 threads each. The lengths were fixed at the start, after three minutes of trying each tree: 117 million
iterations for today's tree, about 80 minutes, and 83 million for each of the others, 0.71 of that. They took 83 minutes, and 94 to 113 for the others. Route L's tree costs as much an iteration as
`six-mwi` (783 decision points against 768 at the same moment), so the same number is the same time.

| Name | Tree | Training | The discounts end at | Seed |
| --- | --- | --- | --- | --- |
| S | Today's | 80 minutes, and a file after a quarter of that | 8% | 1,317,226 |
| MWI | `six-mwi` | 80 minutes | 8%, as R4's did (7%) | 1,317,227 |
| M | Route L's: today's, plus limps from every seat | As many hands as MWI | 8% | 1,317,252 |
| MWI2 | `six-mwi` | As many hands as MWI | 8% | 1,317,229 |
| LONG, LONG2 | `six-mwi` | As many hands as MWI | 27%, as R+'s did | 1,317,228 and 1,317,246 |
| Sb, Mb | Today's and one with limps | The strangers: other card groups, 15 minutes of the new trainer on 4 threads | | 1,317,249 and 1,317,250 |

**One restart.** LONG and LONG2 first trained at the same time, and together they needed more memory than the machine has. The system stopped LONG after five
minutes. It was trained again from the start, alone, with the same seed and length, while the first matches used the other two cores. Nothing had been read.

## The questions

1. **Does the bigger tree lose anywhere the exam will look?** S and MWI take one seat, on the same cards, at the seven old tuning
   tables and at the exam's three weak kinds (tuning seeds). 20,000 sessions of 300 hands a table.
2. **What do bets off its menu do to it?** The same two files against four kinds of opponents: five copies of each file whose
   bets are resized to 0.4 to 2.3 times what they meant, five bots that always raise the minimum, five that always raise the pot.
3. **How often can't its tree follow the hand?** The share of decisions off the tree, everywhere above.
4. **Can search stand on it?** Coarse search tables on the lab file, then the searcher in one seat. It has to run without one
   illegal move. How well it plays isn't read.
5. **Does the bigger tree still hold among strong strangers with today's trainer?** The tree was picked with the new one, which
   learns more from a minute. One seat among five of Sb, and among five of Mb, 4 million deals each. Two comparisons: MWI against
   S after the same time, and against S's early file, which has about the same training for each situation. The full-size run
   is close to the second kind: it gives the tree about 0.7 times as much a situation as R4 had.
6. **When should the discounts end?** The trainer weighs its early rounds down, up to a point. R4's point came at 7% of its
   training, R+'s at 27%. Nobody had tested the choice when this was written.

7. **What do its two extra raises add to Route L's tree?** `six-mwi` is Route L's tree (M here) plus a pot-size raise in pots of three
   or more, and raises that grow with the limpers. Route L's file L4096 is now the one to beat, and the lab never played these two
   trees among strangers. M joins S and MWI in questions 1, 2 and 5, and fcpa6 attacks all three (100,000 deals, the same cards).

8. **Does more training make fcpa6 win less from Route L's tree?** Added on 24 December, 07:30 UTC, after the first real exam refused L4096 on fcpa6
   (+8.04 ± 1.51 more than from R+), and before any result here was read. fcpa6 also attacks the half-way files of M and MWI, on question 7's deals.

The ten other weaker tables and wide-T are measured already (`../../tree_choice/`) and aren't repeated.

## The rules

- **Stop and report** if MWI is behind S by 3 errors at any table, or if the average over the ten tables is behind by 2 errors, or if any
  file makes an illegal move, or if more than 5% of its decisions fall off the tree at a table of the exam's kinds.
- **Stop and report** if, among strangers (the average of both kinds), MWI is behind S's early file by 2 errors and by more than 0.5.
  Behind the file of the same time is only reported: it says what the bigger tree costs before it is trained enough.
- **Stop and report** if M is ahead of MWI by 2 errors among strangers or over the ten tables, unless fcpa6 wins more from M by 2 errors.
  Then the two raises bought nothing here, and training Route L's file further is the rival plan.
- **Added with question 8, before any result was read. Stop and report** if fcpa6 doesn't win less from MWI than from M by 2 errors: then the
  reason for this tree hasn't repeated.
- **Added after the independent review (its finding 1), 24 December, 08:30 UTC. Stop and ask the owner** if this tree reads more than 0.3 behind Route L's
  among strangers, or more than 2 behind over the ten tables. The two raises may cost strength among strong files, and the rules above couldn't stop for it.
  **Also from the review: ask the owner** if MWI reads 0.3 to 0.5 behind S's early file among strangers (0.1 since the re-check, below), or if the searcher makes an illegal move or doesn't run.
  When these lines were written, the ten tables of question 7 had been played, but nobody had opened them. The rest of question 7 hadn't started.
- **Also added: training Route L's file further (option C) is out** unless fcpa6 wins less from M than from M's half-way file by 2 errors. An error is
  about 1, so that means at least 2 less for a doubling. Option C is 1.4 doublings, and has to bring +8 down to about 5 to pass the exam safely.
  **Since 08:33 UTC it is out whatever question 8 says:** four trainings in #297 answered it already. Question 8 is still played, and only reported.
- **The discounts end at 27%, unless the lab says that 8% is ahead by 1 error or more.** Each long file plays each short one, one among five of
  the other, both ways, half the difference, 2 million deals. What counts is the average of the four pairs.
  The error is the larger of two: the cards', and the trainings' (from how far the four pairs lie apart).
  **Changed on 24 December, 09:00 UTC, before any of these matches was played** (the last file was still training). Until then the rule was "8%, unless 27% is ahead by
  2.5 errors". The reason: at 200 card groups, 27% instead of 7% gave +0.27 ± 0.06 against a stranger and +0.48 ± 0.02 head to head, and neither attacker saw a price (fcpa6 -0.87 ± 1.16,
  wide-T +5.1 ± 6.2; `RESULTS.md` in #345). It costs nothing at run time. The limits: that was the other trainer, one training of each, and its errors cover the cards only.
- **Added after the reviewer's re-check, 24 December, 10:00 UTC, before any result was opened.** On a made-up night with no gain anywhere, every line above said
  "nothing to stop for". So there are more, and each has a test (`tools/big_tree/tests/test_free_check.py`):
  1. **Stop** if this tree isn't ahead of today's by 2 errors, over the ten tables and also over the exam's three weak kinds. That gain is all that can get the file adopted.
  2. **Ask the owner** if the chance of adoption is under 0.5 in case 1 or 2 of `../chances.py`, with what is measured here in place of the lab's guesses: how far this tree is
     behind Route L's among strangers, how much less fcpa6 wins from it, and how far it is behind over the ten tables. That last one is scaled to full size: limps gave 3.33 there.
  3. **The 10% config** if the file with the longer discounts (LONG) loses 2 errors more to fcpa6 than MWI, or is over 0.3 behind MWI among strangers. So LONG also sits
     among Sb and Mb, and fcpa6 attacks it on question 7's deals.
  4. **Ask the owner** if this tree is behind today's by 3 errors and by more than 2 against any of question 2's four opponents.
  5. **A missing result is never a pass.** `read.py` then says "not complete, so no launch", and nothing else. The same if a step wrote `failed.txt`.
  6. **Ask the owner from 0.1 behind today's early file** among strangers, not from 0.3: the full run has only 0.7 of that comparison's training.
  7. **Ask the owner** if the searcher makes an illegal move or never searches. It has its own line now.
- One training of each: a gap of 1 to 4 at a single table can be training luck (`../../tree_choice/PLAN.md`).

## Results (24 December 2026, 11:41 UTC)

**The answer, by the rules above: stop. Nothing is trained.** Every step finished, and no file made an illegal move. `results/reading.txt` has what `read.py` printed.

| Question | What came out | The rule |
| --- | --- | --- |
| 1. The weak tables, against today's tree after the same time | **2.44 ± 0.13 behind** over the ten, 1.69 ± 0.22 behind at the exam's three kinds. Behind by 3 errors at `stations` (-11.3), `maniacs` (-5.1), `amateur` (-5.0), `lags` (-2.8), `tags` (-0.8). Ahead only at `fish247` (+0.8 ± 0.4) | **Stop, by two rules** |
| 2. Bets off the menu | 29.6 ± 1.0 behind against five bots that always raise the pot (it wins 237 there, today's tree 266), 19.7 ± 0.7 ahead against minimum raises. Resized bets: 1.6 to 1.8 behind | **Ask the owner** |
| 3. Off the tree | 0.03% to 1.1% of its decisions, less than today's tree everywhere but against minimum raises (87% and 86%) | Nothing |
| 4. Search on it | 170 searched decisions, no illegal move, no fallback | Nothing |
| 5. Strong strangers | **2.29 ± 0.16 ahead** of today's early file (as much training a situation), 1.97 ± 0.15 behind the file of the same time | Nothing |
| 6. The discounts' end | 27% is 1.04 ± 0.15 ahead of 8%, all four pairs. Beside others: +0.77 ± 0.16 among strangers, and fcpa6 wins no more (+0.60 ± 1.07) | 27% stays |
| 7. The two extra raises, against Route L's tree | fcpa6 wins **6.75 ± 1.10 less**, as in the audit's lab (6.4 ± 1.1). Among strangers level (+0.28 ± 0.16). At the ten tables 0.65 ± 0.14 behind | Nothing |
| 8. Twice the training, and fcpa6 | It wins 3.63 ± 0.92 less from this tree, 1.89 ± 0.91 less from Route L's | Reported only |

### How far this answer can be trusted

**The lab also gets a known answer wrong.** We know what limps give at full size, on the same seven old tables. Route L's tree against today's:

| | mixed | stations | nits | tags | lags | maniacs | fish247 | All seven | The exam's three kinds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Full size (L4096 minus R4, `../../exam/first/`) | +5.1 | +4.9 | +4.1 | +2.9 | +2.2 | +2.1 | +7.8 | **+4.2** | **+3.33 ± 0.15** |
| This lab (M minus S) | +0.3 | -10.8 | +2.1 | +0.7 | -2.0 | -6.3 | -2.7 | **-2.7** | **+0.25 ± 0.23** |

So "no gain at the weak tables" isn't shown to be true at full size. The lab couldn't see a gain that we know is there.

**The reason is known, and I missed it when I fixed the lengths: the check was too short.** #297 trained today's tree and Route L's four times each, with today's trainer and 10 card
groups. Limps gave +0.47 ± 0.36 at 64 million iterations and **+2.03 ± 0.25 at 256 million** (a preliminary reading, against one fixed file). This check stopped at 83 million. And the rule compared
files of the same time, so today's tree had 4.5 times the training a situation. Rounds of training for each situation (iterations over stored numbers):

| | Today's tree | Route L's | This tree | This tree's share of today's |
| --- | --- | --- | --- | --- |
| This lab | 0.73 | 0.18 | 0.16 | 0.22 |
| Full size | 1.59 (R4) | 0.55 (L4096) | 0.99 (the planned run) | 0.62 |

The lab gave this tree a sixth of the planned training. The weak tables feel that: at `stations`, four times the training alone gave +11.85 ± 0.98 at full size, on one and the
same tree (R4 minus R+). So the stop says "not shown here", not "shown to be bad". One figure has no such excuse yet: nobody has played the five bots that always raise the pot at full size.

**It doesn't change the answer.** The rules were written first, and they say stop. A better check has its own rules, written before it runs (`AT_256M.md`).

### One look afterwards (it changes no rule and no answer)

Written at 11:45 UTC, before it was opened. `after.sh` plays the same ten tables on the same cards with every file the lab has: the early files and the second trainings too ($0). Two questions:
does this tree beat today's early file, which has about as much training a situation? And how much does each tree gain from more training?

Read at 12:12 UTC (`results/after.txt` has every table). The question was chosen because of the result above, so it explains, it doesn't decide:

| | The ten tables | The exam's three kinds |
| --- | --- | --- |
| **This tree against today's early file** (as much training a situation) | **+6.69 ± 0.14**, ahead at all ten | +4.01 ± 0.24 |
| This tree against today's file of the same time (what the rule asked) | -2.44 ± 0.13 | -1.69 ± 0.22 |
| Today's tree, four times the training | +9.13 ± 0.12 | +5.70 ± 0.19 |
| This tree, twice the training | +5.38 ± 0.11 | +3.74 ± 0.18 |
| This tree, a second training (MWI2; LONG2 against LONG) | -0.09 ± 0.14; -0.19 ± 0.13 | -0.39 ± 0.22; -0.17 ± 0.22 |
| Discounts to 27%, not 8% (LONG; LONG2 against MWI2) | +1.07 ± 0.14; +0.97 ± 0.14 | +1.10 ± 0.22; +1.32 ± 0.22 |
| This tree with the plan's own discounts (LONG) against today's of the same time | -1.37 ± 0.13 | -0.59 ± 0.22 |

- **The amount of training decides the sign.** The paid run lies between the first two rows: this tree would get 0.62 of R4's training a situation, against 0.9 and 0.22 there. Where in between, this lab can't say.
- **The stop isn't one training's luck.** Second trainings agree within 0.2 over the ten. With the plan's own discounts the same rules would have stopped it too.
- The longer discounts also help at the weak tables, in both pairs. Nothing had measured that before.

### Measured before

**Speed.** Today's trainer, 20 card groups, 4 threads, 6 minutes each, twice, in turn. After the first two minutes today's tree made
50,600 iterations a second and `six-mwi` 35,800: **0.71**, the same as with the new trainer. An iteration visits 1.27 times as many decision
points. With 200 groups it can't be measured here: today's trainer touches the whole memory within seconds, and this machine has 16 GB.

**Option C's checkpoint.** Route L's program trained its tree at 10 card groups to 400,000 iterations and saved. Today's program went on to
800,000. Its checkpoint is the same, byte for byte (sha256 e51fefbd...), as that of Route L's program going there without a stop. One thread,
seed 1,317,223, nothing read for strength (`option_c.sh`).

## Files

`run.sh` runs everything after the trainings, `after.sh` and `after.py` the look afterwards, `read.py` applies the rules to the results in a folder, `results/` holds them, `train.sh` makes the files, `option_c.sh` is the checkpoint test. `AT_256M.md` is the check again with #302's longer files, with its own `at_256m.sh` and `at_256m.py`. The
seats are played by `engine/crates/exam/examples/free_check.rs`.
