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

## Results

**Speed (done).** Today's trainer, 20 card groups, 4 threads, 6 minutes each, twice, in turn. After the first two minutes today's tree made
50,600 iterations a second and `six-mwi` 35,800: **0.71**, the same as with the new trainer. An iteration visits 1.27 times as many decision
points. With 200 groups it can't be measured here: today's trainer touches the whole memory within seconds, and this machine has 16 GB.

**Option C's checkpoint (done).** Route L's program trained its tree at 10 card groups to 400,000 iterations and saved. Today's program went on to
800,000. Its checkpoint is the same, byte for byte (sha256 e51fefbd...), as that of Route L's program going there without a stop. One thread,
seed 1,317,223, nothing read for strength (`option_c.sh`).

**The rest** isn't in yet. `run.sh` makes it.

## Files

`run.sh` runs everything after the trainings, `read.py` applies the rules to its results, `train.sh` makes the files, `option_c.sh` is the checkpoint test. The
seats are played by `engine/crates/exam/examples/free_check.rs`.
