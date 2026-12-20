# S1b limp review, items 2 and 3: the mechanism and the excluded limp lines (19 and 20 Dec 2026, $0)

A diagnostic, not a gate: nothing here promotes, stops or changes an agent, B0, a gate or a
rule. Pre-registered in `PREREG.md` (pushed before any reading, amended once before any reading
to name the read rules). Everything ran in this cloud session's container: **$0**. Lab scale
(k10, 64M iterations), one new training per arm (S_3, M_3, L2_3), seeds 1 and 2 entering item 2
through the diagnosis's and the remedies' reports. Second replicates: section 9.

## 1. In plain words

**The question.** Three ways to build the agent's game tree differ only in limping (calling the
big blind instead of raising): S never limps except from the small blind; M can limp from any
seat; L2 can limp only from the cutoff, the button and the small blind, at most two limpers. An
exploiter (LBR6) wins more against M than against S, and less against L2 than against M. Is L2
better at playing limped pots, or does it just play fewer of them? And what happens in all the
limp situations a tree leaves out?

**Simply.** M and L2 both trip on the same step: pots where three or more players
limped in. L2 is not more careful on that step; it simply walks past it less often. When it is
there, it trips just as hard as M. And the trees that leave limps out (S, and L2 beyond two
limpers) mostly cope by pretending a limp was a small raise. For S that pretending costs almost
nothing. For L2 there is one gap where it doesn't pretend well (the small blind joins two
limpers), and it loses a lot there, but that gap is rare.

**The numbers.**

- **L2 avoids, it doesn't fix.** In limped pots with three or more players, L2 loses as much per
  hand as M: in the big blind, 2.00 ± 0.13 against 1.83 ± 0.09 bb a hand (three seeds pooled;
  difference +0.17 ± 0.15). It gets there less often: 3.7% of the exploiter's hands against
  9.2% (seed 3). The frequency accounts for all of M's extra loss over L2 there (in the big
  blind, +2.21 of +1.96 bb/100, three seeds pooled; in every seat, +4.23 of +4.71, seed 3).
- **Where the loss per hand comes from.** Mostly the exploiter's bet sizes: in pots of three or
  more, the trees' only first bets are half the pot (two thirds on later streets) and all in, and
  the only raise is all in. When the exploiter is held to those sizes, its edge in these pots
  drops to 0.29 (L2) and 0.42 (M) of what it is with pot-size bets. A second source sits in
  heads-up pots after a limp and a raise: the trees read a 3.3 to 3.7bb isolation raise as 2.5bb
  and then play a pot a quarter too small; those hands (1.2% of hands against M, 0.5% against L2)
  cost about 4 bb each, +4.58 (M) and +2.31 (L2) bb/100. The exploiter needs no odd preflop
  play: playing the agent's own preflop, it wins more (2.2 times M's excess, 4.1 times L2's).
- **The excluded lines (item 3).** Every line in section 4's table was forced on the exploiter's
  own seat and measured against each tree. S reads other players' limps as opens; that almost
  never takes it off its tree (1% of the flops in two limp-reraise lines), and its cost per
  occurrence is at most 1.65 bb, close to M's in the same spots (1.25 bb), whose tree has those
  limps. L2 leaves its tree in one line, the small blind completing behind cutoff
  and button limps: 31 ± 5 bb per occurrence when taken with every hand, the same disease as F
  and L1 (40 to 54 bb), but reached in 0.17% of the exploiter's hands. The pre-registered
  worst case (cross-fitted) puts it at 2.07 ± 0.57 bb/100. Against the tuning tables, no line
  costs any arm anything measurable: the bots that take these lines lose by them.
