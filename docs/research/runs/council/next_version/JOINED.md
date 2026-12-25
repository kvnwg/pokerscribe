# The three councils' code in one, and what it was checked against

**Answer (25 December 2026, 17:06 to 19:23 UTC): yes, it is one code now, and no old council plays another hand in it.** The branch `claude/exam-four-1` holds main (#404) and the engine of `claude/outside-base-1` (`debts=on`), `claude/people-kind-1` (the fifth kind, P) and `claude/better-reading-1` (`shy=`). Every new word is off unless it is named.

| Checked | Against | What came out |
| --- | --- | --- |
| V0, V1 and V1b without any new word | Main's own program | The same to the last byte, at the four weak kinds |
| `debts=on`, with V1b's rule and with V0's | The program of `claude/outside-base-1` | The same to the last byte, at five kinds of table |
| `kinds=GTDRP`, also with `pull=` | The program of `claude/people-kind-1`, with main's later weighing of V1b's bluffs put into it (below) | The same to the last byte, at five kinds of table |
| `shy=`, and `between=` with `keep=` | The program of `claude/better-reading-1`, with the same 11 lines put into it | The same to the last byte, at five kinds of table |
| All words in one council: `agree=off&bluffs=agree&debts=on&shy=...&kinds=GTDRP` | Itself, with 4 and with 3 threads | The same twice, no illegal move, and another council than V1b at every kind |
| V0 in the exam's own program, 14 tables, 448 sessions of 300 hands | The small whole run of the fourth exam, played by main's code (`../../exam/fourth/same_councils.py`) | The same to the last digit at all 14 tables |
| V1b in the exam's own program, 7 tables, 224 sessions of 300 hands | Main's exam program | The same to the last digit at all 7 tables |
| All words in the exam's own program, asked for by name, at the same 7 tables | Itself, with 4 and with 3 threads | The same twice, no illegal move. Other chips than V1b in 169 of the 224 sessions |
| Notes on paper: is the council that the fakers' programs rebuild the one at the table, with every new word? | The council at the table (`--example paper`) | Yes, at each of 766 moves: `debts=on`, `credit=5`, P, and all words at once, against formula players and somebody who acts weak. Again at a price of 0.03, where notes matter more: yes at each of 350 moves, and a council that knew nobody would differ in 34 |
| V0 and V1b once more, after main's outside bot changes (#403) came in: the exam's own program, 7 tables, 8 sessions each | Main's exam program | The same to the last digit at all 7 tables |
| V0, V1b and V2 at the folk and at formula, 240 sessions, played by another session | The code of `claude/outside-base-1`, where V2 was tested (`../planner/V2_TEST.md` there, dd9ace93b) | The same to the last byte |
| The engine's tests before #404 | | 165 of 226 test programs passed and none failed. I stopped the rest, because main had moved |
| **With #404 in it:** the tests of the trainer, `cfr`, the council and the exam | | **All 83 test programs pass** (19:43 UTC). The other crates' run in the pull request's checks |
| **With #404 in it:** V0 and V1b in the exam's own program, 7 tables, 8 sessions each | Main's exam program from before all of it | **Still running at 19:49 UTC.** The same to the last digit at the first 4 of 7 tables |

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
| The test of the fifth kind (X1 against V1b: +1.8 ± 1.2, so a no) | The same: both sides have the first weighing. Its strikes and its price (0.16) aren't those of V1b with P on this code. Nobody plans to use them |
| V1b's own test, the kit council_1, the fourth exam's kit | No. They have the second weighing |

## What may go to main now, and what has to wait

**All of the branch may go to main now.** Nothing in it launches by itself, and no bot of ours plays another hand because of it.

| What is in the branch | To main now? | Why |
| --- | --- | --- |
| The engine: `debts=`, `shy=`, `credit=` in a name, the fifth kind P, kind W's trainer code | Yes | Every word is off unless it is named, and the old councils are proved the same (above) |
| The kit council-2, with the river's truth test as its last steps | Yes, as a base for council-3 | **It isn't bought** (the manager, 18:59 UTC): in the exam's own seating V2 is 4.4 ± 1.3 behind today's council at the amateurs, so the exam would refuse it. Its page refuses the launch |
| The fourth exam's kit: a page for a third form, the new mark `37a69baa593ba117` | Yes, **and together with the engine.** With one and not the other, step 2 of its launch refuses | Its page says `council`: "no", so nothing can be launched |
| The plan of council-3, the council with two files (`council_3/`) | Yes | A plan and a page that refuses |

**What waits, and isn't in the way of a merge:**

1. **The two files' code** (`second=`, `second-pays=`, `moves=`). It changes the council's code, so the mark changes, and the proof has to be played again (about 40 minutes on 4 cores).
2. **The exam's settings page.** It is filled in from the rented job's results.

## Main's #404 is in (19:46 UTC)

It brings the trainer's practice with weak players and two kits for full-size training. It clashed with this branch in six files.

| File | How it was solved |
| --- | --- |
| `seeds.json` | Both sides' entries stand |
| `cfr/src/hands.rs`, `blueprint/src/spec.rs` | Main's trainer as it is. Our `goal` (the switch that trained the fifth kind) stays beside it, off unless it is named. **Together with trembling hands or weak seats it is refused,** because nobody has tried that |
| `blueprint/tests/every_hand.rs`, the trainer's README, `Cargo.lock` | Both sides' |

Two things beyond the clashes: main's practice table knows the four kinds G, T, D and R, as before, and refuses the fifth kind P and W by name, because it never had them. And the mark of the council's code is new: **`37a69baa593ba117`**. Three more changes to these folders are on their way (#406, the second file's kit, perhaps the switch of two files). **After them comes one last proof and one last mark,** just before council-3 or the exam.
