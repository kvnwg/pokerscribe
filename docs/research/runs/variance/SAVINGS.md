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

Measured outside a deciding run (18 Dec 2026, `limps/README.md`, section 6): on the lab
blueprints (100,000 deals, 4 threads, the same match with AIVAT on and off), the match with AIVAT
took 7.2 to 9.3 times as long as without it, while it needed 0.46 to 0.50 of the
deals; there it cost 3.6 to 4.3 times the CPU of the plain figure for the same SE. The real
files were never timed with AIVAT off, so the first row here should include that timing pair.

Timed again on 18 Dec 2026 (`../speed/README.md`, section 1), lab blueprints retrained with
the same commands, the same lineup and seeds, 100,000 deals on 4 threads, each timing twice:

| Lab files | AIVAT off | AIVAT on | On over off | AIVAT SE over plain | Deals needed | CPU for the same SE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S (`six-lean`) | 3.34 s | 32.11 s | 9.6 | 0.685 | 0.469 | 4.5 |
| M (`limp: merged`) | 5.18 s | 36.62 s | 7.1 | 0.717 | 0.515 | 3.6 |

On these files AIVAT costs more CPU than the deals it saves; most of it is the estimator's
showdown tables (`../speed/README.md`, section 2). A change to the frozen `aivat.rs` that
leaves every figure the same to the bit would bring the last column to 2.6 (S) and 2.3 (M); it
is a proposal for Kevin, not made (`../speed/README.md`, section 5). The real files are still
untimed with AIVAT off; the timing check is sized there (section 6), about $1.
