# What would the exam see of the better council? ($0)

The question and the plan below were written on 25 December 2026, 16:32 UTC, before the first counted hand. It adopts nothing, and it doesn't choose the form of the next version either.

## The plan

**Why.** The first look (`EXAM_KINDS.md`) said that the exam might refuse the next council because of the amateurs. V1b, the form with the agreed bluffs, repaired that (`AGREED_BLUFFS.md`: +4.0 ± 2.8 there), but at a price of 0.15. Since then two things have changed, and both change what the exam sees:

- **The price goes up.** Against somebody who plans a whole session around our council, 0.15 isn't shown to be safe. It holds at 0.20 with the account as it is, or at 0.16 to 0.19 with a fairer one (`../planner/ACCOUNT.md` on `claude/outside-base-1`). A higher price means fewer hands with the council open.
- **The models learn how seldom real people call huge bets** (`shy=`, `../big_bets/` on `claude/better-reading-1`). The exam's players aren't real people. So a council that is right about people may win less from them.

There is money for one more exam. So we want to know before it what it would see.

**The question.** At the exam's three weak kinds, with all four kinds of model at the table as the exam seats them: how much more than today's council do these forms win?

| | Words, all with `salt=1&home=seat&credit=7.5` |
| --- | --- |
| Today's council, V0 | `pays=0.06` |
| V1b at 0.15 | `pays=0.15&agree=off&bluffs=agree` |
| V1b at 0.20 | `pays=0.20&agree=off&bluffs=agree` |
| V1b at 0.20, with the correction | the same as V1b at 0.20, and `shy=` with the 24 numbers of `../big_bets/learned.txt`, form "each" |

| | |
| --- | --- |
| Played | `council`'s program `room`, code of `claude/better-reading-1` at `b3e47054`: every move that isn't the plain file's is played out 60 times against the very players at the table. All four and the plain file in the same seat, with the same players and cards |
| The file | The lab file of `EXAM_KINDS.md` and `AGREED_BLUFFS.md`: today's tree, 200 card groups (the audit's X25, seed 2) |
| Players | Seed 1,316,684 of the exam's tuning range, never used for weak players. The judging seeds stay shut |
| Cards | 1,318,541 (formula), 1,318,542 (amateur), 1,318,543 (learned): held for `../big_bets/PLAN.md` and not used there. Practice on players 1,316,614 and cards 1,318,544, four sessions, only for the time |
| Size | 440 sessions of 300 hands: 200 at the amateurs, who decide, and 120 at each of the others, in ten rounds. On 4 cores about 1 hour 45 minutes. In `AGREED_BLUFFS.md` one session's difference between V1b and today's council jumped by 35 to 37 bb/100, so I expect an error of 2.5 at the amateurs, 3.3 at the others, and less between two forms of V1b |
| Read | Once, when all have played |

**What it is used for,** fixed now:

1. **The chance that the exam adopts each form,** from the figures by kind with their errors, worked out by the exam's own reader (`../../exam/fourth/chances.py by-kind`). Rule 4 of `PLAN.md` buys the exam only with a chance of one half or more. Until the rented job has played the same tables on the real file, this look stands for them.
2. **What 0.20 costs against 0.15** at these tables, and **what the correction costs or brings** at them.
3. **It doesn't choose.** The account is chosen by `ACCOUNT.md`'s rule, the correction by `big_bets/PLAN.md`'s. If the correction passes its own test and costs something here, the page says so, and the owner hears it before an exam.

**What it can't say.** The fairer account (`debts=on`) isn't in this code. Its price lies between the two that are played here. And a lab file is a weaker file than ours, so there is more to win with it.
