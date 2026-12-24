# The free check of the bigger tree ($0, one free machine)

Safeguard 2 of `../PLAN.md`. The questions and the rules below were written on 24 December 2026, before any result.

**The files.** Today's tree (S) and `six-mwi` (MWI), 10 card groups, the new trainer, trained side by side for 80 minutes on
2 threads each. Seeds 1,317,201 and 1,317,202.

## The questions

1. **Does the bigger tree lose anywhere the exam will look?** Both files take one seat, on the same cards, at the seven old tuning
   tables and at the exam's three weak kinds (tuning seeds). 20,000 sessions of 300 hands a table.
2. **What do bets off its menu do to it?** The same two files against four kinds of opponents: five copies of each file whose
   bets are resized to 0.4 to 2.3 times what they meant, five bots that always raise the minimum, five that always raise the pot.
3. **How often can't its tree follow the hand?** The share of decisions off the tree, everywhere above.
4. **Can search stand on it?** Coarse search tables on the lab file, then the searcher in one seat. It has to run without one
   illegal move. How well it plays isn't read.
5. **Do smaller stored numbers cost anything?** The same tree and as many hands at 25 units a big blind, and at 1.25. The second
   is the harsh test: a card group has 20 times more hands here than at 200 groups, so 1.25 here rounds like 25 there. A second
   training at 100 shows how far two files of one recipe lie apart. The owner's rule for how a strategy is stored (`CLAUDE.md`)
   asks for the attackers too, so wide-T (12,000 deals) and BR6 (20 million iterations) play all four files. The tree is the same,
   so BR6 can be compared here.

Strangers, the ten other weaker tables and the attackers are measured already (`../../tree_choice/`) and aren't repeated.

## The rules

- **Stop and report** if MWI is behind S by 3 errors at any table, or if the average over the ten tables is behind by 2 errors, or if any
  file makes an illegal move, or if more than 5% of its decisions fall off the tree at a table of the exam's kinds.
- **The scale of 25 goes into the plan** if the file at 25 passes all four, each against the average of the two files at 100:
  - in a seat among copies (one among five of the other, both ways, half the difference), the lower 95% bound is above -0.5;
  - over the ten tables, the average's lower 95% bound is above -2;
  - wide-T doesn't win more by over 2 errors;
  - BR6 doesn't win more by over 2 errors.

  The error is the larger of two: the cards', and the trainings' (the gap between the two files at 100, times 0.87: that is what
  one gap says about one file against the average of two). Two trainings of one recipe have differed by 28 ± 11 at wide-T
  (`docs/research/EVALUATION.md`, section 1), so the cards' error alone would call luck a cost.
- **The file at 1.25 is the warning, not the gate.** If it fails where 25 passes, the plan says so in its trade-offs, with the size
  of the loss as the cost, and the owner sees it before launch.
- **If 25 fails**, one of these goes into the plan instead, after the same test:

| Instead | Memory at full size | What it needs |
| --- | --- | --- |
| A scale of 50 | None | Nothing. The highest number would stand at 26 to 29% of the top |
| Start at 100, and halve every number once when the highest passes a quarter of the top | None | New code, and the scale saved with the checkpoint. The numbers are large by then, so rounding matters less |
| Let the few hottest numbers stop at the top (they do that today) | None | Nothing, but nobody has measured what it costs |
| A wider number for the hottest places only | 16 bytes for each of them. How many: unknown | New code in the trainer's innermost loop |
| 8 bytes instead of 4 for every regret | 33 GB more, 132 GB in all | c4a-standard-64, about $1.40 more |

- One training of each: a gap of 1 to 4 at a single table can be training luck (`../../tree_choice/PLAN.md`).

## Results

Not in yet. `run.sh` makes them.

## Files

`run.sh` runs everything after the two trainings, `read.py` applies the rules to its results. The seats are played by `engine/crates/exam/examples/free_check.rs`.
