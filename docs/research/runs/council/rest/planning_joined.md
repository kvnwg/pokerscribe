# Planning ahead, joined with the lock: fresh eyes on commit 08c0c2532

**Status, 30 December 2026, 18:08 UTC: SOUND. The engine does what it says. One test is wrong and fails; its mend is one line.** The manager's order of 17:16 UTC, before tonight's exam. $0, lab file (`five` isn't on this machine).

**Like you're five:** our robot got a new trick, planning ahead, and a rule: only use it against players who are surely clumsy. I sat three robots behind one chair, one without the trick, one with it, one with the trick and the rule, and looked at every single move. The third always did what it should.

| Asked | Answer |
| --- | --- |
| (a) The clashes in playout.rs, deals.rs, fixed.rs, room.rs | **As I meant them.** I solved them once more by myself before looking at the commit. The engines agree in every line but for the order of two fields. What is left over is `trust=`, the sample for whoever strikes, and new seeds |
| (b) The same moves as my own build | **Yes, to the last digit** (chips, price, moves, bookings): the plain file, B, `ahead=12:2`, `plans=file` and both together. 2 sessions of 300 hands at the folk, 2 of 80 at `formula` |
| (c) `trust=` | **Holds in all 2,114 decisions** of 8 evenings (60 to 250 hands), at both doors, told and untold (below) |
| (d) The suites of the council and of lbr6 | **233 pass, 1 fails, 2 are ignored** as ever (they need a real file). The exam kit's test_fourth.py and test_told.py pass |

## The failing test (mended by the manager in 8a0fcecbb, 17:52 UTC)

`it_plans_only_against_those_whom_a_weak_kind_explains` (`engine/crates/council/tests/again.rs`) fails on 08c0c2532, so `rust.yml` would be red. **Why:** the council turns every hand so that the button sits in the first chair, and counts the notes by these chairs (`turned`; in real play `known_at` does the same). The test hands over its notes by the old chairs. So some of them lie at the wrong player, and a player still in has none. **The mend:** [again.patch](planning_joined/again.patch), `.map(|s| turned(&s))`. With it all 4 pass, the latecomers among them.

## `trust=`, move by move

Behind one chair sit B's form without the plans, with them, and with them behind `trust=`, all with the same notes. At each decision my program counts by itself, from the written notes, whether a weak kind explains everybody still in. If so, the third must move as the second, else as the first, or it stops ([trust_beside.rs](planning_joined/trust_beside.rs), [beside.sh](planning_joined/beside.sh), [beside.txt](planning_joined/beside.txt)). Tables: 2 to 4 weak players of the exam's three kinds, strong strangers, and at some of them a player who moves by the dice. `ahead=12:2` alone and with `plans=file`; lines 1:0.02, 3:0.05 and 10:0.3.

| Council | Everybody still in is | Decisions | The plans alone move otherwise than B in | Behind `trust=` in |
| --- | --- | ---: | ---: | ---: |
| open | explained | 245 | 56 | 56 |
| open | **partly explained** | 75 | 19 | **0** |
| open | not explained | 173 | 52 | **0** |
| shut | whatever | 1,621 | 0 | 0 |

- In two of the evenings the doors were told apart: at the told door alone 134 decisions, 23 of 23 plans used where all are explained and 0 of 11 where not; at both doors 75, 4 of 4 and 0 of 18.
- **No door and no account hangs on the plans:** the three were open at the same decisions, and the accounts were the same to the last bit after every hand.
- **Once somebody unexplained folds, planning starts in the middle of the hand.** That is what the word says ("everybody still in"). It can't go the other way within a hand, for the notes are those of its start.

**What this can't say:** whether 10:0.3 is a good line, and what a cheat who stays under it takes. Both are being played elsewhere. Played on the lab file, no evening on `five`.
