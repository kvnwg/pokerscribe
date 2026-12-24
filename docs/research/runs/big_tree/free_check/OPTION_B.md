# The free check of option B: do smaller stored numbers cost anything?

Only for the new trainer (option B of `../PLAN.md`). Its numbers would come too close to the top at today's scale. The question and
the rules were written on 24 December 2026, before any result, and moved here unchanged. **Not run yet:** it waits until the new
trainer is repaired and wanted. `bash run.sh LAB K10 new` runs it after the questions of `README.md`, on files made by the new trainer.

## The question

**Do smaller stored numbers cost anything?** The same tree and as many hands at 25 units a big blind, and at 1.25. The second
is the harsh test: a card group has 20 times more hands here than at 200 groups, so 1.25 here rounds like 25 there. A second
training at 100 shows how far two files of one recipe lie apart. The owner's rule for how a strategy is stored (`CLAUDE.md`)
asks for the attackers too, so wide-T (12,000 deals) and BR6 (20 million iterations) play all four files. The tree is the same,
so BR6 can be compared here.


## The rules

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
| A scale of 50 | None | Nothing. The highest number would stand at 23 to 32% of the top |
| Start at 100, and halve every number once when the highest passes a quarter of the top | None | New code, and the scale saved with the checkpoint. The numbers are large by then, so rounding matters less |
| Let the few hottest numbers stop at the top (they do that today) | None | Nothing, but nobody has measured what it costs |
| A wider number for the hottest places only | 16 bytes for each of them. How many: unknown | New code in the trainer's innermost loop |
| 8 bytes instead of 4 for every regret | 33 GB more, 132 GB in all | c4a-highmem-64 ($2.25 an hour), about $4 more |
