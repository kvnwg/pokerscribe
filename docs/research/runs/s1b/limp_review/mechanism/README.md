# S1b limp review, items 2 and 3: the mechanism and the excluded limp lines (19 to 22 Dec 2026, $0)

A diagnostic, not a gate: nothing here promotes, stops or changes an agent, B0, a gate or a
rule. Pre-registered in `PREREG.md` (pushed before any reading, amended once before any reading
to name the read rules; its section 9, `potbet6`, added on 22 Dec before `potbet6` was played).
Everything ran in this cloud session's container: **$0**. Lab scale (k10, 64M iterations), two new
trainings per arm: S_3, M_3, L2_3 (sections 2 to 6) and S_4, M_4, L2_4 (section 9). Seeds 1 and 2
enter item 2 through the diagnosis's and the remedies' reports.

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

**The numbers** (the second replicate's after the first's where both are given).

- **L2 avoids, it doesn't fix.** In limped pots with three or more players, L2 loses as much per
  hand as M: in the big blind, 2.03 ± 0.11 against 1.82 ± 0.08 bb a hand (four seeds pooled;
  difference +0.21 ± 0.13). It gets there less often: 3.7 and 4.0% of the exploiter's hands
  against 9.2 and 9.3%. The frequency accounts for all of M's extra loss over L2 there (big blind,
  +2.20 of +1.89 bb/100, four seeds pooled; every seat, +4.23 of +4.71 and +4.46 of +3.46).
- **Most of the loss per hand comes from one move: the exploiter's pot-size raise.** In pots of
  three or more, our trees' only raise is all in. Taking the pot-size raise away from the
  exploiter costs it +3.99 ± 0.31 bb/100 in limped pots of three or more against M, of the +7.14
  it wins there, and +1.92 ± 0.21 of +3.21 against L2 (two replicates pooled). Swapping its
  pot-size first bet for our menu's half or two thirds of the pot costs it nothing that shows
  (M +0.01 ± 0.23, L2 +0.25 ± 0.15). S has the same hole in its own multiway pots.
- **This shows sensitivity to the attacker's sizes, not a repair.** It says which size hurts these
  blueprints. It doesn't say that adding that size to our own menu would close the leak: that
  takes a training run. Even without either pot size, the exploiter keeps +3.14 (M) and +1.03
  (L2) bb/100 in these pots.
- **A second source is heads-up pots after a limp and a raise.** The trees read a 3.3 to 3.7bb
  isolation raise as 2.5bb and then play a pot a quarter too small. Those hands (1.2% of hands
  against M, 0.5% against L2) cost about 4 bb each: +4.58 and +5.62 (M), +2.31 and +2.31 (L2)
  bb/100. The exploiter needs no odd preflop play: playing the agent's own preflop, it wins more
  (2.2 and 1.9 times M's excess, 4.1 and 1.4 times L2's).
- **The excluded lines (item 3).** Every line in section 4's table was forced on the exploiter's
  own seat and measured against each tree. S reads other players' limps as opens; that almost
  never takes it off its tree (1% of the flops in two limp-reraise lines), and its cost per
  occurrence is at most 1.65 bb, close to M's in the same spots (1.25 bb), whose tree has those
  limps. L2 leaves its tree in one line, the small blind completing behind cutoff and button
  limps: 31 ± 5 and 28 ± 4 bb per occurrence when taken with every hand, the same disease as F
  and L1 (40 to 54 bb), but reached in 0.17 and 0.21% of the exploiter's hands. The pre-registered
  worst case (cross-fitted) puts it at 2.07 ± 0.57 and 2.35 ± 0.61 bb/100. Against the tuning
  tables no line is material for any arm: the bots that take these lines lose by them.
