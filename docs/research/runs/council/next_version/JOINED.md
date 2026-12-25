# The three councils' code in one, and what it was checked against

**Begun on 25 December 2026, 17:06 UTC. The proof still runs; this page says what is already sure.** The branch `claude/exam-four-1` holds main (#400) and the engine of `claude/outside-base-1` (`debts=on`), `claude/people-kind-1` (the fifth kind, P) and `claude/better-reading-1` (`shy=`). Every new word is off unless it is named.

## Found on the way: two of the branches play an older V1b

**`claude/people-kind-1` and `claude/better-reading-1` still weigh V1b's bluffs the first way. Main weighs them the second way since #395.** The change is commit `5903579d0` (13:12 UTC, 11 lines of `engine/crates/council/src/fixed.rs`): a bluff of `bluffs=agree` is weighed by the kind that sees the least, no longer by the average. Both branches took V1b in before that (12:39 and 12:46), and never got the change.

| What | Is it touched? |
| --- | --- |
| Today's council (V0), and `bluffs=off` | No. They play the same hands in all four codes |
| V1b in the tables and strikes of those two branches | Yes. In 4 sessions of 150 hands at formula players it already played some hands otherwise (chips of 0 to 2 sessions of 4) |
| The STOP of `shy=` (7.5 ± 2.8 behind V1b at formula) | Both sides had the first weighing, so it is a fair comparison of `shy=`, but not with the V1b on main |
| **The test of the fifth kind that runs now (X1 against V1b)** | The same: both sides have the first weighing. **X1's strikes and its price (0.16) aren't those of V1b with P on this code.** Whoever prices V1b with P for the rented job has to play its strikes on this code |
| V1b's own test, the kit council_1, the fourth exam's kit | No. They have the second weighing |
