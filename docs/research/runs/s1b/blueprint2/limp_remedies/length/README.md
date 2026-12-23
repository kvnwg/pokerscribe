# Limped pots: training length (item 1 of the limp review)

Status, 23 Dec 2026: running, $0, no result yet. The question, readings and fixed reading rules are
in `../PREREG_LENGTH.md`; draft PR #297. This file gets the results when the readings are in.

## Gaps in the run (seed 1 and 2 container)

No reading was opened twice or chosen after the fact. Each restart continues from the last
checkpoint on disk, and a reading that was cut off is run again with the same registered seed.

| Gap (UTC) | Cause | Lost |
|---|---|---|
| 20 Dec 07:27 to 22 Dec 18:05 | The weekly Claude usage limit stopped every session, and the container went with it | L2_1's training after its 07:27:37 checkpoint (at most 15 minutes) |
| 22 Dec 18:05 to 23 Dec 00:01 | My mistake: the ladder was restarted, but the turn ended with only a scheduled wake and no open background wait, so the container was suspended within about 15 minutes | About 6 hours of wall time; one table of S_1 against R at 256M was started and cut off, unread |
| 23 Dec 01:19 to 01:21 | The wait ended early (the restarted ladder logs finished rungs as done again and the wait took that for the new rung), so the container was suspended | About 1 minute of L2_1's training |

From 23 Dec 01:21 two overlapping background waits stay open for as long as the ladder runs.
