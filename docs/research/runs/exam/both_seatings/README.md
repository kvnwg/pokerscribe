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
  the error there: 0.75 against 0.25. With the two strangers the exam needs before it decides anyway, it loses 1 point.
- The effects are made up. The small files below did about as well in one seating as in the other.
- The seven old tables change no chance. They decide nothing.

## The small whole run (24 December 2026, $0)

The whole job on 4 cores with small files (README of the crate, "On a free container"), tuning seeds 1,316,621 to
1,316,624. It took 44 minutes: building 2, preparing 6, the tables 29, the attackers 4, BR6 3. **The exam was sound:**
the known reading came out the same to the last digit, all four bad versions were refused by the check that is there for
them, and `twin` read exactly 0 everywhere, in the other seating too. Nobody made an illegal move.

The longer-trained small file (`two`) against the shorter-trained one, in bb/100:

| | First seating: one of it among five F | Other seating: what F wins more from five of it |
| --- | --- | --- |
| F is the shorter-trained file | +3.65 ± 0.23 | -3.36 ± 0.25 |
| F is the stranger | +2.54 ± 0.22 | -2.86 ± 0.24 |
| Both | +3.09 ± 0.16 | -3.11 ± 0.18, must be under 0.75: holds |

The two seatings give nearly the same size, so the same limit fits both.

**A real bad version.** The quick thinking step beats copies of its own file and loses to strangers. In the other seating
the stranger wins 10.2 ± 2.2 more from five thinkers than from five of the file they think on (500 sessions, seed 1,316,625).
In the first seating the thinker lost 10.7 ± 1.2 to that stranger. So the new limit refuses it too. This is a reading by
hand: the thinker's row in the exam still plays the first seating only.

**The seven old tables**, `two` over `one`: +3.19 ± 0.24 on average, from -0.46 ± 0.73 (`maniacs`) to +13.48 ± 1.14
(`stations`).

**Time in this run**: the other seating 3 minutes, the old tables 1.5.

## B0 beside it, in the same run ($0)

B0 played 1,000 sessions a kind and test in the version's seat, on the same cards: 1.8M hands in 1.1 core hours, no
illegal move. Won in bb/100, both tests together:

| New players every session | The longer-trained small file | B0 | The file minus B0 |
| --- | --- | --- | --- |
| `formula` | +20.9 ± 1.0 | +30.1 ± 1.1 | -9.2 ± 1.2 |
| `amateur` | +5.8 ± 1.3 | +23.4 ± 1.5 | -17.6 ± 1.5 |
| `learned` | +28.1 ± 1.3 | +35.9 ± 1.3 | -7.8 ± 1.5 |

The small file beats its own shorter-trained copy at the weak tables, and is still far behind B0. So the page says that
nobody may say it beats weak players. This is a file with 10 card groups after 8 minutes of training. How R+ or a new version
stands against B0 is not measured yet.
