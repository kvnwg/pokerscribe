# S1b.0 for Kevin: no candidate clears the bar against B0 yet

S1b - 1 for Manager Fred, 7 Dec 2026. One page. Figures are bb/100 (big blinds won per 100
hands), ± one standard error. Everything here was measured at $0.

## Where we stand

- **The starting point.** Our best six-max blueprint (R0-P: Mark 3 with the never-all-in read,
  P off as you decided) loses to B0 by **18.3 ± 2.5** at the seven training tables (your Mac,
  4 Dec), and by 14.9 ± 3.5 at the four held-out tables (reported only).
- **The bar.** Before money goes into S1b, the rule (ROADMAP 4.2) asks that the best candidate's
  projected result against B0 reach about **+1.5**. A candidate must therefore add about **19.8**.
- **The projection** = what a candidate gains in the small lab version × a transfer factor
  (proposed 0.5, since full-scale gains are usually smaller; you haven't fixed it yet).

## What each candidate measured (lab scale)

| Candidate | At the training tables | How exploitable (lower is better) | Projected gain at 0.5 (at 1.0) |
| --- | --- | --- | --- |
| (b) search on every decision after the flop | **+13.4 ± 2.1** (every table gains) | falls by 170 ± 7 | +6.7 (+13.4) |
| (b) plus search before the flop in two-player pots (S_pf, new) | **+13.2 ± 2.2**: the same as (b) | falls a further **85 ± 7** (to a third of (b)'s figure) | +6.6 (+13.2) |
| (c) more bet sizes before the flop (two versions, 64M) | -6.8 ± 0.9 and -7.3 ± 0.8 | falls by 96 and 69 | negative now; the loss shrinks with training |
| (c) measured on Mark 3's own tree | 0.12 ± 0.03 | | about +0.1 |
| (d) finer card groupings, measured on Mark 3 | 0.26 ± 0.06 | | about +0.3 |
| (a) better handling of limps (#220, 180M) | +0.75 ± 0.78, inconclusive; at most about +3.0 | | at most +1.5 (+3.0) |

**S_pf, read today.** Searching before the flop fixes the main hole our exploit test found in
(b): it was beating (b) mostly with small re-raises before the flop (worth 74 bb/100 to it;
against S_pf, 2). At the tables S_pf neither gains nor loses against (b) (-0.2 ± 0.9 pooled).
Two small tables (the tight "nits" -2.7 ± 1.6 and "tags" -2.1 ± 2.6) lean the same way as in an
earlier test; this run is too small to see a loss that size. A bigger check (option B below)
would.

**The sum.** Counting S_pf at 0.5 and adding everything else at its most, R0-P moves from -18.3
to about **-9.8**. Even at a transfer factor of 1.0 it reaches about **-1.7**, still short of
+1.5. These lab gains may not add up or carry over to full scale, so this is a rough projection,
not a measurement. Two trainings of the same lab blueprint differ by about 1 bb/100 at the
tables (#219), so the gains above are real lab effects, not training noise.

## Options (your call; costs are estimates)

1. **Continue S1b as planned**, with S_pf as the searcher. Cost: about $67 to $89 of the $100,
   plus search at the gate. The B0 table condition would likely fail by the projection above;
   the run would still give the first full-scale six-max blueprint with search, and a measured
   transfer factor. Before adopting S_pf, **option B**: S_pf against (b) at 60,000 hands a table
   to see the small table losses, about **$16 (cap $20)** on a rented machine, or about 5 days
   at $0 in a container. Four of S_pf's choices need your yes before it is adopted: three
   settings whose cost is unknown (set for heads-up play, not tuned for six players), and the
   small-table blind spot that option B removes.
2. **Change what we train.** The bigger bet menus lose at the tables at 64M, but the loss
   shrinks with training (by 6.2 and 6.7 from 32M to 64M). At equal training per decision they
   lose about what the plain lab file does, so they may stop losing at about **207M and 167M**.
   *Option, not a plan:* train both that far at lab scale, $0 in a container, about 3.8 and 3.1
   hours plus about 2 hours at the tables each. *A smaller free check first:* one more doubling
   to 128M (about 2.3 hours each) shows whether the loss keeps shrinking. A full-scale bigger
   menu makes the tree 2.6 to 3.2 times larger, so its full run costs more than S1b's estimate
   and may not fit the $100.
3. **Re-aim the comparison.** The training tables are B0's own tuning tables, so the bar leans
   against any new agent. You could judge S1b on the held-out tables (R0-P -14.9 there), lower
   the +1.5 table bar, or replace B0 with exploitability as the anchor. $0, but it changes a
   gate you approved.

**Also for you to fix** (proposals in `runs/s1b/b_lab/pf/NEXT.md`): the selection rule as
written in ROADMAP 4.2 with a transfer factor of 0.5; an exploitability limit of 20 for these
lab comparisons, the value you chose for S1b itself; and three trainings per side when two ways
of training are compared.

No paid S1b step runs before your answer.
