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
