# The three councils' code in one, and what it was checked against

**Begun on 25 December 2026, 17:06 UTC. Part of the proof still runs: the lines below say which.** The branch `claude/exam-four-1` holds main (#403) and the engine of `claude/outside-base-1` (`debts=on`), `claude/people-kind-1` (the fifth kind, P) and `claude/better-reading-1` (`shy=`). Every new word is off unless it is named.

| Checked | Against | What came out |
| --- | --- | --- |
| V0, V1 and V1b without any new word | Main's own program | The same to the last byte, at the four weak kinds |
| `debts=on`, with V1b's rule and with V0's | The program of `claude/outside-base-1` | The same to the last byte, at five kinds of table |
| `kinds=GTDRP`, also with `pull=` | The program of `claude/people-kind-1`, with main's later weighing of V1b's bluffs put into it (below) | The same to the last byte, at five kinds of table |
| `shy=`, and `between=` with `keep=` | The program of `claude/better-reading-1`, with the same 11 lines put into it | The same to the last byte, at five kinds of table |
| All words in one council: `agree=off&bluffs=agree&debts=on&shy=...&kinds=GTDRP` | Itself, with 4 and with 3 threads | The same twice, no illegal move, and another council than V1b at every kind |
| V0 in the exam's own program, 14 tables, 448 sessions of 300 hands | The small whole run of the fourth exam, played by main's code (`../../exam/fourth/same_councils.py`) | The same to the last digit at all 14 tables |
| V1b in the exam's own program, 7 tables, 224 sessions | Main's exam program | **Still running** |
| All words in the exam's own program, asked for by name | Itself, with 4 and with 3 threads | **Still running** |
| Notes on paper: is the council that the fakers' programs rebuild the one at the table, with every new word? | The council at the table (`--example paper`) | Yes, at each of 766 moves: `debts=on`, `credit=5`, P, and all words at once, against formula players and somebody who acts weak |
| Every engine test | | Those of `council`, `folk`, `folknet`, `exam` and `gut` pass. The others still run |

Each of the first five lines: 4 sessions of 150 hands a kind and council, practice cards that never count, a small lab file. "To the last byte" means every session's chips and prices and every move that isn't the file's.

**What the joined code changes beside the new words:**

- An agent's name may now ask for `debts=` and `shy=` (`WEIGHED` in `engine/crates/council/src/agent.rs`), as it could for `agree=`, `bluffs=`, `folds=`, `calls=` and `weak=`. Both are off unless they are named.
- `claude/better-reading-1` also brought the trainer's code for players with a wrong goal (kind W). A council has them only with `kinds=...W` and `wrong=DIR`, and nobody plans that.
- A guard fell: "`pull=` can't correct single people". `claude/people-kind-1` built exactly that, so the guard was wrong here.
- The council's programs take the seeds of the second rented job (`council-2`, 1,318,621 to 1,318,640).

## Found on the way: two of the branches play an older V1b

**`claude/people-kind-1` and `claude/better-reading-1` still weigh V1b's bluffs the first way. Main weighs them the second way since #395.** The change is commit `5903579d0` (13:12 UTC, 11 lines of `engine/crates/council/src/fixed.rs`): a bluff of `bluffs=agree` is weighed by the kind that sees the least, no longer by the average. Both branches took V1b in before that (12:39 and 12:46), and never got the change.

| What | Is it touched? |
| --- | --- |
| Today's council (V0), and `bluffs=off` | No. They play the same hands in all four codes |
| V1b in the tables and strikes of those two branches | Yes. In 4 sessions of 150 hands at formula players it already played some hands otherwise (chips of 0 to 2 sessions of 4) |
| The STOP of `shy=` (7.5 ± 2.8 behind V1b at formula) | Both sides had the first weighing, so it is a fair comparison of `shy=`, but not with the V1b on main |
| **The test of the fifth kind that runs now (X1 against V1b)** | The same: both sides have the first weighing. **X1's strikes and its price (0.16) aren't those of V1b with P on this code.** Whoever prices V1b with P for the rented job has to play its strikes on this code |
| V1b's own test, the kit council_1, the fourth exam's kit | No. They have the second weighing |
