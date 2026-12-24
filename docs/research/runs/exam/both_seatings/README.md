# The exam with both seatings, and the seven old tables

The exam used to seat one new version among five copies of a strong file. Now it also seats one strong file among
five of the new version. Rule, sizes and time are in `engine/crates/exam/README.md`. This page holds what the change
does to a version's chance, and the small whole run.

## The chance to pass

`chances.py` here makes up 4,000 exams for each true effect and gives them to the exam's own reader. Each made-up exam
is judged twice: with one seating, then with both. The attackers are taken as passed, because nothing changes there.

| True effect, bb/100 over R+ | R+ and the small stranger | and the outside bot | and our own second stranger |
| --- | --- | --- | --- |
| As good as R4: +1.5 among strong files, +1.7 at the weak tables | 1.00 to 1.00 | 1.00 to 1.00 | 1.00 to 1.00 |
| +1 everywhere | 1.00 to 1.00 | 1.00 to 1.00 | 1.00 to 1.00 |
| +1.5 at the weak tables, equal among strong files | 0.87 to 0.73 | 0.97 to 0.93 | 1.00 to 1.00 |
| +1.5 among strong files, equal at the weak tables | 1.00 to 1.00 | 1.00 to 1.00 | 1.00 to 1.00 |
| +1 everywhere, but half as much in the other seating | 1.00 to 1.00 | 1.00 to 1.00 | 1.00 to 1.00 |
| **Bad:** +1 everywhere, and F wins 1 more from five of it | 1.00 to 0.00 | 1.00 to 0.00 | 1.00 to 0.00 |
| **Bad:** +1 everywhere, and F wins 2 more from five of it | 1.00 to 0.00 | 1.00 to 0.00 | 1.00 to 0.00 |
| **Bad:** +1 everywhere, and strangers win 2 more from five of it | 1.00 to 0.00 | 1.00 to 0.00 | 1.00 to 0.00 |

- The last column is the exam that decides: nobody is adopted before both full-size strangers are in. There the new limit
  costs a good version nothing.
- With fewer strangers it costs a version that is better only at the weak tables something, because the limit is then close to
  the error.
- The outside bot plays 9,000 sessions a test, the others 15,000. Until our second stranger is in, the error of the other
  seating may come out a little over 0.22. Then a version near the limit reads "not yet" instead of "don't adopt". It is
  adopted in neither case. With both in, the error is 0.19 to 0.20.
- The effects are made up. The small files below did about as well in one seating as in the other.
- The seven old tables change no chance. They decide nothing.

## What one full exam costs now

One plain file, both seatings, the seven old tables, the outside bot and our own second stranger in the pool, on
`c4a-highcpu-64` Spot at about $1.52 an hour: **about 40 minutes and $1.00. Allow 60 minutes and $1.50.** That is an
estimate. It starts from the trial's real 39 minutes ($1.00, everything included):

| Compared with the trial | Minutes |
| --- | --- |
| One BR6 less (four files, not five, about 200 seconds each) | -3.5 |
| The two small files are fetched, not trained | -4.5 |
| Two files fewer for the attackers | -2.5 |
| Our own files' tables: 220M hands instead of 258M | -2 |
| The outside bot, first seating (`exam/strangers/outside_bot/`) | +7 |
| The outside bot, other seating | +3.5 |
| **One version's exam** | **about 37** |

- **What both seatings and the old tables take of it**: about 9 minutes, $0.22. That is 54M hands in the other seating with
  three strong files of ours, 3.5 minutes for the outside bot, and 25M hands at the old tables.
- **Without our second stranger** it is about 3 minutes less.
- **The two guesses.** The outside bot's speed on 64 Arm cores: at half of it, add 10 minutes. And how the trial's 39
  minutes were split: only BR6's share is known here. With the speeds of the trial's plan instead, which were too
  careful, the same exam takes about 60 minutes. The trial's own logs would settle the second guess.
- B0 runs on a free container and adds nothing.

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
