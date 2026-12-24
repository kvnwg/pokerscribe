# The exam with both seatings, and the seven old tables

The exam used to seat one new version among five copies of a strong file. Now it also seats one strong file among
five of the new version. Rule, sizes and time are in `engine/crates/exam/README.md`. This page holds what the change
does to a version's chance, and the small whole run.

## The chance to pass

`chances.py` here makes up 4,000 exams for each true effect and gives them to the exam's own reader. Each made-up exam
is judged twice: with one seating, then with both. The attackers are taken as passed, because nothing changes there.

| True effect, bb/100 over R+ | R+ and 1 stranger | R+ and 2 strangers | R+ and 3 strangers |
| --- | --- | --- | --- |
| As good as R4: +1.5 among strong files, +1.7 at the weak tables | 1.00 to 1.00 | 1.00 to 1.00 | 1.00 to 1.00 |
| +1 everywhere | 1.00 to 1.00 | 1.00 to 1.00 | 1.00 to 1.00 |
| +1.5 at the weak tables, equal among strong files | 0.87 to 0.73 | 0.99 to 0.98 | 1.00 to 1.00 |
| +1.5 among strong files, equal at the weak tables | 1.00 to 1.00 | 1.00 to 1.00 | 1.00 to 1.00 |
| +1 everywhere, but half as much in the other seating | 1.00 to 1.00 | 1.00 to 1.00 | 1.00 to 1.00 |
| **Bad:** +1 everywhere, and F wins 1 more from five of it | 1.00 to 0.00 | 1.00 to 0.00 | 1.00 to 0.00 |
| **Bad:** +1 everywhere, and F wins 2 more from five of it | 1.00 to 0.00 | 1.00 to 0.00 | 1.00 to 0.00 |
| **Bad:** +1 everywhere, and strangers win 2 more from five of it | 1.00 to 0.00 | 1.00 to 0.00 | 1.00 to 0.00 |

- A version that is better among strong files loses nothing.
- A version that is better only at the weak tables loses 14 points of chance with one stranger. The limit is close to
  the error there: 0.75 against 0.35. With the two strangers the exam needs before it decides anyway, it loses 1 point.
- The effects are made up. How much a real version gains in the other seating isn't known yet.
- The seven old tables change no chance. They decide nothing.
