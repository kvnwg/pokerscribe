# After S_pf's reading: the plan for each outcome (draft, 7 Dec 2026)

S1b - 1 for Manager Fred, written while S_pf's T finishes (Kevin's go-ahead, 7 Dec). $0 only:
nothing here is launched. Every paid run below needs Kevin's cap first, and none runs before his
answer to the S1b.0 decision note. bb/100 throughout, ± one standard error.

## Kevin's decisions (7 Dec 2026, on the manager's recommendation)

- **Approved as proposed below**: the selection rule as ROADMAP 4.2 writes it with a transfer
  factor of 0.5; Te 20 for S1b.0's LBR6-wide-T guard; 3 runs an arm (LBR6-wide-T, 6,000 deals)
  when two trainings are compared.
- **Go**: option 2's smaller free check, both bigger preflop menus trained to 128M at lab scale
  ($0) and read at the tables as at 32M and 64M (`../../preflop/T128.md`).
- **On hold, no change**: option 1 (the full S1b run), option B ($16) and option 3 (no gate
  changes). Nothing paid.

## Where S1b.0 stands

- R0-P (Mark 3 + N) loses to B0 by 18.3 ± 2.5 on the training tables. S1b's table condition
  needs about +1.5, so a candidate must add about 19.8 (ROADMAP 4.2, "Before any paid S1b step").