- **The other costly lines are not translation gaps.** An 8bb isolation raise over the agent's
  own limp gains 12.6 (L2) and 19.9 (M) bb/100 for the exploiter (about 1 to 2 bb each time), and
  the small blind completing behind one limper gains 2.4 (L2) to 4.9 (M); both are on the trees
  (the 8bb raise is read as the menu's smaller raise). The bots never isolate to 8bb; LBR6-wide-T
  does (2.9 times per 100 of its hands against M, 1.4 against L2).
- **No translation bug.** Every on-tree reading of every catalogued and observed sequence keeps
  players, seat to act, pot, contributions and stacks equal to the real game where it reads the
  moves exactly (at 50 and 200bb only the stacks differ, as the 100bb trees must). The readings
  that are not exact are the documented ones.
- **Deeper stacks make it worse.** At 200bb the limped multiway excess roughly doubles for L2
  (+5.17 ± 0.94 against +2.49 ± 0.52 at 100bb on the same deals) and grows for M (+10.73 against
  +8.42).

**What it means for the decision.** L2's smaller exploiter gap is real but comes from playing
fewer limped multiway pots, not from playing them better. Its one tree gap is catastrophic per
hand and rare; S's way of reading excluded limps is cheap. The costly part of limping, at this
scale, is postflop play in multiway limped pots against bet sizes the multiway menu does not
have, which no limp rule fixes. All of this is at lab scale (64M iterations; limps gain strength
only after 256M in the crossover), so the sizes may not carry to full scale.

## 2. What ran

| File | Rule | Training seed | strategy sha256 (64M) |
| --- | --- | --- | --- |
| S_3 | `six-lean`, small blind only | 1,316,161 | `c80781cdd50070e1abc9469b01152a4b7376abe6e40b71b49f20eacd85b854df` |
| M_3 | merged limps | 1,316,162 | `93c8173c1723f586e0af7b8554e7d7a654e34b00328bb3fe254e697eb8cf7b37` |
| L2_3 | `limited:co+btn+sb:2` | 1,316,163 | `a7b189b59171fb917dea8a59f950d49a1ce563ca5e82d25efb77f1e659166f18` |

The diagnosis's recipe (6 players, 100bb, K10 tables, 4 threads, 32M then 64M; `train.py`,
`specs/`). Every blueprint is read with `read=never-all-in+near-all-in`, as the diagnosis and the
remedies read theirs. The instruments are PREREG.md's I1 to I11, all run as registered
(`readings.py`, `results/steps.jsonl`):

- I1, I2: the translation audit (`engine/crates/lbr6/examples/translation_audit.rs`) on a
  catalogue of 255 preflop sequences at 50, 100 and 200bb, and on all 44,810 distinct preflop
  sequences seen in I3's and I6's rows; the entering ranges at 14 limp spots.
- I3: LBR6-fcpa6 with S's preflop, 100,000 deals on 1,316,168. I4: the same with each arm's own
  preflop. I5: `fca6` (fold, call, all in after the flop) and `menu6` (the multiway menu's own
  sizes) on the first 50,000.
- I6: 15 forced lines (`force:LINE:SPEC`, `engine/crates/lbr6/src/force.rs`), each with fcpa6
  (the exploiter's best response after the flop) and play6 (the agent's own play after the
  flop), 30,000 deals on 1,316,168, and in two environments where the opponents limp with every
  hand (U: UTG limps; UH: UTG and the next seat), 20,000 deals; 140 runs.
- I7: LBR6-wide-T, 3,000 deals. I8: self-play counts, 50,000 deals. I9: the arms against S at the
  seven tuning tables, paired, replayed 6 times, 12,006 hands a table. I10: plain counts of each
  arm and of B0 at the tables, 2,004 hands a table. I11: fcpa6 at 50 and 200bb, 30,000 deals.

Every forced run pairs exactly with its base: in all 122 forced runs, the only rows that differ
from the base's are hands that reached the line's spot (0 unexpected rows).

## 3. Item 2: does L2 fix the vulnerability, or only avoid it?

X is the exploiter's gain against the arm minus its gain against S, on the same deals (I3), in
bb/100 over all hands; f is the share of hands in a cell and c the exploiter's mean gain a hand
there (bb).

