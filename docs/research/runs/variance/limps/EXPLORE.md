# AIVAT for limp menus: the exploratory repeat (written 18 Dec 2026, after the verdict, before any of its hands)

Exploratory. Written after the validation was read (`README.md`); nothing here changes a verdict
of `PREREG.md`, and no arm can pass or fail on it.

## Why

Read once, arm S and arm M passed and arm E failed one rule (E-X2r, AIVAT minus main +1.16 ±
0.34 bb/100, z +3.39). Looking for the cause afterwards (`README.md`, "Looking for the cause"),
AIVAT minus main leaned positive in all three arms, the control too: pooled over the 12
agreement matches +0.29 ± 0.09 bb/100 (z +3.3), over all 18 matches +0.24 ± 0.08 (z +3.0).
That pooling was chosen after seeing the results, so it is a question, not a finding. This
repeat asks it on fresh seeds: does AIVAT minus main lean positive in these lab agreement
matches, in every arm?

## How

- The same lab files (`files.sha256`), the same binary and the same estimator (its two sha256s
  checked before the first hand, as in `run.sh`).
- 12 agreement matches, 4 a arm: one 16M file among five 4M files (lineup 1,0,0,0,0,0),
  six-max, 100bb, 1,000,000 deals, AIVAT on, shared randomness off, on, off, on. No rows are
  kept: the match report has AIVAT minus main and its SE.
- Played round by round (S, M, E, then S, M, E again), so a stop leaves the arms even.
- Seeds, registered in `docs/research/seeds.json` as `s0-1-aivat-limps-explore` before any
  is used: arm S 1,300,981 to 1,300,984, arm M 1,300,985 to 1,300,988, arm E 1,300,989 to
  1,300,992 (in each arm off, on, off, on). 1,300,993 to 1,300,996 held for a match that
  crashed (never one that finished).
- `bash explore.sh` with `LAB` set; reports in `explore/`; `python3 explore.py` reads them.

## The reading, fixed now

- The figure: AIVAT minus main pooled over the 12 matches (inverse variance), with its z; and
  per arm over its 4.
- Pooled z +2 or more: the lean repeats on fresh seeds. It is then taken as a real effect of
  AIVAT as frozen on these lab files (cause not known), found in the control as much as in
  the limp arms, and reported to Kevin as such.
- Pooled z below +2: no clear repeat; the first run's lean is then most likely chance plus
  E-X2r, and is reported that way.
- Either way the verdicts stand: S and M passed, E failed. The figure beside them is reported,
  with the first run's and the two together.