- (b), S on lab_n: +13.44 ± 2.14 at the tables, LBR6-wide-T -170.37 ± 7.15 (#218). At the
  proposed transfer factor 0.5 that projects R0-P to about -11.6; at 1.0, about -4.9. Short of
  +1.5 either way, so the comparison goes to Kevin (the decision note), whatever S_pf reads.
- S_pf adds at most what its Δ_T over S adds (times the factor). Under 3(a) the preflop search
  moved the tables by under 2% of hands, so it is unlikely to close a 6.4 to 13.1 gap alone.

## The outcomes (PREREG_PF.md, "Reading", read once)

| Outcome | Defined by | Under the registration |
| --- | --- | --- |
| **Pass** | items 1 and 2 hold | S_pf is the (b) searcher worth carrying forward (manager's call) |
| **Fail** | item 2 fails (pooled or a table past its bar), or Δ_E ≥ 0 | not carried forward |
| **Inconclusive** | item 2 holds, Δ_E < 0 but Δ_E + 2.5 SE ≥ 0 (or the preflop total over fcpa doesn't fall) | not carried forward; the category only labels what a new test could ask |

Item 3 (a postflop street up by more than 5) goes to the manager under any outcome. Nothing is
re-read: any further test is a new registration on fresh seeds (`s1b0-b-lab-n-pfsearch`'s split,
1,301,558 to 1,301,565, or new ones), never pooled with this run.

## Pass

- **Objective**: before S_pf replaces S in S1b, see the per-table losses option A can't
  (3(a)'s nits -2.3 ± 0.7 and tags -1.7 ± 0.8; option A's bar sees only 4 to 7 there).
- **Method (option B, PREREG_PF.md)**: `compare.py S_pf --base S` at 60,000 hands a table on the
  seven training tables (never the held-out ones), fresh seeds. Both arms search postflop, about
  4.4 core-seconds a hand: about 510 core-hours. E, A and speed stay option A's. Reading: each
  table Δ_t + 2.45 SE_t ≥ 0 (as item 2), pooled Δ + 1.96 SE ≥ 0.
- **Where**: (i) the rented machine, about 10 hours of one c4a-highcpu-64 Spot at $1.51 an hour:
  **$16 central, $20 slow; cap $20**. (ii) Or $0 in a 4-core container: about 128 hours (5.3
  days) at four shards at once, longer if memory allows fewer (option A's stations shards, one
  searcher each, peaked near 7.3 GB against the 14.3 GB limit; option B's carry two).
- **Free check (safeguard 2)**: 1,200 hands a table of the same comparison in the container ($0,
  about 10 core-hours), against every training table: the cost a hand, illegal actions, fallbacks,
  the preflop counts and off-tree shares, any table losing by more than 3 SE. Stops for the
  manager before any paid hand.
- **Dry run**: the job (`tools/s1b_b/job.py`) needs S_pf's agents and the pfleaf added (a changed
  pipeline), so a dry run on the rented machine's image comes first, as (b)'s did.
- **Trade-offs (safeguard 1)**, measured on 9 Dec 2026 at $0 (`tradeoffs/results/README.md`,
  #230; the preflop search on lab_t with the blueprint after the flop, not S_pf itself; c is the
  current setting's cost, positive when the alternative does better; bound c + 2.5 SE).
  **Kevin's decision (9 Dec 2026, on the manager's recommendation): S_pf is adopted with p1, p3
  and p5 at their current settings; P1l (both players pick the continuations) is not adopted**:
  its table gain (+0.76 ± 0.14) comes with more loss to LBR6-wide-T, and resistance to
  exploitation ranks above it. The figures he decided on:
  - p1, the preflop search's heads-up defaults: **not under the 2 bb/100 line**, one measured
    cost: both players picking the flop's continuations does better at the tables, pooled
    +0.76 ± 0.14 (mixed +1.54 ± 0.42; worst bound +2.58), but LBR6-wide-T wins +4.96 ± 2.24 more
    against it beside the leaf draw; the trigger, the precision and the average played cost
    nothing measurable (pooled -0.53 ± 0.09, -0.26 ± 0.07, -0.19 ± 0.08; worst bounds +0.36 to
    +0.56).
  - p3, the pfleaf from 20,000 flop deals: **no measured cost** (80,000 deals, pooled +0.12 ± 0.14;
    bound +0.48 pooled, +2.08 at maniacs, over the line by resolution only: a redraw of 20,000
    reaches +2.11).
  - p5, the blueprint's preflop ranges in the solve: **under the line** (pooled +0.09 ± 0.04,
    worst bound +0.99); one flag at maniacs, +0.52 ± 0.19, about chance's share of 56 readings;
    a 2% floor is worse against LBR6-wide-T (-2.77 ± 0.89).
  p4 (option A's blind spot at nits and tags) is what option B removes (passed, #233). p2 (pots of three or
  more stay translated, 59% of the off-menu preflop decisions) is E's residual preflop over
  fcpa, reported.
- **Note for any future E reading**: the draw of the preflop leaf tables (the pfleaf's seed)
  moves LBR6-wide-T against the preflop search by **about 21 bb/100** (20.89 ± 2.55, the same
  build on two seeds, `tradeoffs/results/README.md`), about seven times E's SE, while the tables
  don't move (+0.14 ± 0.15). An E figure for a preflop-search agent on one pfleaf draw carries
  that spread beside its SE; a difference of that order between two such agents may be the draw.
- **Coverage (safeguard 3)**: the seven tables play their own sizes, off S_pf's menu, and trigger
  the preflop search; LBR6-wide-T (option A's E) meets bets off the menu by design.
- **Independent review (safeguard 4)**: yes if paid ($16 central is over $10), and Kevin's
  approval (over $5). None if run at $0.
- **Then**: S_pf's expected gain (its Δ_T over S, times the factor) joins (b)'s in the decision
  note's projection; S1b's own plan names S_pf as the searcher.

## Fail

- S stays (b)'s searcher; S_pf is reported with its figures and not carried forward.
- No paid run. The preflop leak stays open for other fixes, as proposals for Kevin only: the
  bigger menus (the decision note's option 2), or a multiway preflop search (not built; the 59%
  of off-menu preflop decisions in pots of three or more).
- If the failure is one table (nits or tags) with the pool positive, it is written down as 3(a)'s
  pattern repeating; no table-specific fix is proposed, since it would be tuned on the training
  tables.

## Inconclusive

- Not carried forward under the registration. To Kevin, as an option: **a new registration**
  that asks the open question with more power, never a re-read:
  - E on 12,000 fresh deals for both S and S_pf, since Δ_E pairs them by deal (about 220
    core-hours: about 55 container-hours at $0, or about 3.8 hours rented, about $6 central;
    over $5, so Kevin's approval, after a dry run of the changed pipeline); or
  - option B as above, if it is the tables that are unclear.
- Free check, trade-offs, coverage and review as under Pass.

## After Kevin's answer to the decision note (any outcome)

1. **Continue S1b as planned** (with S, or S_pf if it passed): the S1b plan (calibration, the
   full training, its gate) comes back as its own brief with a cap, the four safeguards and an
   independent review (about $67 to $89 central, over $10). The B0 projection would likely fail
   the table condition; the run still gives the first full-scale six-max file with search and a
   measured transfer factor.
2. **Change what we train** (the bigger menus): first the free check, one more doubling to 128M
   for each menu ($0, about 2.3 hours of training each plus about 2 hours at the tables), read
   against the 64M figures (-6.8 ± 0.9 and -7.3 ± 0.8). If the loss keeps shrinking, 207M and
   167M (about 3.8 and 3.1 hours each, $0). Comparing trainings is case B: E1b's counts below.
3. **Re-aim the comparison**: $0; a gate change that is Kevin's to make (held-out tables, a lower
   table bar, or exploitability as the anchor).

## Proposals for Kevin (to fix before S1b.0 ranks anything)

- **(b)'s selection rule** (ROADMAP 4.2, section 13 item 23): adopt as written. The statistic is
  the lab paired match against the lab R0 on the seven training tables and LBR6-wide-T. Its one-sided
  p values are read with Benjamini-Hochberg at q = 0.10 across S1b.0's candidates. The transfer
  factor is **0.5** for every lab-scale result and 1.0 for what is measured on Mark 3 itself.
  The cost is the full run with its gate. (b)'s p values (p_T 1.7 × 10^-10; p_E under 10^-100)
  survive at any family size S1b.0 has.
- **Te for S1b.0's LBR6-wide-T guard**: **20**, the value Kevin decided for S1b's wide-T and
  wide-H (3 Dec, decided item 5). (b)'s guard used 20 provisionally. E1b puts wide-T's
  between-training spread at 3.8 (0 to 14) at 6,000 deals, so a Te of 20 is about five times
  that spread: a robustness loss that big is not one training's noise.
- **E1b's counts for S1b.0's comparisons of trainings** (case B, `EVALUATION.md`; #219): for 80%
  power at one-sided α 0.025, **3 runs an arm** at LBR6-wide-T 6,000 deals for a 20 bb/100
  difference (10 at the spread's upper end); 3 runs an arm for BR6 at 4.2 and fcpa6 at 5; 4 (23
  at the upper end) at the tables for 5; 4 (7) for the arena at 1. A play-time component on one
  file, such as (b) or S_pf, is case A: one training, its spread entering through the transfer
  factor. Option 2's menus would be case B: 3 to 4 runs an arm, each arm trained to its own size,
  tens of container-hours at $0; planned in its own brief if Kevin picks it.

## Spend

The manager's spend line (`MANAGER.md`) is the record. Option A cost $0 (this container). Nothing
above spends before Kevin's cap; option B would be the only paid step under any outcome of this
reading, at $16 central (cap $20), and only on a pass.
