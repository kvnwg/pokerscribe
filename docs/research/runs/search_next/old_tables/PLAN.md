# May search use leaf tables made from an older file? (a question added on 24 December)

Written on 24 December 2026, before the match. $0, one free machine, lab files only. Nothing here adopts a version.

## The question

On the flop, search in pots of two stops at the turn card and looks the rest up in **leaf tables**. They are built from the strategy file,
and the searcher refuses tables from any other file. The base file is R4 since 24 December, and it has no leaf tables. Building them costs
up to $10 and half a day. R+ has some: the same tree, the same card tables, the same training at a quarter of its length.

## The files

- One lab training of **today's tree** (`six-lean`, R4's) with **today's trainer**, 10 card groups. The other lab files here have a bigger tree
  and the new trainer, so they wouldn't answer for R4.
- Saved at 51.2 million iterations (**old**) and at 204.8 million (**new**). R+ and R4 have 1,024 and 4,096 million with 200 card groups.
  With a twentieth of the groups, a twentieth of the iterations visits each spot as often. So the files are as far apart as R+ and R4 are.
- Leaf tables of each, built the same way.
- The stranger: the same tree and trainer on other card groups, 51.2 million iterations.
- `leaf-of=FILE` in a searcher's name lets it use the tables of FILE. It is off by default, and refused unless both files have the same
  tree and card tables.

## The match

| Name | Who takes the seat |
| --- | --- |
| `file` | the new file, no search |
| `own` | search in pots of two on the new file, with its own leaf tables |
| `old` | the same searcher, with the old file's leaf tables |

- Both searchers have 20% blind guess, as in `MATCH.md`, and leave pots of three or more to the file.
- Hands whose flop three or more see are played by the file for all three (`flops=two`). The leaf tables are used on a flop of two alone.
- Same seat, same cards, same players, at the five tables of `MATCH.md`, each table counting the same. All-in equity counts.

## The rule

- The figure is `old` minus `own`, over all five tables together, in bb/100.
- **The old tables will do** if the figure is above -1 **and** its lower 95% bound (1.96 standard errors down) is above -2.
- **They won't do** if the figure is below -1 and its upper 95% bound is below 0.
- **Anything else: not settled.** The page then says what the match could have seen, and stops.
- Read once, when the sessions below are done.

SIZE2

Seeds: training 1,317,333, the stranger 1,317,340 (both files are the river match's, `../river/run.sh`), leaf tables 1,317,334 and 1,317,335, the match on the exam's tuning seed 1,316,662. The pilot used 1,316,660.
Run it with `run.sh`, read it with `read.py`.