- **The other costly lines are not translation gaps.** An 8bb isolation raise over the agent's own
  limp gains 12.6 and 14.0 (L2), 19.9 and 16.4 (M) bb/100 for the exploiter (about 1 to 2 bb each
  time), and the small blind completing behind one limper gains 2.4 and 2.2 (L2), 4.9 and 4.9 (M);
  both are on the trees (the 8bb raise is read as the menu's smaller raise). The bots never
  isolate to 8bb; LBR6-wide-T does (2.9 times per 100 of its hands against M, 1.4 against L2).
- **No translation bug.** Every on-tree reading of every catalogued and observed sequence keeps
  players, seat to act, pot, contributions and stacks equal to the real game where it reads the
  moves exactly (at 50 and 200bb only the stacks differ, as the 100bb trees must). The readings
  that are not exact are the documented ones.
- **Deeper stacks make it worse.** At 200bb the limped multiway excess is larger for both: L2
  +5.17 ± 0.94 and +5.62 ± 0.88 against +2.49 and +3.72 at 100bb on the same deals; M +10.73 and
  +13.00 against +8.42 and +6.50.

**What it means for the decision.** L2's smaller exploiter gap is real but comes from playing
fewer limped multiway pots, not from playing them better. Its one tree gap is catastrophic per
hand and rare; S's way of reading excluded limps is cheap. The costly part of limping, at this
scale, is postflop play in multiway limped pots, above all against a pot-size raise the multiway
menu does not have, which no limp rule fixes. All of this is at lab scale (64M iterations; limps
gain strength only after 256M in the crossover), so the sizes may not carry to full scale.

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
  sizes) on the first 50,000. I5b, added on 22 Dec: `potbet6` (fcpa6's first bets, `menu6`'s
  raises), on the same deals.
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

Most of the loss per hand needs sizes the multiway menu does not have: a pot-size bet is read as
half the pot (two thirds on the turn and river) and any raise as all in.

**First bet or raise (`potbet6`, PREREG.md section 9).** `menu6` takes two things from fcpa6 at
once. `potbet6` splits them: fcpa6's first bets (one pot or all in) with `menu6`'s raises (all in
only). First 50,000 deals, both replicates, the exploiter's gain in bb/100, paired deal by deal
(`menu_split.py`, `results/menu_split.txt`):

| Cell | Arm | | First bet (potbet6 − menu6) | Raise (fcpa6 − potbet6) | Both (fcpa6 − menu6) | First bet's share |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `limped` 3+ | M | over S (= raw) | +0.01 ± 0.23 | **+3.99 ± 0.31** | +4.00 ± 0.34 | 0.00 ± 0.06 |
| `limped` 3+ | L2 | over S (= raw) | +0.25 ± 0.15 | **+1.92 ± 0.21** | +2.18 ± 0.24 | 0.12 ± 0.06 |
| All 3+ | M | over S | +0.12 ± 0.50 | +3.23 ± 0.49 | +3.35 ± 0.63 | 0.04 ± 0.14 |
| All 3+ | M | raw | −0.01 ± 0.38 | +6.74 ± 0.43 | +6.74 ± 0.52 | 0.00 ± 0.06 |
| All 3+ | L2 | over S | +0.70 ± 0.46 | +1.22 ± 0.45 | +1.92 ± 0.59 | 0.36 ± 0.19 |
| All 3+ | L2 | raw | +0.57 ± 0.36 | +4.74 ± 0.37 | +5.31 ± 0.47 | 0.11 ± 0.06 |

By replicate, `limped` 3+: M's first bet −0.25 ± 0.32 and +0.26 ± 0.31, raise +4.65 ± 0.42 and
+3.34 ± 0.37; L2's +0.17 ± 0.21 and +0.34 ± 0.19, +1.75 ± 0.26 and +2.10 ± 0.26. By the registered
rule **the raise carries the edge for both M and L2, and the first bet is not shown**. S never has a
`limped` pot of three or more, so raw and over S are the same there. In all pots of 3+ the raise
is worth less over S because S has the same hole in its raised multiway pots: against S the pot
raise is worth +3.52 ± 0.34 and the pot first bet −0.13 ± 0.35 (added after the reading).

The code gives a likely reason, not measured apart here: where the menu's only raise is all in, a
pot-size raise is read as all in (`never-all-in` needs a second raise on the menu). The agent answers
as if facing a shove, and once it calls, the abstract hand is over while the real one goes on, so
it only checks and calls from there (`engine/crates/blueprint/src/table_play.rs`, module notes).

**Reach, loss a hand and contribution side by side** (both replicates pooled, first 50,000 deals).
Every setting plays S's preflop, so the reach is the same in all of them:

