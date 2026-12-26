# Part 4: played (26 December 2026, 03:46 UTC)

**On this small lab file, search under the council shows no gain and no loss at the three weak tables: -0.5 ± 1.3 bb/100 over the three.** The rows are too short to say more: they leave room for about 3 bb/100 either way. By rule 6 of the page this row is reported and no bar hangs on it. It shows that the question "does search add something on top of the council?" can be asked this way.

`both` minus `council`, bb/100 with one standard error over 40 table numbers, 12,000 hands a table (seed 1,318,987, file B of this machine's own, seeds 1,318,997 to 1,318,999):

| Five of | By forks, all hands averaged (the figure) | Chips on the same hands |
| --- | --- | --- |
| `amateur` | -0.64 ± 2.10 | +7.45 ± 6.34 |
| `formula` | -1.73 ± 2.31 | +0.45 ± 4.39 |
| `learned` | +0.95 ± 2.04 | +0.14 ± 7.35 |

Each bot against the plain file B:

| Five of | Council: forks | Council: chips | Council with search: forks | Council with search: chips |
| --- | --- | --- | --- | --- |
| `amateur` | +12.29 ± 1.92 | +9.26 ± 3.67 | +11.65 ± 2.76 | +16.70 ± 7.34 |
| `formula` | +13.18 ± 1.66 | +12.73 ± 4.55 | +11.45 ± 2.75 | +13.18 ± 6.21 |
| `learned` | +7.94 ± 0.85 | +16.54 ± 3.96 | +8.89 ± 1.94 | +16.69 ± 7.26 |

- **The rows are whole:** 40 of 40 numbers each and `odd` is 0. I worked the forks' differences out a second time from the raw rows: the same.
- **Forks and chips agree by rule 2 (less than 3 errors apart) in all six.** The widest is the council at `learned`: 8.60 ± 3.57 apart, 2.4 errors.
- **Not shown here:** a full-size file, strong tables, or whether search on the river alone would do better. The file is a small one of 24 million rounds.

**How it ran.** Code of `b7cee68e8` on `claude/exam-thinker-1`. Other work ran on the machine beside it, which `helper.sh` asks not to do: from 01:29 to 01:42 UTC two builds and some tests took up to one of its four cores, and from then on a build, tests and a table of card groups ran at the lowest priority. No figure above can have changed, because the search in these rows runs a fixed number of rounds and has no clock. The seconds of thinking (0.8 to 0.85 a hand) and the core hours in `reading.txt` may be somewhat too high.
