# Mark 3's 4,096M file against R+ on fresh deals (pre-registration, 22 Dec 2026)

**Cap: $3 proposed, NOT APPROVED. Nothing launches until Kevin approves it and this line says so.**
Written before any hand is played.

- **Objective.** Is Mark 3's 4,096M file S1b's base candidate, in place of R+ (Mark 3's 1,024M file)?
- **Why test it again.** A0 (17 Dec) read it once: ahead at the tables twice (+2.65 ± 0.60, +2.46 ±
  0.64), fcpa6 passed, wide-T failed on its bound (+10.32 ± 6.59, bound 23.24 against 20). That
  reading's 95% interval runs from -2.6 to +23.2, so it was too small to say which side of the limit
  the file is on. It was not simply bad luck: a file exactly as hard to exploit as R+ fails wide-T
  at that size about 1 time in 7. Kevin set larger formal sizes on 22 Dec
  (`docs/research/runs/s1b/limp_review/lbr6_power/`).
- **What this doesn't change.** A0's result stands as a fail. Nothing from A0 is pooled with this
  run; it is read on its own deals only.
- **This is a second try, and it is the last.** A second try gives any file, a bad one too, a second
  chance to pass (a file exactly at wide-T's limit passes one reading 1 time in 40, two about 1 in
  20). The 2,048M file, from the same training run, failed its repeat the same day (+0.79 ± 0.33). So: one reading, no extension, and if any condition fails this file isn't tested again.
- **Method.** A0's pipeline (`tools/s1b_bp2/job.py`), read by the frozen reader (`read.py`, sha256
  `41387150...`) with its own rule `final`. No new rule and no change to a threshold. Both files'
  sha256s are checked before any hand.

| Condition | Size | Seeds | Passes if |
| --- | --- | --- | --- |
| y: 4,096M minus R+, seven tuning tables | 150,000 hands a table | 1,316,481 + i | y >= 2.5 SE |
| y': the repeat, fresh decks | 150,000 hands a table | 1,316,488 + i | y' >= 2.5 SE |
| De fcpa6: LBR6's win against 4,096M minus against R+ | 100,000 deals each | 1,316,495 | De + 1.96 SE < 10 |
| De wide-T, the same way | 22,000 deals each | 1,316,496 | De + 1.96 SE < 20 |

  All four must hold. Strength is `tools/compare.py`'s "replayed 6 times" figure on duplicate deals.
- **Pass probability: about 0.63**, nearly all of the doubt wide-T's (0.65: its SE falls
  from 6.59 to about 3.4, so De must come in under about +13.2). Strength 0.99 or more, fcpa6 0.98. These take A0's figures as they
  are; A0's strength figures had to clear a bar, so theirs may flatter.
- **What a pass means.** The base candidate for S1b, not a new agent. It would show the file is stronger
  at the tables and not worse than R+ by more than the limits. It would not show it is as hard to
  exploit as R+: if De comes in near A0's +10, the file passes and is probably somewhat easier
  to exploit. **Search on it needs its own leaf tables** (a separate run and cap): the ones in the bucket were built on R+. The searcher
  check goes ahead on R+ either way.
- **What a fail means.** R+ stays the comparator.
- **Coverage (safeguard 3).** Strength: the seven tuning tables only, all rule bots. 98% of the
  2,048M repeat's gain came from one of them (stations), so the per-table figures are reported
  beside the pooled one. The exploiters play R+'s own preflop, so they can't punish a preflop
  difference between the files. No held-out table, and nothing here meets a searcher or a person.
- **Trade-offs (safeguard 1).** None that saves money at a cost to play.
- **Free check (safeguard 2).** Nothing is trained; both files have met all these opponents (A0).
- **Cost.** 10.5 vCPU-hours at the measured rates (strength 5.0, wide-T 5.0, fcpa6 0.5), about 10
  minutes of 64 vCPUs, plus the boot and builds that took most of the repeat's 12 minutes: **$0.50 to
  $1.00 expected**. One c4a-highcpu-64 Spot machine, deleted at the end or at the cap.
- **Dry run.** The pipeline is A0's and the repeat's, validated twice this week. This config runs the
  whole job end to end with stand-in programs in `tools/s1b_bp2/tests`.
