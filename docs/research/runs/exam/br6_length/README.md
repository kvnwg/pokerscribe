# How long should BR6 train? (24 December 2026, $0)

**Why.** The exam must refuse `cut`, a known bad version, or it says nothing about anybody. BR6 is the only check that sees `cut`. After
600M iterations it read +5.93 and +5.55, each ± 0.67, and the limit is 5. So in about 1 exam of 7 `cut` would slip through by luck, and the
money would be lost. BR6 also sees more of a hole the longer it trains.

## The rule, written before anything was measured (08:29 UTC)

1. **The aim:** the chance that `cut` slips through is under 1%, at the lowest price on the rented machine. The limit of 5 stays.
2. **What may change:** the iterations (600M, 900M, 1,200M, 1,800M, 2,400M, 3,600M or 7,000M) and the hands that value the answer (6M, 24M
   or 60M). The hands only make the error smaller. One setting for every file of an exam.
3. **What the lab measures:** the hole in `cut`, for the two small files, at 33M iterations and at twice as many, on two seeds. For its size
   a small file then gets as much training as R+ from 600M and 1,200M: R+ is 18.3 times as large. If that isn't enough, also at four times as many.
   Only `growth`, the second reading divided by the first, is taken over to R+.
4. **The smaller growth of the two files counts**, with its error. Between 600M and 1,200M it is read as a power of the length. Past the
   longest length measured, nothing is guessed.
5. **The chance** is then the share of a normal distribution under 5. Its middle is 5.74 (the average of both readings) times the growth. Its
   error holds four parts: the error of 5.74 (0.47), the growth's, the hands', and the spread between training seeds.

Seeds 1,316,629 and 1,316,630, from the tuning range.

## The answer: 1,800M iterations and 6M hands

| Iterations | Hands | `cut` would read | Its error, all four parts | It slips through | More minutes than now | More dollars |
| --- | --- | --- | --- | --- | --- | --- |
| 600M | 6M | 5.74 | 0.93 | 21.2% | 0 | 0.00 |
| 1,200M | 6M | 6.86 | 1.04 | 3.7% | 13 | 0.33 |
| 1,200M | 24M | 6.86 | 0.86 | 1.5% | 14 | 0.35 |
| 1,200M | 60M | 6.86 | 0.82 | 1.2% | 15 | 0.39 |
| 1,800M | 6M | 7.55 | 1.04 | 0.7% | 26 | 0.66 |
| 1,800M | 24M | 7.55 | 0.87 | 0.2% | 27 | 0.68 |
| 2,400M | 6M | 8.11 | 1.09 | 0.2% | 39 | 0.99 |

`cut` now slips through in 0.7% of exams instead of 21%. (The 1 in 7 above left out the spread between two trainings.) With 1,200M it is over
1% whatever the hands are, so the rule goes to the next length. More hands aren't needed. The price is for four files read by BR6: about $0.66 an exam.

What the lab measured (`readings.csv`, `length.py` applies the rule):

| Small file | Training | The hole in `cut`, by seed | Together |
| --- | --- | --- | --- |
| one | 33M | +15.2, +14.5 | +14.84 ± 0.30 |
| one | 66M | +18.2, +18.8 | +18.46 ± 0.32 |
| one | 132M | +21.0 | +20.98 ± 0.48 |
| two | 33M | +11.1, +9.7 | +10.37 ± 0.27 |
| two | 66M | +12.3, +12.5 | +12.40 ± 0.28 |
| two | 132M | +14.9 | +14.90 ± 0.40 |

- **BR6 finds more the longer it trains, and more slowly each time.** Twice the training: 1.20 and 1.24 times the hole. Four times: 1.44 and 1.41.
- **Stricter for everyone, never looser.** A real hole reads about 1.3 times as large as in the first exam, and the limit is still 5. A file without a
  hole of its own still reads 0. R4 was let through at 600M, and that stands.
- **It says nothing about the real size of a hole.** BR6 still finds more at the longest length measured.
- **Only a guess carried over from small files.** The next exam's own `cut` shows if it was right: it should read about 7.5.

## For the owner, on paper only: should BR6's limit count its error?

Today BR6's own figure must be 5 or less. The other two attackers' figures must be under their limits with 2.06 errors added. With BR6 read the same way, its figure would
have to be under about 3.7.

A **good file** (no hole of its own) still passes, always. **`cut`** would slip through in about 1 exam in 10,000 instead of 7 in 1,000, so there is little left to gain now.
A **file with a hole of 3**, inside the limit, would be refused in 15% of exams instead of 0.1% (with 24M hands for 2 cents more: in none).

**My advice: leave it.** The longer training already does the work. Nothing in the code changes.
