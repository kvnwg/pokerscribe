# What would the exam see of the better council? ($0)

The question and the plan below were written on 25 December 2026, 16:32 UTC, before the first counted hand. It adopts nothing, and it doesn't choose the form of the next version either.

**Changed at 16:36 UTC, still before the first counted hand:** the correction for huge bets was stopped by its own rule at 16:28 UTC (`../big_bets/README.md`: 7.5 ± 2.8 behind at formula), so its form left this plan. The fifth kind of model, P, took its place. The code and the cards changed with it.

**Changed at 17:20 UTC and started again, no figure of the first start was read.** The code of the first start weighed V1b's bluffs by the average of the kinds; the version on main weighs them by the kind that sees the least (`JOINED.md` on `claude/exam-four-1`, commit `5903579d0`). It had played 80, 36 and 36 sessions. They only serve as a check: V0 and the plain file have to come out the same to the last digit. The new start plays the joined code and the version that would be bought:

| Then | Now |
| --- | --- |
| Code of `claude/people-kind-1` | `claude/exam-four-1` at `0bd399771`: main, `debts=on`, P |
| V0, V1b at 0.15, V1b at 0.20, V1b at 0.20 with P | **V0 and V1b at 0.20 first. Then V2,** V1b with the account that `ACCOUNT.md`'s rule chooses, **and V2 with P,** if P passes its own test |
| Read at about 18:30 UTC | V0, V1b and V2 read together once, when V2 has played, about 19:30 UTC. V2 with P later, on the same cards, once |

**Three machines (17:25 UTC, nothing read yet).** Two helpers of the next tree are free early. Each plays ten more rounds of 44 sessions on the same players and fresh sessions of the same cards: machine 2 rounds 10 to 19, machine 4 rounds 20 to 29. Every machine has a lab file of its own: this one K-3600 (the tree before today's, 200 card groups), the other two their `mwi` file (`big-tree`'s tree, 60 card groups, 40 minutes of training). Every difference is taken on one file and then pooled, by session. In all 600 sessions at the amateurs and 360 at each of the others, so the errors shrink to about 1.5 and 1.9. They are read together once. **What isn't there by 20:30 UTC isn't waited for,** and the page says so.

Players, cards and the use of the answer stay as below. What 0.20 costs against 0.15 is no longer asked: 0.15 isn't an option any more.

## The plan

**Why.** The first look (`EXAM_KINDS.md`) said that the exam might refuse the next council because of the amateurs. V1b, the form with the agreed bluffs, repaired that (`AGREED_BLUFFS.md`: +4.0 ± 2.8 there), but at a price of 0.15. Since then two things have changed, and both change what the exam sees:

- **The price goes up.** Against somebody who plans a whole session around our council, 0.15 isn't shown to be safe. It holds at 0.20 with the account as it is, or at 0.16 to 0.19 with a fairer one (`../planner/ACCOUNT.md` on `claude/outside-base-1`). A higher price means fewer hands with the council open.
- **A fifth kind of model may come in, P: single real people** (`../after_next/`, version X1, on `claude/people-kind-1`). It is tested there without the kinds that are related to the players. The exam seats all of them.

There is money for one more exam. So we want to know before it what it would see.

**The question.** At the exam's three weak kinds, with all four kinds of model at the table as the exam seats them: how much more than today's council do these forms win?

| | Words, all with `salt=1&home=seat&credit=7.5` |
| --- | --- |
| Today's council, V0 | `pays=0.06` |
| V1b at 0.15 | `pays=0.15&agree=off&bluffs=agree` |
| V1b at 0.20 | `pays=0.20&agree=off&bluffs=agree` |
| V1b at 0.20 with P | the same as V1b at 0.20, and `kinds=GTDRP` |

| | |
| --- | --- |
| Played | `council`'s program `room`, code of `claude/people-kind-1` at `d8ef6aa9`: every move that isn't the plain file's is played out 60 times against the very players at the table. All four and the plain file in the same seat, with the same players and cards |
| The file | The lab file of `EXAM_KINDS.md` and `AGREED_BLUFFS.md`: today's tree, 200 card groups (the audit's X25, seed 2) |
| Players | Seed 1,316,684 of the exam's tuning range, never used for weak players. The judging seeds stay shut |
| Cards | 1,318,511 (formula), 1,318,512 (amateur), 1,318,513 (learned): held for `../after_next/PLAN.md` and not used there. Practice on players 1,316,614 and cards 1,318,514 and 1,318,544, four sessions each, only for the time |
| Size | 440 sessions of 300 hands: 200 at the amateurs, who decide, and 120 at each of the others, in ten rounds. On 4 cores about 1 hour 50 minutes. In `AGREED_BLUFFS.md` one session's difference between V1b and today's council jumped by 35 to 37 bb/100, so I expect an error of 2.5 at the amateurs, 3.3 at the others, and less between two forms of V1b |
| Read | Once, when all have played, with `exam_kinds_2/read.py`, which refuses an unfinished folder. It was written at 17:01 UTC and tried on made-up rows, before any figure was seen. The run: `exam_kinds_2/run.sh` |

**What it is used for,** fixed now:

1. **The chance that the exam adopts each form,** from the figures by kind with their errors, worked out by the exam's own reader (`../../exam/fourth/chances.py by-kind`). Rule 4 of `PLAN.md` buys the exam only with a chance of one half or more. Until the rented job has played the same tables on the real file, this look stands for them.
2. **What 0.20 costs against 0.15** at these tables, and **what P brings or costs** where the players' relatives sit in the council already.
3. **It doesn't choose.** The account is chosen by `ACCOUNT.md`'s rule, P by `after_next/PLAN.md`'s. If P passes its own test and costs something here, the page says so, and the owner hears it before an exam.

**What it can't say.** The fairer account (`debts=on`) isn't in this code. Its price lies between the two that are played here. And a lab file is a weaker file than ours, so there is more to win with it.
