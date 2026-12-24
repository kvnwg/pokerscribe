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
   is the harsh test: a card group has 20 times more hands here than at 200 groups, so 1.25 here rounds like 25 there.

Strangers, the ten other weaker tables and the attackers are measured already (`../../tree_choice/`) and aren't repeated.

## The rules

- **Stop and report** if MWI is behind S by 3 errors at any table, or if the average over the ten tables is behind by 2 errors, or if any
  file makes an illegal move, or if more than 5% of its decisions fall off the tree at a table of the exam's kinds.
- **The scale of 25 goes into the plan** if the file at 1.25 passes both: against the file at 100 (one seat among five of the
  other, both ways, half the difference) its lower 95% bound is above -0.5, and over the ten tables the average's lower 95%
  bound is above -2. If it fails, the scale is 50, which leaves the highest number at 26 to 29% of the top, and the same test runs for it first
  (2.5 here).
- One training of each: a gap of 1 to 4 at a single table can be training luck (`../../tree_choice/PLAN.md`).

## Results

Not in yet. `run.sh` makes them.

## Files

`run.sh` runs everything after the two trainings. The seats are played by `engine/crates/exam/examples/free_check.rs`.