| Cell | Arm | Reached per 100 starting hands | Loss per reached hand (bb): fcpa6 | potbet6 | menu6 | fca6 | Contribution per 100 starting hands (bb): fcpa6 | potbet6 | menu6 | fca6 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `limped` 3+ | M | 9.30 | 0.77 ± 0.05 | 0.34 ± 0.04 | 0.34 ± 0.04 | 0.25 ± 0.04 | 7.14 ± 0.45 | 3.14 ± 0.41 | 3.14 ± 0.36 | 2.32 ± 0.37 |
| `limped` 3+ | L2 | 3.84 | 0.83 ± 0.08 | 0.33 ± 0.07 | 0.27 ± 0.06 | 0.19 ± 0.07 | 3.21 ± 0.32 | 1.28 ± 0.28 | 1.03 ± 0.25 | 0.72 ± 0.25 |
| `limped` 3+ | S | 0 | | | | | | | | |
| All 3+ | M | 13.15 | 1.15 ± 0.06 | 0.64 ± 0.05 | 0.64 ± 0.05 | 0.49 ± 0.05 | 15.14 ± 0.77 | 8.39 ± 0.71 | 8.40 ± 0.67 | 6.38 ± 0.65 |
| All 3+ | L2 | 7.93 | 1.30 ± 0.09 | 0.70 ± 0.08 | 0.63 ± 0.07 | 0.49 ± 0.07 | 10.31 ± 0.68 | 5.56 ± 0.63 | 4.99 ± 0.59 | 3.89 ± 0.57 |
| All 3+ | S | 3.99 | 2.07 ± 0.16 | 1.18 ± 0.15 | 1.22 ± 0.14 | 0.91 ± 0.13 | 8.24 ± 0.63 | 4.72 ± 0.59 | 4.85 ± 0.55 | 3.65 ± 0.52 |

