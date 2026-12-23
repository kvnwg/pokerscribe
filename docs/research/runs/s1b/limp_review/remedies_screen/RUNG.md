# Addendum: the 256M rung and wide-T on seed 2 (registered 23 Dec 2026, before any of it ran)

PREREG.md section 6 plans a longer rung for every remedy that answers the question. The screen was
read once on 23 Dec (`results/analysis.txt`): **MW, L2W and R answer it** by the rules as written.
This file fixes what the rung reads, plus one diagnostic. PREREG.md's arms, rules and readings are
unchanged and are not read again. $0, this container.

**Why the diagnostic.** MW's new raise is one pot, which is exactly fcpa6's raise. LBR6-wide-T
raises other sizes. On seed 1 it won about as much more against MW in flops of three or more as
against M (+11.61 ± 4.05 and +12.42 ± 4.29 over S), too noisy to say whether the repair holds away
from its own size. Looking at that report after the fact also showed MI, not MW, low in one cell:
`limp-raised` with three or more (MI +2.05 ± 1.38, M +10.38 ± 2.14, MW +11.75 ± 2.30). Seed 2's
files have never met wide-T, so they can test both.

## What runs, in this order (`rung.py`)

1. **W2**: LBR6-wide-T, 12,000 deals on 1,316,284, against the seed-2 64M files of S, M, MW, SW,
   L2W and MI.
2. **Trainings**: S_1, M_1 and MW_1 from their 64M checkpoints to 256M; then readings 3 and 4 for
   them and for R (`route:S;M;all` of the 256M files); then L2W_1 and SW_1 the same way. SW is
   there because, once the menu has the raise, the fair no-limp rival of MW is SW, not S.
3. **Exploiter**: LBR6-fcpa6 on the 256M files, 100,000 deals on 1,316,268 (the screen's deals, so
   64M and 256M pair), the exploiter's preflop S_1 at 256M.
4. **Strength**: each arm against S_1 at 256M at the seven tuning tables, 60,030 hands a table,
   table i on 1,316,276 + i, replayed 6 times. Never the held-out tables.

## What is read, once, when all of it is in

- **W2-a, does the raise's repair hold off its own size?** D3_w = X3_w(MW) - X3_w(M), seed 2, and
  the two seeds weighted by 1/SE². "Holds" if the weighted figure is below zero at z <= -2; "does
  not hold" if it is above -0.25 X3_w(M) and X3_w(MW) itself is above zero at z >= 2.5; otherwise
  "not settled". The same for L2W against L2 is not read (L2 is not run).
- **W2-b, the isolation raise.** MI minus M in `line limp-raised & players 3+`, seed 2 alone (seed 1
  suggested it): "repeats" at z <= -2.
- **Strength at 256M**: T(Y) and T(Y) - T(M), deck by deck, for M, MW, L2W, R and SW, and
  T(MW) - T(SW). "Loses M's strength" at T(Y) - T(M) z <= -2, the screen's rule. SE should be about
  0.8 with one training seed, so this can see a loss of about 2 and cannot show that half of M's
  gain is kept unless the gain is large. No rule calls "keeps" a proof.
- **The hole at 256M**: X3 of each arm over S and D3 against M. "Still closed" by the screen's rule
  (X3(Y) <= 0.5 X3(M), D3 z <= -2.5), on one training seed.

One training seed: evidence for the full-scale design, not a pass of anything. If the container ends
first, what ran is reported as such.