| Cell | X(L2) | X(M) |
| --- | ---: | ---: |
| All hands | +1.80 ± 1.36 | +7.09 ± 1.42 |
| `limped`, 3+ at the flop | +2.72 ± 0.25 | +7.44 ± 0.42 |
| `limped`, 3+, LBR6 in the big blind | +1.61 ± 0.18 | +3.80 ± 0.33 |
| `limp-raised` | +2.07 ± 0.29 | +3.85 ± 0.49 |
| `raised` | −4.29 ± 1.32 | −6.16 ± 1.33 |
| `no-flop` | +1.12 ± 0.12 | +2.24 ± 0.12 |

Seed 3 repeats seeds 1 and 2 (the remedies, two seeds pooled: L2 +3.27 ± 0.19 and M +7.09 ± 0.29
in `limped` 3+).
Both limping trees do better than S in raised pots and worse in limped and limp-raised ones.

**Frequency against loss.** In `limped` 3+:

| | f (all seats) | c (all seats) | f (big blind) | c (big blind) | c (big blind), three seeds |
| --- | ---: | ---: | ---: | ---: | ---: |
| L2 | 3.72% | +0.73 ± 0.07 | 0.85% | +1.90 ± 0.21 | +2.00 ± 0.13 |
| M | 9.20% | +0.81 ± 0.05 | 2.02% | +1.88 ± 0.16 | +1.83 ± 0.09 |

Per seed in the big blind: L2 +2.32, +1.78, +1.90; M +1.81, +1.81, +1.88 (seeds 1, 2, 3). The
midpoint split of X(M) − X(L2): all seats +4.71 = frequency +4.23 + loss +0.49; big blind +2.18
= frequency +2.22 + loss −0.03 (seed 3); pooled big blind +1.96 = frequency +2.21 + loss −0.25.
The swaps: L2's frequency with M's loss gives +3.00 (all seats), M's frequency with L2's loss
+6.74.

**Who is in.** In M's `limped` 3+ hands the exploiter faces two limpers 87% of the time (one 10%,
three or four 2%); the small blind is the commonest (its complete counts here), then HJ, CO, BTN
and UTG about equally. L2's have one or two (2,071 and 20,226 hands): the small blind, CO and the
button. The ranges that enter differ little where both trees have the spot: first in, M limps
11% (UTG), 15% (HJ), 17% (CO), 16% (BTN); L2 16% (CO), 14% (BTN); the small blind completes 38
to 41% first in for all three (`results/audit/catalogue-100.json`, `ranges`; self-play,
`results/i8/`). Behind the button's limp, the small blind completes 36 to 37% for M and L2 and 11%
for S.

**Preflop against postflop.** With the exploiter playing the arm's own preflop (I4) instead of
S's, its gain over the S baseline grows: L2 +7.37 ± 1.46 overall (4.1 times X), +8.39 ± 0.39 in
`limped` (3.0 times); M +15.88 ± 1.55 (2.2 times), +20.39 ± 0.65 (2.7 times). The exploiter
needs no preflop deviation: it gains most by limping as the agent does and exploiting the
limped pots after the flop.

**Bet sizes (H2).** The exploiter's gain in `limped` 3+, first 50,000 deals:

