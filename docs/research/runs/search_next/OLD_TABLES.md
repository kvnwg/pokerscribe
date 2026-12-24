# May search use leaf tables made from an older file? (a question added on 24 December)

Written on 24 December 2026, before the match. $0, this one free machine, lab files only. Nothing here adopts a version.

## The question

On the flop, search in pots of two stops at the turn card and looks the rest up in **leaf tables**. They are built from the strategy file,
and the searcher refuses tables from any other file. The manager asks this because the base file is R4 now (its news of 24 December). R4 has
no leaf tables: building them costs up to $10 and half a day. R+ has some: the same tree, the same card tables, a quarter of the training.

## The files

- One lab training of `six-mwi`, saved at 6 million iterations (**old**) and going on to 24 million (**new**). A quarter, as R+ is to R4.
- Leaf tables of each, built the same way.
- `leaf-of=FILE` in a searcher's name lets it use the tables of FILE. It is off by default, and refused unless both files have the same
  tree and card tables.

## The match

| Name | Who takes the seat |
| --- | --- |
| `file` | the new file, no search |
| `own` | search in pots of two on the new file, with its own leaf tables |
| `old` | the same searcher, with the old file's leaf tables |

Both searchers have 20% blind guess, as in `MATCH.md`, and leave pots of three or more to the file. Same seat, same cards, same players, at the
five tables of `MATCH.md`, each table counting the same. All-in equity counts.

## The rule

- The figure is `old` minus `own`, over all five tables together, in bb/100.
- **The old tables will do** if the figure is above -1 **and** its lower 95% bound (1.96 standard errors down) is above -2.
- **They won't do** if the figure is below -1 and its upper 95% bound is below 0.
- **Anything else: not settled.** The page then says what the match could have seen, and stops.
- Read once, when the sessions below are done.

SIZE2
