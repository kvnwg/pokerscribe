# AIVAT savings, measured

Kevin's term of the AIVAT approval (2 Dec 2026, `ROADMAP.md`, S0.1): the savings are measured
on real runs, not taken from the drop in deals needed. One row per run that decides on AIVAT.

The expectation it checks: AIVAT needs 0.41 to 0.45 of the deals the plain figure needs for the
same SE (the variance validation's cloud part), so about 2.2 to 2.4 times fewer, less whatever
AIVAT's own compute costs a deal.

How each row is filled:

- **Deals** and **wall-clock, cost**: the run as played (machine-hours, dollars from the bill or
  `tools/cloud`'s ledger, boot included).
- **Speed on / off**: hands a second with AIVAT computed against the same match without it (a
  short timing on the same machine, same files).
- **Plain needed**: deals the plain figure would have needed for the run's AIVAT SE, (SE_plain /
  SE_AIVAT)^2 x deals, both SEs from the run itself.
- **Plain cost**: those deals at the measured cost a deal without AIVAT, plus the same boot.
- **Saved**: plain cost minus actual cost, in dollars and as a ratio.

| Date | Run | Deals | Wall-clock | Cost | Speed on / off | SE ratio | Plain needed | Plain cost | Saved |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| | (none yet) | | | | | | | | |
