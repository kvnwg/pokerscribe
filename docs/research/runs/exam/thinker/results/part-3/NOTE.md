# Part 3: running, about an hour late (26 December 2026, 01:35 UTC)

- **What happened:** the lab file B was trained by 00:25, but its last save needs 6.2 GB beside the one before it, and this machine had 3.6 GB free. The program waited an hour for room and stopped at 01:25. My mistake: I had started with 9 GB free instead of the 20 that were asked for.
- **What was done:** room was made and the same command started again at 01:26. It went on from the save of 00:18 (19.2 of 24 million rounds). B was ready at 01:34, with all its 24 million rounds.
- **What it means for the trial:** nothing was played before the stop, and no row has been read. The last 4.8 million rounds of B were trained a second time, which matters no more than any other training of the same recipe.
- **Now running:** B's leaf tables, then the stranger S (about 20 minutes), then the rows `lone` and `wide-t`. The raw rows and the reading come into this folder.