| | fcpa6 (pot-size bets and raises) | menu6 (the multiway menu's sizes) | fca6 (fold, call, all in) | menu6 / fcpa6 |
| --- | ---: | ---: | ---: | ---: |
| L2 | +2.72 ± 0.38 | +0.80 ± 0.31 | +0.34 ± 0.32 | 0.29 |
| M | +7.53 ± 0.59 | +3.13 ± 0.49 | +2.54 ± 0.49 | 0.42 |

Most of the loss per hand comes from bets and raises the multiway menu does not have: a pot-size
bet is read as half the pot (two thirds on the turn and river) and any raise as all in.

**Translation (I3's hands by how each tree reads their preflop).** Against S every hand is read
exactly. Against M, 6,980 hands (1.2%) have an isolation raise read at another size; they carry
+4.58 ± 0.41 bb/100 (about 3.9 bb a hand). Against L2, 3,066 such hands carry +2.31 ± 0.26, and
52 hands off the tree +0.05. The commonest: a limp, the exploiter (playing S's preflop) raises
to 3.27 to 3.69bb, the limper calls; the tree reads the raise as 2.5bb, so the abstract pot is
6.5bb against 8.88 real (5.5 against 7.04 after a big blind raise). The `never-all-in` rule makes
every isolation raise read as the one size that isn't all in.

**Card abstraction** is not separated here (no finer file at $0); the diagnosis's lab against
full-scale comparison stands.

**Stack depth (I11),** X in `limped` 3+, against 100bb on the same 30,000 deals: L2 +2.57 ± 0.32
at 50bb, +5.17 ± 0.94 at 200bb (100bb: +2.49 ± 0.52); M +5.38 ± 0.48 and +10.73 ± 1.24 (100bb:
+8.42 ± 0.78). Overall X: L2 +3.39 ± 1.59 and +0.10 ± 3.83 (100bb −2.10 ± 2.50); M +5.00 ± 1.68 and
+9.31 ± 4.08 (100bb +6.12 ± 2.62).

## 4. Item 3: every limp line, for S, M and L2

f: the share of the exploiter's hands that reach the line's spot. c: the exploiter's mean gain
per spot hand when it takes the line with every hand, its best response after the flop (bb). W:
the pre-registered worst case, the hand classes with a positive gain on half the deals scored on
the other half (bb/100 over all hands); W / f per spot hand. Bots take it: how often a bot at the
tuning tables takes the line, per 100 of the arm's hands (I10, seven tables pooled). Realized:
that rate times the agent's cost per occurrence when the taker then plays like the agent (c under
play6, over 5 seats); with a best responder: the rate times W / f over 5. Env: own (the arm's own
play reaches the spot), U or UH (the opponents limp with every hand). Off the tree: the share of
the spot hands' flops the tree can't follow. Material: W ≥ 1.0 at z ≥ 2.5 or realized ≥ 0.5;
catastrophic: W / f ≥ 20 bb.

| Line | Arm | Env | f (%) | c, every hand (bb) | W (bb/100) | W / f (bb) | Bots take it (per 100) | Realized (bb/100) | Realized, best responder (bb/100) | Off the tree | Verdict |
| −-- | −-- | −-- | −--: | −--: | −--: | −--: | −--: | −--: | −--: | −--: | −-- |
| L01 limp-utg | S | own | 16.67 | −0.02 ± 0.08 | +2.00 ± 0.88 | +0.1 | 14.32 | −2.26 | +0.34 | 0% |  |
| L01 limp-utg | M | own | 16.67 | −0.05 ± 0.08 | +2.26 ± 0.96 | +0.1 | 14.32 | −2.58 | +0.39 | 0% |  |
| L01 limp-utg | L2 | own | 16.67 | −0.06 ± 0.08 | +1.26 ± 0.94 | +0.1 | 14.32 | −2.72 | +0.22 | 0% |  |
| L02 limp-hj | S | own | 13.86 | −0.07 ± 0.09 | +2.49 ± 0.83 | +0.2 | 9.17 | −1.57 | +0.33 | 0% | material |
| L02 limp-hj | M | own | 13.30 | −0.03 ± 0.09 | +0.85 ± 0.86 | +0.1 | 9.01 | −1.50 | +0.12 | 0% |  |
| L02 limp-hj | L2 | own | 13.82 | −0.04 ± 0.09 | +1.65 ± 0.83 | +0.1 | 9.17 | −1.84 | +0.22 | 0% |  |
| L03 limp-co | S | own | 10.83 | −0.08 ± 0.10 | −0.49 ± 0.78 | −0.0 | 5.40 | −0.79 | −0.05 | 0% |  |
| L03 limp-co | M | own | 9.78 | +0.04 ± 0.11 | +0.74 ± 0.75 | +0.1 | 5.28 | −0.94 | +0.08 | 0% |  |
| L03 limp-co | L2 | own | 10.78 | −0.05 ± 0.10 | −0.03 ± 0.75 | −0.0 | 5.40 | −0.96 | 0.00 | 0% |  |
| L04 limp-btn | S | own | 7.59 | −0.02 ± 0.12 | +0.02 ± 0.62 | +0.0 | 3.42 | −0.34 | +0.00 | 0% |  |
| L04 limp-btn | M | own | 6.23 | −0.14 ± 0.15 | +0.84 ± 0.61 | +0.1 | 3.33 | −0.44 | +0.09 | 0% |  |
| L04 limp-btn | L2 | own | 6.98 | −0.05 ± 0.14 | +0.53 ± 0.71 | +0.1 | 3.41 | −0.40 | +0.05 | 0% |  |
| L05 overlimp-1 | S | U | 45.26 | +0.21 ± 0.08 | +13.80 ± 2.71 | +0.3 | 11.07 | −2.92 | +0.68 | 0% | material |
| L05 overlimp-1 | M | own | 10.15 | +0.08 ± 0.14 | +1.42 ± 1.05 | +0.1 | 12.13 | −4.14 | +0.34 | 0% |  |
| L05 overlimp-1 | L2 | own | 1.72 | +0.28 ± 0.33 | +0.68 ± 0.42 | +0.4 | 11.22 | −3.06 | +0.88 | 0% |  |
| L06 overlimp-2 | S | UH | 32.50 | −0.07 ± 0.14 | +23.52 ± 3.20 | +0.7 | 2.80 | −1.61 | +0.41 | 0% | material |
| L06 overlimp-2 | M | own | 0.34 | −4.04 ± 1.11 | −0.08 ± 0.25 | −0.2 | 3.06 | −3.67 | −0.15 | 0% |  |
| L06 overlimp-2 | L2 | UH | 32.50 | −0.02 ± 0.15 | +32.69 ± 3.27 | +1.0 | 2.84 | −1.52 | +0.57 | 0% | material |
| L07 complete-1 | S | U | 11.61 | +1.65 ± 0.14 | +16.09 ± 1.41 | +1.4 | 3.25 | −0.26 | +0.90 | 0% | material |
| L07 complete-1 | M | own | 4.70 | +1.25 ± 0.17 | +4.94 ± 0.65 | +1.1 | 3.52 | −0.26 | +0.74 | 0% | material |
| L07 complete-1 | L2 | own | 2.24 | +1.30 ± 0.24 | +2.39 ± 0.46 | +1.1 | 3.32 | −0.28 | +0.71 | 0% | material |
| L08 complete-2 | S | UH | 15.05 | +0.97 ± 0.17 | +17.89 ± 2.07 | +1.2 | 3.15 | −1.02 | +0.75 | 0% | material |
| L08 complete-2 | M | own | 0.65 | +1.23 ± 0.59 | +0.35 ± 0.28 | +0.5 | 3.29 | −0.70 | +0.36 | 0% |  |
| L08 complete-2 | L2 | own | 0.17 | +31.10 ± 5.19 | +2.07 ± 0.57 | +11.9 | 3.15 | −0.12 | +7.49 | 99% | material |
| L09 bbcheck | S | U | 13.50 | −0.11 ± 0.05 | +0.55 ± 0.34 | +0.0 | 15.69 | −0.68 | +0.13 | 0% |  |
| L09 bbcheck | M | own | 4.88 | +0.02 ± 0.08 | +0.19 ± 0.24 | +0.0 | 17.60 | −0.17 | +0.14 | 0% |  |
| L09 bbcheck | L2 | own | 2.16 | +0.05 ± 0.13 | −0.23 ± 0.16 | −0.1 | 16.55 | −0.27 | −0.35 | 0% |  |
| L10 iso-4 | S | U | 75.53 | −0.73 ± 0.06 | +9.13 ± 2.46 | +0.1 | 11.38 | −2.14 | +0.28 | 0% | material |
| L10 iso-4 | M | own | 20.72 | −0.49 ± 0.14 | −1.54 ± 1.67 | −0.1 | 13.74 | −4.67 | −0.20 | 0% |  |
| L10 iso-4 | L2 | own | 6.30 | +0.52 ± 0.24 | +1.18 ± 1.11 | +0.2 | 11.97 | −2.49 | +0.45 | 0% |  |
| L11 iso-8 | S | | not reachable | | | | 0.00 | | | | |
| L11 iso-8 | M | own | 20.72 | +1.07 ± 0.20 | +19.86 ± 2.94 | +1.0 | 0.00 | 0.00 | +0.00 | 0% | material |
| L11 iso-8 | L2 | own | 6.30 | +2.77 ± 0.32 | +12.64 ± 1.67 | +2.0 | 0.00 | 0.00 | +0.00 | 0% | material |
| L12 limp-utg+call | S | own | 16.67 | +0.03 ± 0.10 | +0.17 ± 1.16 | +0.0 | 1.67 | −0.37 | +0.00 | 0% |  |
| L12 limp-utg+call | M | own | 16.67 | −0.66 ± 0.10 | −1.69 ± 1.02 | −0.1 | 1.81 | −0.67 | −0.04 | 0% |  |
| L12 limp-utg+call | L2 | own | 16.67 | +0.05 ± 0.10 | +1.75 ± 1.16 | +0.1 | 1.70 | −0.40 | +0.04 | 0% |  |
| L13 limp-utg+raise-3 | S | own | 16.67 | −0.38 ± 0.10 | −2.10 ± 1.05 | −0.1 | 0.00 | 0.00 | 0.00 | 1% |  |
| L13 limp-utg+raise-3 | M | own | 16.67 | −1.27 ± 0.11 | −3.45 ± 0.88 | −0.2 | 0.00 | 0.00 | 0.00 | 0% |  |
| L13 limp-utg+raise-3 | L2 | own | 16.67 | −0.61 ± 0.10 | −2.86 ± 0.99 | −0.2 | 0.00 | 0.00 | 0.00 | 1% |  |
| L14 limp-co+call | S | own | 10.83 | +0.43 ± 0.12 | +3.30 ± 1.04 | +0.3 | 0.66 | −0.10 | +0.04 | 0% | material |
| L14 limp-co+call | M | own | 9.78 | +0.32 ± 0.13 | +2.45 ± 0.94 | +0.3 | 0.66 | −0.14 | +0.03 | 0% | material |
| L14 limp-co+call | L2 | own | 10.78 | +0.24 ± 0.12 | +1.86 ± 0.96 | +0.2 | 0.72 | −0.14 | +0.02 | 0% |  |
| L15 limp-co+raise-3 | S | own | 10.83 | −0.39 ± 0.13 | −1.45 ± 0.91 | −0.1 | 0.00 | 0.00 | 0.00 | 1% |  |
| L15 limp-co+raise-3 | M | own | 9.78 | −0.72 ± 0.14 | −2.80 ± 0.87 | −0.3 | 0.00 | 0.00 | 0.00 | 0% |  |
| L15 limp-co+raise-3 | L2 | own | 10.78 | −0.49 ± 0.13 | −2.76 ± 0.86 | −0.3 | 0.00 | 0.00 | 0.00 | 0% |  |

**Reading the table.**

- **S's excluded lines are cheap per occurrence.** In U and UH, S reads every limp ahead of it as
  an open and never leaves its tree. Its exploiter's gain per spot hand is at most +1.65 bb (the
  small blind completing behind one limper), against M's +1.25 and L2's +1.70 in the same spot.
  W is large in U and UH for every arm alike (overlimp-2: S +23.5, M +21.2, L2 +32.7; iso-4 in UH:
  S +30.0, M +26.4, L2 +32.4) because the spot is reached in a third to three quarters of hands
  and the forced limpers have every hand in their range: that is the environment's weakness,
  shared by all three trees, not S's reading.
- **L2's one tree gap is catastrophic per hand and rare.** L08 for L2 (UTG and HJ fold, CO and the
  button limp, the small blind completes) leaves L2's tree in 99% of its flops, and the exploiter
  gains 31.1 ± 5.2 bb a hand taking it with every hand (the G over all hands: +5.3 bb/100). The
  registered W is smaller, +2.07 ± 0.57 (11.9 bb a spot hand), because the spot has only 306
  hands over 169 classes and the cross-fit drops most of them: W is a lower bound, here a loose
  one. At the tables the bots produce that exact sequence 0.37 times per 100 of L2's hands
  (mostly at the station and fish tables; the same for M, S and B0's tables); a best responder
  taking it there would cost about 0.37 × 31 / 5 ≈ 2.3 bb/100 (not pre-registered). The
  registered realized figure with a best responder, +7.49, multiplies the bots' rate of every
  complete-behind-two (3.15) by L2's off-tree cost and overstates it.
- **8bb isolation raises over the agent's own limps** (L11) are material for M (+19.86 ± 2.94) and
  L2 (+12.64 ± 1.67), about 1 to 2 bb a time, and on both trees (read as the menu's smaller
  raise); 4bb ones are not. The bots never make them; wide-T does, 2.93 times per 100 of its
  hands against M and 1.44 against L2, which at W / f would cost about 0.6 bb/100 each.
- **The small blind completing behind one limper** (L07) is material for all three (S +16.09 in U,
  M +4.94, L2 +2.39 in their own play): it makes the three-way limped pot of item 2.
- **Nothing is material at the tables.** Every realized figure with the bots' own play is below
  zero: a bot that takes one of these lines loses by it. The paired tables (I9) agree: by the
  lines the bots took in S's hand, no split of L2 − S or M − S passes two standard errors
  (`results/analysis_tables.txt`; overall L2 − S −0.63 ± 1.79, M − S −1.90 ± 1.84 bb/100; in
  hands with any of the lines −0.70 ± 1.23 and −0.46 ± 1.25).
- **B0 and wide-T as takers.** B0 takes few of these lines (big blind checks behind limpers 3.6,
  4bb isolations 2.2, the small blind completing 0.8 and 0.6 per 100 of its hands). Wide-T never
  limps; against M and L2 it isolates (4bb class 14.4 and 3.7, 8bb class 2.9 and 1.4 per 100) and
  checks its big blind behind limpers (1.7 and 0.9).

## 5. The translation audit

No plain bug. In every tree, every sequence read exactly (the catalogue's and all 44,810 observed
ones) keeps the players in, the seat to act, the pot, each seat's contribution and stack equal to
the real game at 100bb; at 50 and 200bb only the stacks differ, as a 100bb tree must. The other
readings are the documented ones (`engine/crates/blueprint/src/table_play.rs`, module notes):

| Tree | Catalogue (255, 100bb) | What the reading does |
| --- | --- | --- |
| S | 254 read a limp as a raise, 1 exact | An unraised limped pot is read as an open with callers: abstract pot 2.2 to 2.5 times the real one; raised ones 0.55 to 2.5 times |
| M | 224 resize a raise, 31 exact | Every isolation raise is read as 2.5bb (the menu's other size is all in): abstract pot 0.20 to 0.88 of the real one (median 0.52) |
| L2 | 212 limp read as a raise, 36 resized, 6 exact, 1 off the tree | UTG and HJ limps read as raises; off the tree: CO and button limp, the small blind completes |

Weighted by the hands that occur, S and M never leave their trees in any base run (plain, U or
UH), nor in a forced line except the limp-reraise L13 (1% of its flops for S and L2) and S's L15
(1%); L2 leaves it in L08 (99%).
With no read rules (`catalogue-100-none`), 83 to 85 raised sequences of each tree leave it, each
by a raise read as all in.

## 6. The registered verdicts

| Rule | Reading | Verdict |
| --- | --- | --- |
| H1 (frequency, not loss) | c_L2 − c_M in `limped` 3+ in the big blind, three seeds: +0.17 ± 0.15 (z +1.08); frequency +2.21 of +1.96 | **Holds.** L2 does not "fix" |
| Preflop against postflop | X_post / X: L2 4.10 (total), 2.99 (`limped`); M 2.24, 2.68 | **Mostly postflop errors in the arm's own limped pots** |
| H2 (menu) | menu6 / fcpa6 in `limped` 3+: L2 0.29, M 0.42 | **Holds for L2**; neither for M |
| H3 (excluded lines cheap at the tables, costly per occurrence) | No line is material at the tables; no line has W / f ≥ 20 bb (largest: L2's L08, 11.9) | **Does not hold as registered.** With every hand taken, L2's L08 is 31.1 ± 5.2 bb a spot hand, above 20 (not the registered measure) |
| Translation audit | No exact reading inconsistent; one documented tree loss (L2, L08) | **No bug**; nothing fixed or rerun |

Material lines (W ≥ 1.0 bb/100 at z ≥ 2.5; none by the realized test): S: L02, L05 (U), L06 (UH),
L07 (U), L08 (UH), L10 (U), L14; M: L07, L11, L14; L2: L06 (UH), L07, L08, L11. The U and UH ones
are the environment's (section 4); S's L02 and L14 are small per occurrence (0.2 and 0.3 bb).

## 7. What remains uncertain

- **Lab scale.** 64M iterations on the K10 tables. The crossover shows limps gaining only after
  256M; the loss per hand in limped multiway pots may shrink with training, and the per-line
  figures with it.
- **One replicate per arm here** (section 9 for the second). Item 2's loss per hand pools three
  seeds; item 3's table is seed 3 only.
- **The worst case is a lower bound.** W is cross-fitted by hand class; on rare spots it loses
  most of the classes (L2's L08). The exploiter here changes only its own preflop at one spot; a
  best response that also changes the opponents' ranges is out of reach.
- **The bots' rates are an approximation.** A bot takes a line with its own range, not every hand,
  and the per-occurrence cost here is measured with the exploiter taking it with every hand, paid
  by five seats of the agent; at a table only one seat is the agent.
- **Off-menu sizes are not separated from postflop strategy.** menu6 shows how much of the
  limped multiway excess needs sizes the tree lacks; whether a menu with a pot-size multiway bet
  or a 3.5bb isolation size would remove it needs a training run, not done here.
- **Card abstraction** is not separated.

## 8. Disclosures

- **Pre-registration amended before any reading** (a075551): the first text stated that 37% of
  raised lines leave the tree without naming the read rules; with the readings' rules none do.
  The audit tool gained `--read`.
- **Seeds outside the block.** Before registration, a dry test of `tables.py` used seeds 1,316,199
  to 1,316,205 (table i on seed + i, 12 to 60 hands a table, dry files, never read); 1,316,201 to
  1,316,205 lie outside this review's block (unallocated). The driver's dry run left the tables
  out so no other seed was used.
- **Added after the registration, reported beside the registered figures:** the paired tables
  split by line (I9's per-line table), the rate of L2's exact off-tree sequence at the tables and
  its best-responder cost, the every-hand cost per occurrence (c) beside W / f, the pot ratios of
  the audit's readings, and the translation classes' examples.
- A first pass over I6's rows (pairing check and figures) was run before the other readings
  finished; nothing was changed after it.

## 9. Second replicates

S_4, M_4 and L2_4 (training seeds 1,316,164, 1,316,165, 1,316,166) are trained and read with
the same steps once the first readings ended, by section 8 of the registration (every reading
done before 21 Dec 12:00 UTC). Results: below when done.

## 10. Files, reproduction and cost

| File | What |
| --- | --- |
| `PREREG.md` | The registration |
| `specs/`, `train.py` | The trainings; `results/train.jsonl` their times and sha256s |
| `readings.py` | I1 to I11 in order (`--dry` tests it; `--rep 4` reads the second replicates) |
| `analyze.py` | The figures; `results/analysis.{json,txt}`, `results/analysis_tables.{json,txt}` |
| `tables.py` | The tuning-table runs (I9, I10) with each hand's preflop sequence |
| `results/audit/` | The audit (`observed-100.json.gz` gzipped) |
| `results/i3` to `results/i11` | lbr6's and the self-play reports; the per-hand rows stay outside the repository |

```
python3 train.py --k10 K10 --work WORK                                   # 3.7 hours on 4 cores
python3 readings.py --k10 K10 --work WORK --raw RAW                      # 4.0 hours
python3 analyze.py --raw RAW                                             # 3 minutes
```

Training: 3.66 hours of wall time (31.7 to 43.2 minutes a stage). Readings: 4.02 hours (I6 2.73,
wide-T 0.27, paired tables 0.26, counts 0.20, I3 to I5 0.44, the rest 0.12). Cost: $0.
