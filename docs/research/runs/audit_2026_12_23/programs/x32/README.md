# X32: does search beat strong strangers?

Written down before the start, 23 December 2026. $0, seven free machines, lab files.

- **Question.** The paid test of 23 December put search at one seat among five copies of its own base file (+8.0 ± 2.0).
  Does the gain survive when the five others sort their cards differently?
- **Player.** `S_off` (search in two-player pots only) on a lab file with 10 card groups, against the same file without
  search in the same seat, on the same deals. Tables with 200 groups for search don't fit a free machine.
- **Opponents.** Strangers: five files with all 200 card groups, or with 10 other groups. Control: five copies of the base.
- **Size.** About 3 hours a machine, 500 deals a run. Seeds 3,200,000 to 3,269,999, ten thousand a machine.
- **Reading.** The plain figure (all-in equity) decides. AIVAT is shown beside it and decides nothing.
  - "It carries over": the strangers' pooled gain is at least 2 standard errors above 0.
  - "Mostly knowledge of its own file": it's under 2 standard errors, and at least 2 joint standard errors below the gain among copies.
  - Anything else: "not settled".
- **What it can't show.** A base with 10 groups leaves more to repair than a full-size file. So a gain here is an upper hint
  for full size, and the paid exam has to confirm it.

`x32.sh` runs one machine's share, `x32_read.py pool FILE...` pools the lines.

## The result (23 December 2026, evening): it carries over

`python3 final.py lines/*.jsonl` prints it. 98 pairs of runs, 49,000 deals, no illegal move, no failed search. bb/100,
one standard error after the ±.

| Search minus the plain file, same seat, same deals | Deals | Plain, decides | AIVAT, shown beside it |
| --- | --- | --- | --- |
| **Among five strangers, all together** | 34,000 | **+4.33 ± 1.69** (z +2.6) | +4.23 ± 1.18 |
| Five files with all 200 card groups (`K-3600`) | 15,000 | +7.28 ± 2.60 | +5.00 ± 1.84 |
| Five files with 10 other groups, `Sb` | 6,000 | +7.58 ± 3.97 | +3.51 ± 2.72 |
| The same, `Sb3` | 6,000 | -0.02 ± 4.15 | +2.14 ± 2.68 |
| The same, `Sb4` | 7,000 | -1.06 ± 3.49 | +5.01 ± 2.53 |
| **Among five copies of its own file** | 15,000 | **+5.57 ± 2.55** | +6.79 ± 1.80 |

- **By the rule above it carries over:** the strangers' gain is 2.6 standard errors above 0, and the bar was 2.
- The gain among copies is only +1.2 ± 3.1 larger, so nothing here says that it's mostly knowledge of its own file. The
  quick thinking step, in the same kind of test, fell from +33 to -6.
- **How sure.** It's a yes, not a strong one. The project's bar for adopting anything is 2.5 standard errors, twice.
  The four kinds of stranger read from -1 to +8, which luck alone explains (chance 14%). With the pairs of runs as the
  unit, the error is ± 1.9 and z is +2.3.
- **It says nothing about full size.** The base has 10 card groups, so search had more to repair than it will on a
  full-size file. The two attackers haven't tried search either.
- **What it decides:** phase 6 of the plan, search on the new base file, stays on.

| File in `lines/` | Base | Seeds |
| --- | --- | --- |
| `K-3600-a`, `K-3600-b` | S-2400 | 3,200,000 to 3,200,011 and 3,210,000 to 3,210,017 |
| `Sb` | S-3600 | 3,220,000 to 3,220,011 |
| `Sb3` | S-3600 | 3,230,000 to 3,230,011 |
| `Sb4` | S_4 | 3,240,000 to 3,240,013 |
| `copies-S-2400`, `copies-S_3` | S-2400, S_3 | 3,250,000 to 3,250,013 and 3,260,000 to 3,260,015 |
