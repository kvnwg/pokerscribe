# A0's pending repeat: Mark 3's 2,048M file against R+ (pre-registration, 22 Dec 2026)

Approved by Kevin on 22 Dec 2026, capped at **$2**. Written before any hand is played.

- **Objective.** A0 (17 Dec) left Mark 3's 2,048M file "a candidate pending a repeat": +1.73 ± 0.51
  bb/100 over R+ (Mark 3's 1,024M file), both exploiter conditions passed. The promotion rule asks
  for the strength result to repeat on fresh decks. This is that repeat, and nothing else.
- **Method.** A0's pipeline (`tools/s1b_bp2/job.py`, the frozen reader
  `read.py`'s figures; the rule is in `repeat.py`) with one condition, `d2r`: 2,048M against R+,
  `tools/compare.py`'s "replayed 6 times" figure, duplicate deals, at the seven tuning tables,
  150,000 hands a table, table i on seed 1,316,441 + i. The tables, the read, the shard settings and
  the machine are A0's. No held-out table.
- **Rule (`a0r`).** 2,048M becomes the base candidate if d2' >= 2.5 SE(d2'). Otherwise R+ stays the
  comparator. Read once, at the full number of hands: no early look, no extension.
- **Not repeated.** The two exploiter conditions were read once, in A0, and stand.
- **Pass probability** (the design lane's `FALLBACK.md`, section 2): about 0.9 at 120,000 hands if the
  true edge is around A0's figure, a little more at 150,000. That figure had to clear a bar to get here, so it probably flatters the file
  and the real chance is somewhat lower.
- **What a pass does not mean.** It makes a base candidate, not a new agent: search on it needs its
  own leaf tables (a separate run and cap), and S1b's gate judges the agent. It is no claim over the
  4,096M file, which measured stronger at the tables (+0.92 ± 0.46) and failed wide-T.
- **Cost.** A0 took 18 minutes and about $0.45 for 2,460 shards. This is 1,750 shards of one kind
  and the same boot and builds: $0.35 to $0.70 expected.
- **Coverage (safeguard 3).** The seven tuning tables only. Nothing here tests an exploiter or a
  held-out table.
- **Trade-offs (safeguard 1).** None that saves money at a cost to play.
- **Dry run.** The pipeline is A0's, validated; the new rule has its own tests, one of them the whole
  job end to end with stand-in programs (`tools/s1b_bp2/tests`).
- **Amendment 1 (22 Dec 2026, before launch, no hand played).** 150,000 hands a table instead of
  120,000: Kevin's new size for formal strength tests, adopted the same day (`CLAUDE.md`, ground
  rules). The rule, seeds, machine and cap are unchanged.
