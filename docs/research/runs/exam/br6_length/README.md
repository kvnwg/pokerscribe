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