**What this does and doesn't show.** `menu6`, `potbet6` and `fca6` change the attacker's sizes, not
the blueprint. They show how sensitive these blueprints are to those sizes. They do not show that
adding a size to our own menu repairs the leak: a bigger menu also spreads the same training over
more decision points and changes the ranges that get there. That takes a training run. The split
is also taken in one order (the raise's worth with the pot-size first bet there), so an
interaction between the two sizes would sit in the raise's figure.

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
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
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
  zero: a bot that takes one of these lines loses by it. The paired tables (I9) show no
  difference overall: L2 − S −0.63 ± 1.79 and −0.92 ± 1.75, M − S −1.90 ± 1.84 and −0.79 ± 1.82
  bb/100 (seeds 3 and 4); in hands with any of the lines, L2 −0.70 ± 1.23 and −0.72 ± 1.20, M
  −0.46 ± 1.25 and −0.16 ± 1.21. Split by the lines the bots took in S's hand (24 overlapping
  splits a replicate, added after the registration), 2 pass two standard errors with seed 3 and
  5 with seed 4; the largest is in L2's favor (hands with a button limp, +0.14 ± 0.11 and +0.41 ±
  0.11). One sign holds in all four readings: hands where a bot limps UTG and then calls a
  raise (L2 −1.28 ± 0.58 and −0.75 ± 0.56, M −0.92 ± 0.53 and −1.16 ± 0.51), S doing about 1 bb/100
  better. With this many splits that is a hint, not a finding. (An earlier version of this file
  said no split passed two standard errors; that was wrong.)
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
| H1 (frequency, not loss) | c_L2 − c_M in `limped` 3+ in the big blind, three seeds: +0.17 ± 0.15 (z +1.08); frequency +2.21 of +1.96. With seed 4: +0.21 ± 0.13 (z +1.62); +2.20 of +1.89 | **Holds.** L2 does not "fix" |
| Preflop against postflop | X_post / X: L2 4.10 (total), 2.99 (`limped`); M 2.24, 2.68. Seed 4: L2 1.42, 2.35; M 1.95, 2.62 | **Mostly postflop errors in the arm's own limped pots** |
| H2 (menu) | menu6 / fcpa6 in `limped` 3+: L2 0.29, M 0.42. Seed 4: L2 0.34, M 0.47 | **Holds for L2** on seed 3 (bar 1/3), just missed on seed 4; neither for M on both |
| First bet or raise (section 9 of `PREREG.md`) | Shares in `limped` 3+, both replicates: raise 1.00 (M), 0.88 (L2); first bet z +0.0, +1.7 | **The raise carries the edge** for M and L2; the first bet is not shown |
| H3 (excluded lines cheap at the tables, costly per occurrence) | No line is material at the tables; no line has W / f ≥ 20 bb (largest: L2's L08, 11.9; seed 4: 10.9) | **Does not hold as registered.** With every hand taken, L2's L08 is 31.1 ± 5.2 bb a spot hand (seed 4: 27.8 ± 4.4), above 20 (not the registered measure) |
| Translation audit | No exact reading inconsistent; one documented tree loss (L2, L08) | **No bug**; nothing fixed or rerun |

Material lines with seed 3 (W ≥ 1.0 bb/100 at z ≥ 2.5; none by the realized test): S: L02, L05 (U), L06 (UH),
L07 (U), L08 (UH), L10 (U), L14; M: L07, L11, L14; L2: L06 (UH), L07, L08, L11. The U and UH ones
are the environment's (section 4); S's L02 and L14 are small per occurrence (0.2 and 0.3 bb).

## 7. What remains uncertain

- **Lab scale.** 64M iterations on the K10 tables. The crossover shows limps gaining only after
  256M; the loss per hand in limped multiway pots may shrink with training, and the per-line
  figures with it.
- **Two trainings per arm here** (four seeds in item 2's loss per hand). The totals move between
  trainings: L2's overall excess is +1.80 ± 1.36 with seed 3 and +4.41 ± 1.38 with seed 4. The
  limped multiway figures are steadier (section 9). An SE over deals doesn't cover that spread.
- **The worst case is a lower bound.** W is cross-fitted by hand class; on rare spots it loses
  most of the classes (L2's L08). The exploiter here changes only its own preflop at one spot; a
  best response that also changes the opponents' ranges is out of reach.
- **The bots' rates are an approximation.** A bot takes a line with its own range, not every hand,
  and the per-occurrence cost here is measured with the exploiter taking it with every hand, paid
  by five seats of the agent; at a table only one seat is the agent.
- **Whether a size on our own menu repairs the leak.** `menu6` and `potbet6` show which of the
  attacker's sizes the limped multiway excess needs, mostly the pot-size raise. Whether training
  with a pot-size multiway raise, or a 3.5bb isolation size, would remove it is not tested here.
- **What is left without the pot sizes** (M +3.14 ± 0.36, L2 +1.03 ± 0.25 bb/100 under `menu6`, in
  `limped` 3+) comes from sizes the multiway menu has, so it is mostly strategy error:
  undertraining at 64M, the card abstraction or both, not separated here.
- **Card abstraction** is not separated.
- **These figures are one-sided.** fcpa6 plays S's preflop, so it can't show S's own preflop
  weakness. Item 4 (`../lbr6_power/`) finds the same limped multiway weakness with three other lab
  files, and that exploiters with their own preflop find S weaker than M before the flop.

## 8. Disclosures

- **Pre-registration amended before any reading** (a075551): the first text stated that 37% of
  raised lines leave the tree without naming the read rules; with the readings' rules none do.
  The audit tool gained `--read`.
- **Seeds outside the block.** Before registration, a dry test of `tables.py` used seeds 1,316,199
  to 1,316,205 (table i on seed + i, 12 to 60 hands a table, dry files, never read); 1,316,201 to
  1,316,205 lie outside this review's block (unallocated then, now in `lbr6_power`'s, which
  uses them for trainings and for lbr6's deals; the dry test ran the Python table simulator, whose
  deals are its own, so no figure there shares a deal with it). The driver's dry run left the tables
  out so no other seed was used.
- **Added after the registration, reported beside the registered figures:** the paired tables
  split by line (I9's per-line table), the rate of L2's exact off-tree sequence at the tables and
  its best-responder cost, the every-hand cost per occurrence (c) beside W / f, the pot ratios of
  the audit's readings, and the translation classes' examples.
- A first pass over I6's rows (pairing check and figures) was run before the other readings
  finished; nothing was changed after it.

## 9. Second replicates

S_4, M_4 and L2_4 (training seeds 1,316,164, 1,316,165, 1,316,166; same recipe and sha256s in
`results/train.jsonl`), trained because every first reading was done before 21 Dec 12:00 UTC
(`PREREG.md`, section 8) and read with the same steps on the same deals. Reports and figures:
`results/rep4/`. All 122 forced runs pair with their bases (0 unexpected rows), and no exact
reading of the 45,143 observed sequences is inconsistent.

**Item 2.**

| bb/100 | L2, seed 3 | L2, seed 4 | M, seed 3 | M, seed 4 |
| --- | ---: | ---: | ---: | ---: |
| X, all hands | +1.80 ± 1.36 | +4.41 ± 1.38 | +7.09 ± 1.42 | +7.52 ± 1.43 |
| X, `limped` 3+ | +2.72 ± 0.25 | +3.69 ± 0.28 | +7.44 ± 0.42 | +7.15 ± 0.39 |
| X, `limped` 3+, big blind | +1.61 ± 0.18 | +1.93 ± 0.19 | +3.80 ± 0.33 | +3.60 ± 0.30 |
| X, `limp-raised` | +2.07 ± 0.29 | +2.37 ± 0.29 | +3.85 ± 0.49 | +5.12 ± 0.49 |
| f, `limped` 3+ | 3.72% | 4.00% | 9.20% | 9.26% |
| c, `limped` 3+ (bb) | +0.73 ± 0.07 | +0.92 ± 0.07 | +0.81 ± 0.05 | +0.77 ± 0.04 |
| c, `limped` 3+, big blind (bb) | +1.90 ± 0.21 | +2.13 ± 0.21 | +1.88 ± 0.16 | +1.77 ± 0.15 |
| Raise-resized hands | +2.31 ± 0.26 | +2.31 ± 0.27 | +4.58 ± 0.41 | +5.62 ± 0.40 |
| menu6 / fcpa6 (H2) | 0.29 | 0.34 | 0.42 | 0.47 |

c in the big blind, four seeds pooled: L2 2.03 ± 0.11, M 1.82 ± 0.08. Seeds 3 and 4 share their deals,
which the pooled SEs ignore: paired, each arm's SE over those two seeds is about 15% larger, and
the difference's is the same (0.19), because L2 and M share the deals too. H1 isn't affected.

**Item 3**, every line. Env, f, c, W and Realized as in section 4 (Realized: with the bots' own play).
A line "both" is material on both trainings; none is catastrophic on either.

| Line | Arm | Env | f (%) | c, seed 3 (bb) | c, seed 4 (bb) | W, seed 3 (bb/100) | W, seed 4 (bb/100) | W / f, seeds 3 and 4 (bb) | Realized, seeds 3 and 4 (bb/100) | Material |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| L01 limp-utg | S | own | 16.67, 16.67 | −0.02 ± 0.08 | −0.09 ± 0.08 | +2.00 ± 0.88 | +0.65 ± 0.94 | +0.1, +0.0 | −2.26, −2.33 |  |
| L01 limp-utg | M | own | 16.67, 16.67 | −0.05 ± 0.08 | +0.01 ± 0.08 | +2.26 ± 0.96 | −0.36 ± 0.93 | +0.1, −0.0 | −2.58, −2.25 |  |
| L01 limp-utg | L2 | own | 16.67, 16.67 | −0.06 ± 0.08 | +0.03 ± 0.08 | +1.26 ± 0.94 | +2.68 ± 0.91 | +0.1, +0.2 | −2.72, −2.19 | seed 4 only |
| L02 limp-hj | S | own | 13.86, 13.90 | −0.07 ± 0.09 | −0.00 ± 0.09 | +2.49 ± 0.83 | +1.81 ± 0.82 | +0.2, +0.1 | −1.57, −1.50 | seed 3 only |
| L02 limp-hj | M | own | 13.30, 13.25 | −0.03 ± 0.09 | −0.01 ± 0.09 | +0.85 ± 0.86 | +0.39 ± 0.87 | +0.1, +0.0 | −1.50, −1.54 |  |
| L02 limp-hj | L2 | own | 13.82, 13.87 | −0.04 ± 0.09 | +0.12 ± 0.09 | +1.65 ± 0.83 | +1.37 ± 0.90 | +0.1, +0.1 | −1.84, −1.34 |  |
| L03 limp-co | S | own | 10.83, 10.92 | −0.08 ± 0.10 | +0.15 ± 0.10 | −0.49 ± 0.78 | +0.87 ± 0.82 | −0.0, +0.1 | −0.79, −0.76 |  |
| L03 limp-co | M | own | 9.78, 9.73 | +0.04 ± 0.11 | +0.06 ± 0.11 | +0.74 ± 0.75 | +0.04 ± 0.80 | +0.1, +0.0 | −0.94, −0.82 |  |
| L03 limp-co | L2 | own | 10.78, 10.88 | −0.05 ± 0.10 | +0.03 ± 0.11 | −0.03 ± 0.75 | +1.00 ± 0.80 | −0.0, +0.1 | −0.96, −0.91 |  |
| L04 limp-btn | S | own | 7.59, 7.73 | −0.02 ± 0.12 | −0.14 ± 0.12 | +0.02 ± 0.62 | −0.64 ± 0.57 | +0.0, −0.1 | −0.34, −0.42 |  |
| L04 limp-btn | M | own | 6.23, 6.28 | −0.14 ± 0.15 | −0.16 ± 0.15 | +0.84 ± 0.61 | −1.37 ± 0.64 | +0.1, −0.2 | −0.44, −0.46 |  |
| L04 limp-btn | L2 | own | 6.98, 6.99 | −0.05 ± 0.14 | −0.05 ± 0.14 | +0.53 ± 0.71 | −0.44 ± 0.70 | +0.1, −0.1 | −0.40, −0.47 |  |
| L05 overlimp-1 | S | U | 45.26, 45.27 | +0.21 ± 0.08 | +0.45 ± 0.09 | +13.80 ± 2.71 | +19.47 ± 2.96 | +0.3, +0.4 | −2.92, −2.73 | both |
| L05 overlimp-1 | M | own | 10.15, 10.17 | +0.08 ± 0.14 | +0.23 ± 0.13 | +1.42 ± 1.05 | +1.82 ± 0.99 | +0.1, +0.2 | −4.14, −3.59 |  |
| L05 overlimp-1 | L2 | own | 1.72, 1.72 | +0.28 ± 0.33 | +0.21 ± 0.32 | +0.68 ± 0.42 | +0.43 ± 0.42 | +0.4, +0.3 | −3.06, −3.26 |  |
| L06 overlimp-2 | S | UH | 32.50, 32.57 | −0.07 ± 0.14 | +0.06 ± 0.14 | +23.52 ± 3.20 | +26.55 ± 3.08 | +0.7, +0.8 | −1.61, −1.42 | both |
| L06 overlimp-2 | M | own | 0.34, 0.40 | −4.04 ± 1.11 | −1.88 ± 1.08 | −0.08 ± 0.25 | −0.70 ± 0.30 | −0.2, −1.8 | −3.67, −3.27 |  |
| L06 overlimp-2 | L2 | UH | 32.50, 32.42 | −0.02 ± 0.15 | +0.20 ± 0.14 | +32.69 ± 3.27 | +35.44 ± 3.25 | +1.0, +1.1 | −1.52, −1.34 | both |
| L07 complete-1 | S | U | 11.61, 11.63 | +1.65 ± 0.14 | +1.61 ± 0.14 | +16.09 ± 1.41 | +14.37 ± 1.41 | +1.4, +1.2 | −0.26, −0.42 | both |
| L07 complete-1 | M | own | 4.70, 4.67 | +1.25 ± 0.17 | +1.17 ± 0.17 | +4.94 ± 0.65 | +4.87 ± 0.65 | +1.1, +1.0 | −0.26, −0.32 | both |
| L07 complete-1 | L2 | own | 2.24, 2.27 | +1.30 ± 0.24 | +1.20 ± 0.22 | +2.39 ± 0.46 | +2.17 ± 0.44 | +1.1, +1.0 | −0.28, −0.11 | both |
| L08 complete-2 | S | UH | 15.05, 15.16 | +0.97 ± 0.17 | +1.13 ± 0.17 | +17.89 ± 2.07 | +18.68 ± 2.03 | +1.2, +1.2 | −1.02, −1.03 | both |
| L08 complete-2 | M | own | 0.65, 0.67 | +1.23 ± 0.59 | +1.38 ± 0.64 | +0.35 ± 0.28 | +0.70 ± 0.34 | +0.5, +1.0 | −0.70, −1.29 |  |
| L08 complete-2 | L2 | own | 0.17, 0.21 | +31.10 ± 5.19 | +27.77 ± 4.44 | +2.07 ± 0.57 | +2.35 ± 0.61 | +11.9, +10.9 | −0.12, −0.75 | both |
| L09 bbcheck | S | U | 13.50, 13.50 | −0.11 ± 0.05 | −0.06 ± 0.05 | +0.55 ± 0.34 | +0.05 ± 0.36 | +0.0, +0.0 | −0.68, −0.40 |  |
| L09 bbcheck | M | own | 4.88, 4.89 | +0.02 ± 0.08 | −0.00 ± 0.08 | +0.19 ± 0.24 | −0.36 ± 0.22 | +0.0, −0.1 | −0.17, −0.66 |  |
| L09 bbcheck | L2 | own | 2.16, 2.21 | +0.05 ± 0.13 | +0.31 ± 0.13 | −0.23 ± 0.16 | +0.45 ± 0.22 | −0.1, +0.2 | −0.27, −0.39 |  |
| L10 iso-4 | S | U | 75.53, 75.47 | −0.73 ± 0.06 | −0.68 ± 0.06 | +9.13 ± 2.46 | +5.31 ± 2.71 | +0.1, +0.1 | −2.14, −2.10 | seed 3 only |
| L10 iso-4 | M | own | 20.72, 20.80 | −0.49 ± 0.14 | −0.57 ± 0.14 | −1.54 ± 1.67 | −1.16 ± 1.80 | −0.1, −0.1 | −4.67, −4.84 |  |
| L10 iso-4 | L2 | own | 6.30, 6.42 | +0.52 ± 0.24 | +0.12 ± 0.24 | +1.18 ± 1.11 | +1.48 ± 1.10 | +0.2, +0.2 | −2.49, −2.86 |  |
| L11 iso-8 | S | | not reachable | | | | | | | |
| L11 iso-8 | M | own | 20.72, 20.80 | +1.07 ± 0.20 | +1.06 ± 0.20 | +19.86 ± 2.94 | +16.41 ± 3.16 | +1.0, +0.8 | −0.00, −0.00 | both |
| L11 iso-8 | L2 | own | 6.30, 6.42 | +2.77 ± 0.32 | +2.72 ± 0.32 | +12.64 ± 1.67 | +14.02 ± 1.68 | +2.0, +2.2 | −0.00, −0.00 | both |
| L12 limp-utg+call | S | own | 16.67, 16.67 | +0.03 ± 0.10 | −0.08 ± 0.10 | +0.17 ± 1.16 | +1.02 ± 1.14 | +0.0, +0.1 | −0.37, −0.37 |  |
| L12 limp-utg+call | M | own | 16.67, 16.67 | −0.66 ± 0.10 | −0.52 ± 0.10 | −1.69 ± 1.02 | −3.85 ± 1.01 | −0.1, −0.2 | −0.67, −0.58 |  |
| L12 limp-utg+call | L2 | own | 16.67, 16.67 | +0.05 ± 0.10 | +0.16 ± 0.10 | +1.75 ± 1.16 | +1.96 ± 1.17 | +0.1, +0.1 | −0.40, −0.33 |  |
| L13 limp-utg+raise-3 | S | own | 16.67, 16.67 | −0.38 ± 0.10 | −0.65 ± 0.11 | −2.10 ± 1.05 | −1.77 ± 1.08 | −0.1, −0.1 | −0.00, −0.00 |  |
| L13 limp-utg+raise-3 | M | own | 16.67, 16.67 | −1.27 ± 0.11 | −1.05 ± 0.11 | −3.45 ± 0.88 | −4.56 ± 0.95 | −0.2, −0.3 | −0.00, −0.00 |  |
| L13 limp-utg+raise-3 | L2 | own | 16.67, 16.67 | −0.61 ± 0.10 | −0.52 ± 0.10 | −2.86 ± 0.99 | −1.67 ± 1.08 | −0.2, −0.1 | −0.00, −0.00 |  |
| L14 limp-co+call | S | own | 10.83, 10.92 | +0.43 ± 0.12 | +0.56 ± 0.12 | +3.30 ± 1.04 | +3.25 ± 1.03 | +0.3, +0.3 | −0.10, −0.09 | both |
| L14 limp-co+call | M | own | 9.78, 9.73 | +0.32 ± 0.13 | +0.23 ± 0.13 | +2.45 ± 0.94 | +0.52 ± 0.94 | +0.3, +0.1 | −0.14, −0.13 | seed 3 only |
| L14 limp-co+call | L2 | own | 10.78, 10.88 | +0.24 ± 0.12 | +0.22 ± 0.12 | +1.86 ± 0.96 | +1.57 ± 0.97 | +0.2, +0.1 | −0.14, −0.15 |  |
| L15 limp-co+raise-3 | S | own | 10.83, 10.92 | −0.39 ± 0.13 | −0.30 ± 0.13 | −1.45 ± 0.91 | −1.91 ± 0.90 | −0.1, −0.2 | −0.00, −0.00 |  |
| L15 limp-co+raise-3 | M | own | 9.78, 9.73 | −0.72 ± 0.14 | −0.58 ± 0.14 | −2.80 ± 0.87 | −2.56 ± 0.87 | −0.3, −0.3 | −0.00, −0.00 |  |
| L15 limp-co+raise-3 | L2 | own | 10.78, 10.88 | −0.49 ± 0.13 | −0.55 ± 0.13 | −2.76 ± 0.86 | −2.56 ± 0.92 | −0.3, −0.2 | −0.00, −0.00 |  |

What repeats: S's L05, L06, L07, L08 (all where the opponents limp with every hand) and L14; M's
L07 and L11; L2's L06 (UH), L07, L08 and L11. What doesn't: S's L02 and L10, M's L14 and L2's L01, each
small per occurrence (0.3 bb or less by W / f). L2's one tree gap repeats at the same size. No line is
material at the tables on either training.

**The interruptions.** The second replicates' readings stopped three times and resumed each time at
the first step without a report. The step cut off had written no report and was run again from
its start with the same seed. The figures were computed once, after every step was done; before that,
checking progress showed a few raw win rates in the step log (`results/rep4/steps.jsonl`), which
changed nothing.

| Stopped (UTC) | Resumed (UTC) | Cause | Step cut off |
| --- | --- | --- | --- |
| 20 Dec 06:51 | 22 Dec 18:05 | The weekly usage limit stopped the session until 22 Dec 18:00 | M, L03, fcpa6 |
| 22 Dec 18:10 | 22 Dec 19:10 | The container was restarted while the session was idle | M, L05, fcpa6 |
| 22 Dec 20:09 | 22 Dec 20:11 | The container was restarted | S in UH, base, fcpa6 |

## 10. Files, reproduction and cost

| File | What |
| --- | --- |
| `PREREG.md` | The registration |
| `specs/`, `train.py` | The trainings; `results/train.jsonl` their times and sha256s |
| `readings.py` | I1 to I11 in order (`--dry` tests it; `--rep 4` reads the second replicates) |
| `menu_split.py` | First bet against raise (`potbet6`); `results/menu_split.{json,txt}` |
| `analyze.py` | The figures; `results/analysis.{json,txt}`, `results/analysis_tables.{json,txt}` |
| `tables.py` | The tuning-table runs (I9, I10) with each hand's preflop sequence |
| `results/audit/` | The audit (`observed-100.json.gz` gzipped) |
| `results/rep4/` | The second replicates' reports and `analysis.{json,txt}` |
| `results/i3` to `results/i11` | lbr6's and the self-play reports; the per-hand rows stay outside the repository |

```
python3 train.py --k10 K10 --work WORK                                   # 3.7 hours on 4 cores
python3 readings.py --k10 K10 --work WORK --raw RAW                      # 4.0 hours
python3 analyze.py --raw RAW                                             # 3 minutes
python3 readings.py --k10 K10 --work WORK4 --raw RAW4 --rep 4            # 4.2 hours
python3 analyze.py --raw RAW4 --results results/rep4 --seed 4 --pool 3=results/analysis.json
python3 readings.py --k10 K10 --work WORK --raw RAW --only-potbet6 --lbr6 LBR6   # and --rep 4: 10 minutes
python3 menu_split.py --rep 3=RAW --rep 4=RAW4
```

Training: 3.66 hours of wall time (31.7 to 43.2 minutes a stage). Readings: 4.02 hours (I6 2.73,
wide-T 0.27, paired tables 0.26, counts 0.20, I3 to I5 0.44, the rest 0.12). Cost: $0.
