# Addendum: the 256M rung, wide-T on seed 2 and both fixes together (registered 23 Dec 2026)

Registered before any of it ran, and amended once at 06:22 UTC the same day, early in its
first reading (stopped, no report, nothing seen): the arm **MWI** and reading W2-b's wider cell were
added after `after.py` (results/after.txt, section 6) showed the second hole below.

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

**The second hole.** In all `limp-raised` pots, whatever the players, wide-T wins +56.14 ± 4.62 over S
against M (seed 1), +58.80 ± 4.63 against MW and +22.26 ± 3.36 against MI. MI meets fewer of those
pots and loses less in each (2.15 against 3.76 bb a hand). So the raise (B) and the isolation sizes
(A) look like fixes for two different holes, and no arm of the screen has both.

## What runs, in this order (`rung.py`)

1. **W2**: LBR6-wide-T, 12,000 deals on 1,316,284, against the seed-2 64M files of S, M, MW, SW,
   L2W and MI.
2. **MWI, only if W2-b repeats** (`rung.py` reads that one figure by itself to decide): M with MW's
   and MI's menus together (`specs/MWI_1.json`, `MWI_2.json`; seeds 1,316,290 and 1,316,291; 3.15
   times S's slots, less than MW's 3.94), trained to 64M twice, then read as the screen's arms were:
   fcpa6 on 1,316,268, the tables on 1,316,261 + i, wide-T on seed 1 (6,000 deals, 1,316,269) and
   seed 2 (12,000 deals, 1,316,284).
3. **The 256M rung**: S_1, M_1 and MW_1 from their 64M checkpoints to 256M, then readings 4 and 5 for
   them and for R (`route:S;M;all` of the 256M files); then MWI_1 if it was trained; then L2W_1 and
   SW_1. SW is
   there because, once the menu has the raise, the fair no-limp rival of MW is SW, not S.
4. **Exploiter**: LBR6-fcpa6 on the 256M files, 100,000 deals on 1,316,268 (the screen's deals, so
   64M and 256M pair), the exploiter's preflop S_1 at 256M.
5. **Strength**: each arm against S_1 at 256M at the seven tuning tables, 60,030 hands a table,
   table i on 1,316,276 + i, replayed 6 times. Never the held-out tables.

## What is read

In two parts, each once: **part A** (W2 and, if it ran, MWI at 64M) when those are in, and **part B**
(everything at 256M) at the end. `rung_analyze.py` prints both and is committed before part A.

- **W2-a, does the raise's repair hold off its own size?** D3_w = X3_w(MW) - X3_w(M), seed 2, and
  the two seeds weighted by 1/SE². "Holds" if the weighted figure is below zero at z <= -2; "does
  not hold" if it is above -0.25 X3_w(M) and X3_w(MW) itself is above zero at z >= 2.5; otherwise
  "not settled". The same for L2W against L2 is not read (L2 is not run).
- **W2-b, the isolation raise.** MI minus M in `line limp-raised` (any players), seed 2 alone, since
  seed 1 suggested it: "repeats" at z <= -2.5. The same cell with three or more players beside it.
- **MWI at 64M**: the screen's rules for a remedy (section 6 of PREREG.md: closes the hole, keeps M's
  strength, no wide-T flag), and "closes the second hole" if MWI minus M in wide-T's `limp-raised`
  is below zero in both seeds and at z <= -2.5 pooled. Beside them, MWI minus MW and MWI minus MI.
- **Strength at 256M**: T(Y) and T(Y) - T(M), deck by deck, for M, MW, MWI, L2W, R and
  SW, and T(MW) - T(SW). "Loses M's strength" at T(Y) - T(M) z <= -2, the screen's rule. SE should be about
  0.8 with one training seed, so this can see a loss of about 2 and cannot show that half of M's
  gain is kept unless the gain is large. No rule calls "keeps" a proof.
- **The hole at 256M**: X3 of each arm over S and D3 against M. "Still closed" by the screen's rule
  (X3(Y) <= 0.5 X3(M), D3 z <= -2.5), on one training seed.

One training seed: evidence for the full-scale design, not a pass of anything. If the container ends
first, what ran is reported as such.
