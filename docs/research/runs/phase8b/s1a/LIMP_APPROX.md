# S1a: cheap approximate limp handling, Stage 1 (3 Dec 2026)

For Manager Fred, on Kevin's decision of 3 Dec 2026: full limp support stays off for the next
major training run, and the task is a third option, cheap approximate limp handling that
captures most of the benefit without expanding the blueprint much. Pre-registered in
`docs/research/experiments.md` ("S1a: cheap approximate limp handling, pre-registered"),
before any evaluation run. $0, this container's 4 cores; nothing is promoted, tuned or made a
default, and every new option is off by default. Opponents: the seven training tables, the
arena's bots and LBR6-wide-T; never the held-out tables. Scripts and records:
`limps_approx/`. Figures are bb/100 over all hands, the training tables pooled as the mean of
the tables, deck-clustered SEs, unless a table says otherwise.

## In short

- **The distortion is real** (section 2). Reading a limp as the 2.5bb open reads the pot at 2.2
  to 2.4 times its size, the SPR at under half the real one, and the limper's range wrong both
  ways.
- **At the training tables it costs no measurable EV at equal training** (section 3).
  - The limp tree trained 4 times longer than S64 (M180) wins in limped hands: P1
    +2.80 ± 0.65 over both deal sets, material.
  - At equal iterations it doesn't beat S's tree: P2, M180 against S180, is -0.16 ± 0.84.
  - S's own tree, trained the same 116M further, gains as much in limped hands: +3.28 ± 0.71,
    G +2.78 ± 0.79. So P1 is S64's undertraining, not the limp structure.
  - Rule 3 reads "undertraining" (the curve is UP, +3.05 a doubling), but it is the
    undertraining of both trees.
- **In the arena the limp tree does gain** (section 7). Against `call`, which limps every hand,
  and the loose mixes, M180 beats S180 by +22.5 ± 9.1 (unpaired), and the router gets
  +16.6 ± 9.4 over S64. That repeats #153's and E's lead at 45M.
- **No approximation captures most of P1** (rule 5, section 4). `limp-hu`, a read rule with
  zero memory, is the one material gain: +0.42 ± 0.05, repeated at +0.46 ± 0.05. It is small,
  and LBR6 never tested it.
- **The upper bound at lab scale** (rule 4): +4.44 bb/100 (+4.78 on the repeat). An exploit of
  the first decision facing a limp gets +8.84 ± 0.91, mostly at fish247 (section 5); that is
  opponent modelling.
- **Training noise is the size of the effect** (section 6). A second training of #153's pair
  moved class A by +3.16 ± 1.45 (material). #153's "limps cost EV at equal compute" (G -3.91,
  z -3.4) is -1.05 on the second training.
- **Kevin's Mac** (section 13): Mark 3 over S at full scale, G +2.91 ± 1.97, within noise. The
  lab's S180 over S64 is the same size, +2.78 ± 0.79, and material.
- **Stage 2, held** (section 12). By the rules, (b) a coarse k5 patch and (c) second
  trainings apply: about 17.5 container-hours, $0. I recommend (c) first, and (b) only if (c)
  finds a value at equal iterations; that scope choice is Kevin's.

## 1. What was built (each off by default)

- **`route:BASE;PATCH[;SCOPE]`** (`blueprint::route`, in the Python bindings, the arena and
  LBR6): two table strategy files of one game. At each decision the patch answers if a player
  other than the small blind called the big blind before any raise and before the player to act
  first moved, and the scope admits the decision; otherwise the base answers. Scopes: `all`;
  `pre` (decisions before the flop); `post` (from the flop on); `one` (exactly one limper);
  `hupost` (from the flop on, in a pot that reached it with two players and no raise). Range
  queries route the same way, by public information only, so LBR6 and search read the router as
  it plays. Tests: `engine/crates/blueprint/tests/limps_approx.rs` (the patch answers exactly in
  each scope's spots and the base everywhere else, bit for bit, in play and in range queries).
- **`read=limp-hu`** (`ReadRules::limp_hu`): on a tree where only the small blind may limp, a
  pot that reached the flop with two players after one limp by another seat (nobody raising, the
  small blind folded) is read after the flop as the tree's own limped pot, the small blind's
  complete and the big blind's check; the real big blind takes the abstract small blind's seat
  and the limper the abstract big blind's. Zero memory. Tests: everywhere else the reading and
  play are the default's bit for bit; the first decision after the flop is the tree's own limped
  flop; play and the range interface agree; on a tree with limps the rule changes nothing.
- **`Strategy.reading(state)`** in the bindings: the abstract node and line a table file reads a
  state as.
- **Scripts** (`limps_approx/`): `approx_tables.py` (#153's `limp_tables.py` with route names,
  more tags, the forced first actions of B and the audit hook), `audit.py`, `analyze.py`,
  `run_stage1.sh` (every step in the pre-registered order, restartable).

Smoke test on two tiny files before the runs (600 hands, `mixed`): the router's per-hand values
equal the full patch file's in class A and are exactly zero in class B; the forced sizes match a
hand-worked case (one limper: `iso1` to 4.5bb, `iso2` to 8bb); LBR6 and the arena accept both
new names. The Rust workspace's 761 tests pass.

## 2. Question 1: what reading a limp as the open distorts (A)

S64 alone at the seven training tables, 20,004 hands a table, seeds 1,301,211 to 1,301,217 (the
deals of C and D). Descriptive; no decision rule. `results/a_audit_summary.json`.

**How each real action before the flop is read.** A limp is read as the 2.5bb open; a second
limp as a cold call of that open; the big blind's check behind limpers as a call of it; the
small blind's complete as a call of it; an isolation raise over a limp as a 3-bet to 7.5bb, and
the limper's call of it as a call of a 3-bet. Every table shows the same mapping; it is the
tree's translation, not a choice.

**The pot, the stacks and the players at the flop** (S64's first decision there in a class-A
hand; medians; "off the tree" is the share of those flops where the reading had left the tree):

| Table | Class-A flops | Real pot (bb) | Read as | Ratio | Real SPR | Read as | Ratio | Off the tree |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| mixed | 809 | 3.50 | 7.50 | 2.20 | 28.3 | 13.0 | 0.45 | 1.1% |
| stations | 3,000 | 4.00 | 10.00 | 2.33 | 24.8 | 9.8 | 0.42 | 0.2% |
| nits | 313 | 2.50 | 5.50 | 2.20 | 39.6 | 17.7 | 0.45 | 0.3% |
| tags | 257 | 2.50 | 5.50 | 2.20 | 39.6 | 17.7 | 0.45 | 1.2% |
| lags | 382 | 3.00 | 7.50 | 2.20 | 33.0 | 13.0 | 0.45 | 3.9% |
| maniacs | 303 | 8.92 | 12.50 | 2.20 | 10.8 | 7.8 | 0.44 | 18.5% |
| fish247 | 2,928 | 3.50 | 8.00 | 2.29 | 28.3 | 12.2 | 0.43 | 0.3% |

The players in are read right (2.2 to 4.4 on average, the same both ways). The pot is read at
2.2 to 2.36 times its size and so the stack-to-pot ratio at 0.42 to 0.45 of the real one, with
one, two or three limpers alike.

**The first limper's range at the flop**: the range S64's own strategy gives that seat along the
abstract line (each of the 169 classes' chance of the seat's abstract actions before the flop,
times its combos; card removal ignored) against the limper's real cards. The last column is
what sampling alone gives (as many classes drawn from the believed range itself, 200 draws;
added after the pre-registration as a reporting aid, since with few hands the TVD over 169
classes is mostly sampling).

| Table | Limpers seen at the flop | Mean percentile believed | Real | Top 15% believed | Real | TVD | Sampling alone (mean, 95th) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| mixed | 705 | 0.212 | 0.339 | 53% | 13% | 0.64 | 0.14, 0.15 |
| stations | 2,800 | 0.197 | 0.277 | 57% | 18% | 0.63 | 0.07, 0.08 |
| nits | 296 | 0.223 | 0.125 | 50% | 100% | 0.92 | 0.22, 0.24 |
| tags | 236 | 0.227 | 0.198 | 49% | 0% | 0.96 | 0.24, 0.27 |
| lags | 284 | 0.219 | 0.310 | 51% | 0% | 0.91 | 0.22, 0.25 |
| maniacs | 114 | 0.207 | 0.519 | 54% | 0% | 0.94 | 0.33, 0.36 |
| fish247 | 2,741 | 0.203 | 0.220 | 55% | 30% | 0.55 | 0.07, 0.08 |

By the limper's position, pooled over the tables (hand-weighted): S64 believes UTG's limp is
the strongest (mean percentile 0.17, 65% in the top 15%) and the button's the weakest (0.30,
33%), as an open would be; the real limpers are alike from every seat (0.25 to 0.26, 24 to
26% in the top 15%).

So the misreading runs both ways: at mixed, stations, lags and maniacs the limpers are much
weaker than S64 believes (S64 gives a limper an opening range); at nits every limper is in the
top 15% (they limp-trap) and S64 believes half of them are; at tags the limpers sit just below
the top 15%. Everywhere the distance is three to nine times what sampling gives.

**S64's class-A result by how the hand ended** (share of class-A hands, its own result in bb a
hand; descriptive, luck included): at stations and fish247, 87% and 79% of class-A hands go to a
showdown, where S64 loses 0.61 and 0.52 bb a hand, and wins in the few that end earlier; at
maniacs, 11% reach a showdown at -6.24 bb a hand. These are S64's raw results, not a contrast:
whether the distortions cost EV is what C, D and B measure.

## 3. Question 5: undertrained or inherently worse? (C)

S64 is the base. M was trained once (training seed 1, four threads), with checkpoints read at
45M, 64M and 180M. Each file plays the base at the seven training tables: 20,004 hands a table,
seeds 1,301,211 to 1,301,217, the same deals throughout. The twin tables replace every bot's
limp with a fold (M45 and M180). All figures are bb/100 over all hands, pooled as the mean of
the tables.

| M_t against S64 | T | A (g(t)) | B | G (A minus the twin's A, paired) | Twin's A |
| --- | --- | --- | --- | --- | --- |
| M45 | -5.39 ± 1.43 | -3.57 ± 0.98 | -1.82 ± 1.04 | -3.06 ± 1.09 | -0.51 ± 0.47 |
| M64 | -2.35 ± 1.38 | -1.80 ± 0.95 | -0.55 ± 1.01 | not run (no twin at 64M) | |
| M180 | +3.91 ± 1.34 | **+2.60 ± 0.94** | +1.31 ± 0.95 | **+2.96 ± 1.04** | -0.37 ± 0.44 |

**Rule 1 (the curve): UP.**
- Δ = g(180M) - g(45M) = +6.17 ± 0.84 (95% [+4.52, +7.81]).
- **Rule 3 reads undertraining.** The fit of g against log2(t / 45M) gains +3.05 ± 0.42 a
  doubling and crosses zero at 99M iterations. Its 95% interval is 67M to 147M, by test
  inversion (Fieller).
- **What that means for #153.** Its reading at 45M, "no EV lost to limps at equal compute", was
  a reading of an undertrained limp tree: g(45M) here is -3.57, and #153's was -4.85.

**Rule 2 (material): P1 = A(M180 against S64) = +2.60 ± 0.94, z +2.77.**
- The first half holds. The repeat on fresh deals has the same sign at +3.00 ± 0.91 (z 3.30), so **P1 is material**.
- G(M180) = +2.96 ± 1.04, z +2.84. M180's twin A is -0.37 ± 0.44: in the same deals with the
  limp folded, M180 plays no better than S64. So the gain is limp handling, not M's trunk
  catching up with more iterations.
- M180 against M64, paired: T +6.25 ± 1.12, A +4.40 ± 0.76, B +1.85 ± 0.82.

By table, M180 against S64 (A, then G):

| | mixed | stations | nits | tags | lags | maniacs | fish247 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Share of hands in A | 22.9% | 56.0% | 6.4% | 6.4% | 12.2% | 17.9% | 52.4% |
| A | +0.01 ± 1.81 | +16.70 ± 4.82 | +0.87 ± 0.28 | +0.32 ± 0.69 | -0.05 ± 1.04 | -4.34 ± 2.58 | +4.68 ± 2.85 |
| G | -1.14 ± 2.17 | +19.69 ± 5.12 | +0.56 ± 0.33 | +0.66 ± 0.62 | -1.12 ± 1.28 | -2.36 ± 3.29 | +4.45 ± 3.05 |

**The repeat** (fresh deals, seeds 1,301,221 to 1,301,227, the same files):

| M180 against S64 | T | A | B | G | Twin's A |
| --- | --- | --- | --- | --- | --- |
| Primary deals (1,301,211) | +3.91 ± 1.34 | +2.60 ± 0.94 | +1.31 ± 0.95 | +2.96 ± 1.04 | -0.37 ± 0.44 |
| Repeat (1,301,221) | +2.51 ± 1.32 | **+3.00 ± 0.91** | -0.49 ± 0.96 | **+3.41 ± 1.01** | -0.41 ± 0.43 |
| Both deal sets (mean) | | +2.80 ± 0.65 | | +3.18 ± 0.72 | |

By table on the repeat (A, then G): mixed +0.64 ± 1.72 and +2.00 ± 2.01; stations +11.93 ± 4.98
and +11.88 ± 5.28; nits +1.07 ± 0.37 and +1.08 ± 0.44; tags +0.60 ± 0.38 and +0.73 ± 0.62; lags
+1.31 ± 0.91 and +1.04 ± 1.17; maniacs -2.60 ± 2.65 and -1.17 ± 3.17; fish247 +8.02 ± 2.24 and
+8.29 ± 2.42.

**Where it comes from (descriptive, no rule reads it): stations most, not only stations.**
- Without stations: P1 +0.25 ± 0.74 on the primary deals and +1.51 ± 0.67 on the repeat; over
  both, +0.88 ± 0.50 (z 1.76). G without stations: +0.17 ± 0.87, +2.00 ± 0.78, over both
  +1.08 ± 0.58.
- Reading stations' and maniacs' SEs at double, the convention for flags: P1 is z 1.58 on the
  primary deals and 1.79 on the repeat; G z 1.62 and 1.86.
- Maniacs is the one table below 0 on both deal sets (A -4.34 ± 2.58, then -2.60 ± 2.65).
  Fish247 is the second largest gain (+4.68 ± 2.85, then +8.02 ± 2.24).
- The Mac's G was also largest at stations (+12.43 ± 10.44, section 13). E's G at stations moved
  by 10.7 between two trainings, so stations is where training noise is largest too.
- So in limped pots at lab scale, at this table mix, what this tree and training deliver is
  mostly a gain against calling stations that limp. The loose tables (fish247) add to it, and
  the tight tables are small and positive. Maniacs is slightly negative.
- M180's full file, as opposed to the router, also loses -9.02 ± 3.96 in class B at maniacs on
  the repeat. The router never plays M180 in class B, so this doesn't touch P1.

**P2: M180 against S180, equal iterations** (tables 1,301,311 to 1,301,317, after the seed
move, section 14):

| M180 against S180 | T | A (P2) | B | G | Twin's A |
| --- | --- | --- | --- | --- | --- |
| Pooled | -1.46 ± 1.29 | **-0.16 ± 0.84** | -1.30 ± 0.98 | +0.58 ± 0.94 | -0.75 ± 0.42 |

By table, A and then G:

| | mixed | stations | nits | tags | lags | maniacs | fish247 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | -1.26 ± 1.58 | +3.10 ± 4.39 | +0.66 ± 0.26 | +0.47 ± 0.31 | +2.24 ± 1.05 | -7.61 ± 2.80 | +1.25 ± 1.94 |
| G | +0.38 ± 1.96 | +3.75 ± 4.63 | +0.24 ± 0.34 | +1.00 ± 0.53 | +2.85 ± 1.18 | -5.18 ± 3.39 | +1.03 ± 2.28 |

- **P2 is not material** (z -0.19).
- **Rule 3's last bullet:** B is -1.30 ± 0.98, within 2 SE of 0. So the trunk is no thinner at
  equal iterations, and class A there is limp handling alone.
- **What that says:** at equal training, the merged limp tree plays limped pots no better than
  S's tree reading the limp as the open. P1's gain over S64 is then most likely the 116M extra
  iterations, not the limp structure.

**The extra** (descriptive, no decision rule, written into the pre-registration before it ran)
measures that directly on P2's deals, so the three comparisons pair hand by hand:

| On P2's deals (1,301,311) | T | A | B | G | Twin's A |
| --- | --- | --- | --- | --- | --- |
| S180 against S64: S's tree, 116M more iterations | +6.54 ± 1.00 | **+3.28 ± 0.71** | +3.27 ± 0.72 | **+2.78 ± 0.79** | +0.50 ± 0.35 |
| M180 against S64: P1 on these deals | +4.99 ± 1.40 | +3.70 ± 0.94 | +1.29 ± 1.02 | not run | |
| M180 against S180: P2 | -1.46 ± 1.29 | -0.16 ± 0.84 | -1.30 ± 0.98 | +0.58 ± 0.94 | -0.75 ± 0.42 |

By table, S180 against S64 (A, then G): mixed +2.44 ± 1.45 and +2.45 ± 1.62; stations
+15.19 ± 4.03 and +15.47 ± 4.48; nits +0.13 ± 0.17 and -0.23 ± 0.21; tags -0.08 ± 0.26 and
-0.26 ± 0.40; lags -0.49 ± 0.72 and -0.31 ± 0.94; maniacs +3.23 ± 1.52 and +0.53 ± 1.93;
fish247 +2.51 ± 1.77 and +1.79 ± 1.86.

- **The check.** A(M180 against S64) minus A(S180 against S64), paired, is +0.42 ± 0.92,
  beside P2's -0.16 ± 0.84 measured directly; T -1.56 ± 1.40 beside -1.46 ± 1.29. They agree
  within noise (the runs share the deals, not the replays).
- **So P1 is S's undertraining.** On these deals P1 is +3.70: +3.28 of it is what S's own tree
  gains from the same 116M more iterations, and +0.42 ± 0.92 (or -0.16 ± 0.84 directly) is the
  limp tree.
- **The extra training's gain is limp-specific too.** S180's G over S64 is +2.78 ± 0.79, as
  large as M180's (+2.96 and +3.41 on C's deals). Stations carries both (S180's G there
  +15.47 ± 4.48).
- It is the lab's counterpart of the Mac's G(Mark 3 over S), +2.91 ± 1.97 (section 13): the
  same size; the Mac's alone was within noise.
- M180's full file loses in class B at maniacs again (-6.00 ± 4.33, after -9.02 ± 3.96 on the
  repeat): M's trunk plays worse there than S64's. The router never plays it in class B.

## 4. Question 3: which approximation captures most (D)

Each router plays M180 where a bot limped and its scope admits the decision, and S64 elsewhere.
They use C's deals (seed 1,301,211). A router's T equals its class-A figure, and its class B
is exactly 0. `S64?read=limp-hu` is the translation: zero memory, and it changes play only
postflop in heads-up limped pots.
- **Check.** `route:S64;M180;all` at mixed is identical, hand for hand, to M180 in class A:
  4,590 hands, none differ, and class B is 0. So P1 is the `all` router's T.
- **Coverage.** These are the share of hands, and of class A, in which each scope answers at
  least one decision: `all` and `pre` 24.9% (100% of A), `one` 17.6% (71%), `post` 5.7%
  (23%), `hupost` 1.3% (5%).

| Agent, against S64 | T (= A) | z | Stations | Without stations (descriptive) | Repeat |
| --- | --- | ---: | --- | --- | --- |
| `route:…;all` (P1) | +2.60 ± 0.94 | +2.77 | +16.70 ± 4.82 | +0.25 ± 0.74 | +3.00 ± 0.91: material |
| `route:…;pre` | +0.26 ± 0.78 | +0.33 | -2.52 ± 3.99 | | not material: none |
| `route:…;post` | **+1.89 ± 0.81** | +2.33 | +12.28 ± 4.68 | +0.17 ± 0.54 | -0.05 ± 0.80: **not material** |
| `route:…;one` | -0.19 ± 0.66 | -0.29 | +1.16 ± 2.73 | | not material: none |
| `route:…;hupost` | -0.04 ± 0.04 | -1.00 | +0.00 ± 0.07 | | not material: none |
| `S64?read=limp-hu` | **+0.42 ± 0.05** | +8.4 | +0.15 ± 0.12 | +0.46 ± 0.05 | +0.46 ± 0.05: **material** |

By table (T):

| Agent | mixed | stations | nits | tags | lags | maniacs | fish247 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `pre` | +1.20 ± 1.51 | -2.52 ± 3.99 | +1.25 ± 0.26 | +0.48 ± 0.65 | +0.18 ± 1.00 | -2.53 ± 2.45 | +3.78 ± 2.01 |
| `post` | -0.16 ± 1.17 | +12.28 ± 4.68 | -0.30 ± 0.17 | +0.85 ± 0.39 | +0.32 ± 0.56 | +2.35 ± 1.48 | -2.07 ± 2.53 |
| `one` | +0.32 ± 1.58 | +1.16 ± 2.73 | +0.79 ± 0.26 | +0.34 ± 0.68 | -0.26 ± 0.97 | -4.77 ± 2.34 | +1.06 ± 2.08 |
| `hupost` | -0.08 ± 0.11 | +0.00 ± 0.07 | -0.02 ± 0.05 | +0.06 ± 0.16 | -0.14 ± 0.09 | +0.08 ± 0.06 | -0.20 ± 0.09 |
| `limp-hu` | +0.47 ± 0.16 | +0.15 ± 0.12 | +0.51 ± 0.13 | +0.54 ± 0.13 | +0.31 ± 0.13 | +0.09 ± 0.06 | +0.85 ± 0.13 |

**Reading.**
- **Where the gain is.** It is postflop: `post` carries +1.89 of P1's +2.60, and `pre` +0.26.
  The two don't add exactly, because M180's preflop play changes which pots reach the flop.
- **The heads-up postflop scope captures nothing.** `hupost` acts in 5% of class A and gets
  -0.04. The gain is in multiway limped pots, and mostly at stations.
- **`limp-hu`.** A read rule costing no memory, it gains +0.42 ± 0.05 (z 8.4), and the repeat
  on fresh deals (1,301,321) gets +0.46 ± 0.05: **material by rule 2.** It is small, but
  positive at all seven tables on the primary deals and at six on the repeat (maniacs
  -0.01 ± 0.13), the only result here that is not concentrated at stations. It changes play in
  0.91% of hands (1,271 of 140,028; 1,234 on the repeat), about 0.46 bb a hand where it changes
  anything; `hupost` changes play in 0.44% (617). So in heads-up limped pots, reading the pot as the tree's
  own limped line (the small blind's complete) beats both reading it as a raised pot (S64) and
  playing M180's trained limp subtree (`hupost`, -0.04).
- **Rule 5** (it applies only if P1 is material, by the repeat): `post` meets it, with T +1.89
  at least half of P1 (1.30) and a lower bound of +0.30 above 0. `limp-hu` doesn't (0.42 <
  1.30), nor do `pre`, `one` and `hupost`. But `post`'s repeat is -0.05 ± 0.80 (stations -2.00 ± 4.61), so it fails rule 2. It meets rule 5's letter on one deal set only, so I don't call it a capture: **no approximation captures most of P1.** The gain needs the patch's play before and after the flop together.
- **Stage 2.**
  - (d), more translations, doesn't apply: `post` is not material.
  - (e), arm P, doesn't apply: neither `pre` nor `one` is material.

## 5. Question 6: the first decision facing a limp, best-response style (B)

**The setup.** S64 played against itself on C's deals, with one change: at its first decision
after a bot's limp, with no raise yet, it played a forced action, then S64 as usual. The forced
actions:
- `fold` (a check in the big blind);
- `limp`;
- `iso1`, a raise to the largest bet plus the pot after calling;
- `iso2`, the same plus twice that pot.

**The cross-fit.** There are 60 cells (position by limpers by our hand's decile). Each cell
takes, on one half of the decks, the action that did best on the other half. That makes it a
lower bound on what a better first decision gains, tuned on the training tables by design. A
measurement, never an agent; no rule reads it.

| Against S64's own first decision | Pooled | mixed | stations | nits | tags | lags | maniacs | fish247 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cross-fitted best of the five | **+8.84 ± 0.91** | +3.13 ± 1.80 | +2.27 ± 4.94 | +3.88 ± 0.37 | +3.72 ± 0.49 | +3.35 ± 0.90 | +1.69 ± 1.77 | **+43.84 ± 2.91** |

**Each action alone, everywhere:**
- `fold` -5.81 ± 0.55;
- `limp` -33.19 ± 1.30;
- `iso1` -6.36 ± 1.31;
- `iso2` -11.91 ± 1.59.

So S64's own first decision beats any single action. **The cells' choices** (hands): S64's own
7,783, `iso2` 7,690, `fold` 6,794, `iso1` 5,649.

**Where the gain comes from.**
- **Fish247.** Raising against the limp: `iso2` adds +28.65 bb/100 there and `iso1` +15.15.
  These bots limp wide and pay off big raises.
- **The other six tables.** +1.7 to +3.9 each, mostly from `iso2` (and `iso1` at nits and
  tags). Without fish247: +3.01.
- **Stations.** Folding more gains +3.18, `iso2` +4.30 and `iso1` -5.22.

**Rule 4 (question 6).** The maximum plausible benefit at lab scale is the largest upper 95%
bound among:
- P1: +4.44 on the primary deals, +4.78 on the repeat;
- P2: +1.49 (-0.16 ± 0.84);
- the curve's points: at most g(180M), that is P1.

So it is +4.44 bb/100 (+4.78 on the repeat) for what this tree and training deliver in limped pots. Beside it,
**B's best first decision alone gains +8.84 ± 0.91, three times P1, almost all from bigger
isolation raises against fish247's limps.** The two answer different questions:
- P1 is what self-play training of the limp tree delivers, unexploitative by construction.
- B is a cross-fitted exploit of these bots' limps, chosen against these tables.

That the exploit is much larger says the limp situations are worth more against weak limpers
than an equilibrium-style patch takes. Taking it is opponent modelling, which is outside this
study's options and outside safeguard 3's held-out discipline: B never met a held-out table.

## 6. Training noise: #153 reproduced (E)

A second training of each of #153's S and M (the same specs, training seed 1 on four threads,
which behaves as an independent seed), read on #153's own deals (seeds 1,301,701 to 1,301,707,
20,004 hands a table), LBR6-wide-T (1,301,721, 4,000 deals) and the arena (1,301,731, 20,000
deals). Two trainings an arm: **a first reading of training noise, not an estimate.** Rule 6:
the new figure minus #153's, its SE as for independent figures (conservative: the deals are
shared; #153 kept no per-hand rows, so no paired reading is possible; this study keeps them).

| M45 against S64, the training tables pooled, bb/100 | New | #153 | New minus #153 | z | Rule 6 |
| --- | --- | --- | --- | ---: | --- |
| G (class A at the original tables minus at the twins) | -1.05 ± 1.10 | -3.91 ± 1.15 | +2.86 ± 1.59 | +1.80 | within noise |
| Class A, original tables | -1.69 ± 1.00 | -4.85 ± 1.05 | +3.16 ± 1.45 | +2.18 | **material training noise** |
| Class B, original tables | -5.08 ± 1.07 | -3.75 ± 1.03 | -1.33 ± 1.49 | -0.89 | within noise |
| Total, original tables | -6.77 ± 1.46 | -8.61 ± 1.47 | +1.84 ± 2.07 | +0.89 | within noise |

By table, the new G: mixed -0.04 ± 2.23, stations -4.68 ± 5.66, nits +0.68 ± 0.49, tags
-0.21 ± 0.44, lags -0.47 ± 1.56, maniacs -6.07 ± 3.42, fish247 +3.47 ± 2.80 (the largest upper
95% bound, +8.95 at fish247). #153's G at stations was -15.4 ± 6.18; the new one -4.68 ± 5.66.

| LBR6-wide-T (4,000 deals) | New | #153 | Paired by deal, new minus #153 |
| --- | --- | --- | --- |
| Against S64 / S, all-in equity | +352.1 ± 13.2 | +341.1 ± 12.7 | +11.0 ± 11.8 (A6 +6.5 ± 9.1) |
| Against M45 / M, all-in equity | +353.1 ± 13.1 | +329.6 ± 12.9 | +23.5 ± 13.2 (A6 +15.3 ± 10.2) |
| De (M minus S) | +1.0 ± 13.0, upper +26.4: **flag** | -11.5 ± 13.2, upper +14.4 | +12.5 ± 18.5 (independent) |

The arena (the agent's own result against the five bots, 20,000 deals): S64 +181.7 ± 6.6 and
M45 +204.0 ± 7.2, against #153's S +183.8 ± 6.6 and M +204.3 ± 7.2; M's lead over S, +22.3
now and +20.5 then, repeats.

Against `EVALUATION.md`'s bank: S64 is a fifth training of the bank's own configuration (I, A,
D and #153's S share its spec). A pair gives σ_T from 2σ_T² + SE² = d² (one degree of freedom):
on LBR6-wide-T's A6, about 0 for S (d +6.5, SE 9.1) and about 8 for M (d +15.3, SE 10.2),
against the bank's 13.0 (2.5 to 94, three runs, section 3); consistent with it. E1's lab bank
(`experiments.md`, "S0: E1, the lab bank, results", which reached main while this ran; nine
runs at 64M) puts σ_T on wide-T's A6 at 7.0 (0 to 18.0), also consistent, and on the training
tables' total at 0 (0 to 5.0; per table 0 on five, 1.5 at stations, 1.4 at nits). It doesn't
read class A or G. Those have only this pair: a class-A difference of 3.2 bb/100 between two
trainings of one spec, and G 2.9.

What it changes: #153's main reading, G(M) = -3.91 at z -3.4 ("limps cost EV at equal
compute"), is -1.05 at z -0.95 on a second training. #153's other arms (L, F) were not
retrained; their G figures carry the same noise.

## 7. Robustness and the arena (F)

**LBR6-wide-T** (seed 1,301,341 after the seed move, 4,000 deals, 24,000 hands). Each agent is
paired by deal with the same run against S64 (`e2.py`); bb/100, all-in equity:

| Agent | LBR6 wins | A6 | De (against S64) | De, A6 | 95% upper bound of De | Rule 7 | LBR6's limps |
| --- | --- | --- | --- | --- | --- | --- | ---: |
| S64 | +306.8 ± 11.9 | +307.0 ± 9.0 | | | | | 42 |
| S180 | +311.6 ± 12.1 | +314.6 ± 8.9 | +4.8 ± 7.8 | +7.6 ± 6.1 | +20.1 | **flag** (just over +20) | 26 |
| M180 | +304.5 ± 12.1 | +303.8 ± 9.4 | -2.3 ± 12.0 | -3.2 ± 9.5 | +21.3 | **flag** | 41 |
| `route:S64;M180;all` | +306.8 ± 11.9 | +307.0 ± 9.0 | 0.0 exactly | 0.0 | 0.0 | none | 42 |
| `S64?read=limp-hu` | +306.8 ± 11.9 | +307.0 ± 9.0 | 0.0 exactly | 0.0 | 0.0 | none | 42 |

- **The router and the translation are untested by LBR6.** Their De is 0 exactly: in these
  4,000 deals both played every decision as S64 did. LBR6 check-calls before the flop 42 times
  in 24,000 hands (the count includes the small blind's completes and the big blind's checks),
  and from De I infer that none of those was a limp they act on, or none that changed a
  decision. So De is 0 because LBR6 never entered the spots they change, not because they were
  found robust. The pre-registration said this ("LBR6 rarely limps and so tests a limp patch only a
  little"). Here the coverage was none.
- **The full files.** S180 and M180 carry rule 7's flag on its letter: their De's upper bound
  reaches +20.1 and +21.3. Their De themselves are +4.8 and -2.3, within noise of 0. The flag
  is the size of the interval at 4,000 deals: E put σ_T on A6 at about 8 for M. Neither file
  is an agent proposed here; the patch is routed, and the router plays S64 against LBR6.
- **No exploiter in this study limps like the bots.** A patch's robustness in limped pots
  against a strong limper (a limp-trapper) is not measured. That gap is stated in the
  pre-registration and remains open.

**The arena** (seed 1,301,351, 20,000 deals, all-in equity, AIVAT off). Each agent against the
five bots: `mixed`, `mixed-loose`, `call`, `tag` and `tag-loose` (`call` limps and calls every
hand). The differences against S64 have unpaired SEs, which is conservative:

| Agent | Its result | Minus S64 |
| --- | --- | --- |
| S64 | +184.4 ± 6.7 | |
| S180 | +179.7 ± 6.3 | -4.6 ± 9.2 |
| M180 | +202.3 ± 6.6 | +17.9 ± 9.4 |
| `route:S64;M180;all` | +201.0 ± 6.6 | **+16.6 ± 9.4** |
| `S64?read=limp-hu` | +184.5 ± 6.7 | +0.1 ± 9.4 |

- **In the arena the limp patch gains, and more training of S doesn't.** The router gets
  +16.6, almost all of M180's +17.9, while S180 gets -4.6. M180 against S180 is +22.5 ± 9.1
  (unpaired). This is the other side of P2: at the training tables, equal iterations bought
  nothing in limped pots. Against the arena's `call` bot and the loose mixes, the limp tree
  is worth about +17 to +22 over S's reading. That repeats the lead #153 and E saw at 45M
  (+20.5 and +22.3).
- No rule reads the arena. It is reported for Kevin's list (the weak simulated opponents),
  beside the training tables, whose figure decides.

## 8. Questions 2 and 4: sizes and cost (G)

`blueprint size --players 6 --stack 100 --menu six-lean --buckets K --limp RULE`
(`results/g_sizes.jsonl`). Memory: the full average (12 bytes a slot: regrets and sums, the
dense layout, `full_average/RESULT.md`; the pre-registration's G said 8 bytes a slot, a slip:
the 88 GB in its trade-off table and in the brief is 12 bytes a slot) and the strategy file (2
bytes a slot). Training cost as #153 counted it: `six-lean`'s 64 core-hours to its stop stage
scaled by the slots (low) and 4.4 times that (high), $0.024 a core-hour on the 128 GB machine.
An estimate, not a measurement.

| Tree | Slots k5 / k10 / k20 / k50 / k200 (B) | Full average at k200; file |
| --- | --- | --- |
| S, `small_blind` (Mark 3's) | 0.087 / 0.160 / 0.307 / 0.746 / 2.941 | 35.3 GB; 5.9 GB |
| M, `merged` | 0.286 / 0.467 / 0.828 / 1.912 / 7.332 | 88.0 GB; 14.7 GB |
| F, `first_in` | 0.189 / 0.347 / 0.663 / 1.612 / 6.355 | 76.3 GB; 12.7 GB |
| L, `everyone` | 0.641 / 1.176 / 2.247 / 5.460 / 21.523 | 258.3 GB; 43.0 GB |

| Layout for play | Slots (B) | Training memory | File beside Mark 3's 5.9 GB | Training cost |
| --- | ---: | --- | --- | --- |
| A limp patch at k200 (M's limp part; trained as a whole M) | 4.39 stored | 88.0 GB (all of M) | 8.8 GB | 160 to 702 core-hours, $3.8 to $17 |
| A limp patch at k50 | 1.17 stored | 22.9 GB (M at k50) | 2.3 GB | 42 to 183, $1.0 to $4.4 |
| A limp patch at k20 | 0.52 stored | 9.9 GB (M at k20) | 1.0 GB | 18 to 79, $0.4 to $1.9 |
| `limp-hu` (translation) | 0 | 0 | 0 | 0 |

The patch counts assume M's tree outside limp lines is Mark 3's (`six-lean`'s), so the stored
patch is M's slots minus S's at the same buckets; trained as a whole M, the training memory is
all of M at that bucket count. Training the limp part alone against a frozen main file would
need only the patch's memory; it is not built (a Stage 2 candidate).

## 9. Kevin's list, for every comparison

`report.py` (`results/analysis/kevin_list.md`), the training tables pooled, bb/100. Every
comparison is against its base on the same deals. What this stage doesn't measure is written
as such:
- the arena and LBR6 are read for the agents F names only;
- BR6 doesn't apply (a router and a translation are not strategies of one tree);
- the repeat exists where the pre-registration asks for one.

The memory column is the full-scale (k200) count from section 8, at 12 bytes a slot for the
full average and 2 for the file. The lab's own k10 files are 0.32 GB (S) and 0.93 GB (M), and
training peaked at 2.4 GB (S) and 5.9 GB (M) resident. The per-dollar column is the lab T
divided by the projected full-scale cost of training M (section 8's low and high ends). It is
a ratio of a lab figure to a full-scale cost: a rough ranking, not a forecast.

| Comparison | Overall (T) | Limped hands (A) | Unlimped (B) | Repeat (T) | Training tables, T by table | Arena vs S64 | LBR6-wide-T: De (A6); its limps | Training noise | Memory, k200 | CPU-hours (lab) | Per dollar | Coverage |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M45 against S64 (#153's equal compute) | -5.39 ± 1.43 | -3.57 ± 0.98 | -1.82 ± 1.04 | not measured | -4.0, -15.1, +1.6, -1.0, -5.0, -9.8, -4.5 | not read at this stage | not read at this stage (F reads S64, S180, M180, the router `all` and `limp-hu`) | first reading (E): G moved +2.86 ± 1.59, class A +3.16 ± 1.45 between two trainings | 88.0 GB full average; 14.7 GB file | M45 5.6 | -1.41 to -0.32 bb/100 a dollar | 100% of hands |
| M64 against S64 (equal iterations) | -2.35 ± 1.38 | -1.80 ± 0.95 | -0.55 ± 1.01 | not measured | -1.6, -5.8, +2.0, -0.1, -4.3, -5.8, -0.8 | not read at this stage | not read at this stage (F reads S64, S180, M180, the router `all` and `limp-hu`) | first reading (E): G moved +2.86 ± 1.59, class A +3.16 ± 1.45 between two trainings | 88.0 GB full average; 14.7 GB file | M64 8.1 | -0.61 to -0.14 bb/100 a dollar | 100% of hands |
| M180 against S64 (P1: the patch with 4 times the compute) | +3.91 ± 1.34 | +2.60 ± 0.94 | +1.31 ± 0.95 | +2.51 ± 1.32 | +3.4, +18.3, +2.5, +1.3, +0.8, -3.7, +4.8 | +17.9 ± 9.4 | -2.3 ± 12.0 (-3.2 ± 9.5) FLAG; 41 (S64 42) | first reading (E): G moved +2.86 ± 1.59, class A +3.16 ± 1.45 between two trainings | 88.0 GB full average; 14.7 GB file | M180 22.4 (7.8 of it estimated) | +1.02 to +0.23 bb/100 a dollar | 100% of hands |
| M180 against S180 (P2: equal iterations) | -1.46 ± 1.29 | -0.16 ± 0.84 | -1.30 ± 0.98 | not measured | -3.4, +5.3, +4.9, -0.6, +0.5, -16.0, -0.9 | not read at this stage | not read at this stage (F reads S64, S180, M180, the router `all` and `limp-hu`) | first reading (E): G moved +2.86 ± 1.59, class A +3.16 ± 1.45 between two trainings | 88.0 GB full average; 14.7 GB file | M180 22.4 (7.8 of it estimated), S180 13.3 | -0.38 to -0.09 bb/100 a dollar | 100% of hands |
| S180 against S64 (the extra: more training of S's tree; descriptive) | +6.54 ± 1.00 | +3.28 ± 0.71 | +3.27 ± 0.72 | not measured | +5.4, +19.4, +0.3, +3.5, +4.5, +7.9, +4.7 | -4.6 ± 9.2 | +4.8 ± 7.8 (+7.6 ± 6.1) FLAG; 26 (S64 42) | first reading (E): G moved +2.86 ± 1.59, class A +3.16 ± 1.45 between two trainings | 35.3 GB full average; 5.9 GB file | S180 13.3 | not applicable: the same tree, more iterations (CPU-hours beside it) | 100% of hands |
| route:S64;M180;pre against S64 | +0.26 ± 0.78 | +0.26 ± 0.78 | +0.00 ± 0.00 | not measured | +1.2, -2.5, +1.3, +0.5, +0.2, -2.5, +3.8 | not read at this stage | not read at this stage (F reads S64, S180, M180, the router `all` and `limp-hu`) | first reading (E): G moved +2.86 ± 1.59, class A +3.16 ± 1.45 between two trainings | 52.7 GB full average; 8.8 GB file (patch; trained as a whole M: 88.0 GB) | M180 22.4 (7.8 of it estimated) | +0.07 to +0.02 bb/100 a dollar | 24.9% of hands, 100% of A |
| route:S64;M180;post against S64 | +1.89 ± 0.81 | +1.89 ± 0.81 | +0.00 ± 0.00 | -0.05 ± 0.80 | -0.2, +12.3, -0.3, +0.8, +0.3, +2.4, -2.1 | not read at this stage | not read at this stage (F reads S64, S180, M180, the router `all` and `limp-hu`) | first reading (E): G moved +2.86 ± 1.59, class A +3.16 ± 1.45 between two trainings | 52.7 GB full average; 8.8 GB file (patch; trained as a whole M: 88.0 GB) | M180 22.4 (7.8 of it estimated) | +0.49 to +0.11 bb/100 a dollar | 5.7% of hands, 23% of A |
| route:S64;M180;one against S64 | -0.19 ± 0.66 | -0.19 ± 0.66 | +0.00 ± 0.00 | not measured | +0.3, +1.2, +0.8, +0.3, -0.3, -4.8, +1.1 | not read at this stage | not read at this stage (F reads S64, S180, M180, the router `all` and `limp-hu`) | first reading (E): G moved +2.86 ± 1.59, class A +3.16 ± 1.45 between two trainings | 52.7 GB full average; 8.8 GB file (patch; trained as a whole M: 88.0 GB) | M180 22.4 (7.8 of it estimated) | -0.05 to -0.01 bb/100 a dollar | 17.6% of hands, 71% of A |
| route:S64;M180;hupost against S64 | -0.04 ± 0.04 | -0.04 ± 0.04 | +0.00 ± 0.00 | not measured | -0.1, +0.0, -0.0, +0.1, -0.1, +0.1, -0.2 | not read at this stage | not read at this stage (F reads S64, S180, M180, the router `all` and `limp-hu`) | first reading (E): G moved +2.86 ± 1.59, class A +3.16 ± 1.45 between two trainings | 52.7 GB full average; 8.8 GB file (patch; trained as a whole M: 88.0 GB) | M180 22.4 (7.8 of it estimated) | -0.01 to -0.00 bb/100 a dollar | 1.3% of hands, 5% of A |
| route:S64;M180;all against S64 (= M180's class A) | +2.60 ± 0.94 | +2.60 ± 0.94 | +0.00 ± 0.00 | +3.00 ± 0.91 | +0.0, +16.7, +0.9, +0.3, -0.1, -4.3, +4.7 | +16.6 ± 9.4 | +0.0 ± 0.0 (+0.0 ± 0.0); 42 (S64 42) | first reading (E): G moved +2.86 ± 1.59, class A +3.16 ± 1.45 between two trainings | 52.7 GB full average; 8.8 GB file (patch; trained as a whole M: 88.0 GB) | M180 22.4 (7.8 of it estimated) | +0.68 to +0.15 bb/100 a dollar | 24.9% of hands, 100% of A |
| S64?read=limp-hu against S64 (translation) | +0.42 ± 0.05 | +0.42 ± 0.05 | +0.00 ± 0.00 | +0.46 ± 0.05 | +0.5, +0.1, +0.5, +0.5, +0.3, +0.1, +0.9 | +0.1 ± 9.4 | +0.0 ± 0.0 (+0.0 ± 0.0); 42 (S64 42) | first reading (E): G moved +2.86 ± 1.59, class A +3.16 ± 1.45 between two trainings | 0 (a read rule) | 0 | no training cost | 1.3% of hands, 5% of A (where it can act) |

Beside it:
- **Training noise.** The one reading is E's, for M45 against S64: G moved +2.86 ± 1.59 and
  class A +3.16 ± 1.45 between two trainings. It applies to every row that compares trained
  files; the routers inherit M180's.
- **Weak opponents, by table.** The T-by-table column is in the table order mixed, stations,
  nits, tags, lags, maniacs, fish247. Sections 3 and 4 give A and G by table with their SEs.
- **The exploiter.** LBR6-wide-T's De is paired by deal against S64's run on the same deals.
  "FLAG" is rule 7 (De's upper 95% bound over +20).
- **CPU-hours** are each file's from the start of its training (S180's 13.3 includes S64's 5.4;
  M180's 22.4 includes M64's 8.1), user plus system time on all four threads.

## 10. Trade-offs (quality safeguard 1), filled in

Each choice that saves money, time or memory at a possible cost to play. Nothing here is
adopted; every row that would be adopted goes to Kevin.

| Choice | Saves | Cost to play, bb/100, as measured | Measured by | To Kevin |
| --- | --- | --- | --- | --- |
| A limp patch with routing (the main file unchanged) | the main run's memory and compute: the patch trains apart (M at k200: 88 GB of full average; at k20: 9.9 GB) | class B: none, exactly. Class A: P1 +2.80 ± 0.65 over S64 (both deal sets), but P2 -0.16 ± 0.84 at equal iterations, and S's own extra training gains +3.28 ± 0.71 (G +2.78 ± 0.79) on the same deals. The arena: the router +16.6 ± 9.4 over S64 | C, the extra, D, F | yes if adopted: no measurable value at equal iterations at the training tables; unknown at full scale |
| Routing scopes (only some limped spots) | a smaller patch later | what each leaves of P1's +2.60: `pre` 2.34, `post` 0.71 (its repeat -0.05), `one` 2.79, `hupost` 2.64 | D | yes if adopted |
| `limp-hu` (translation, zero memory) | every byte of a patch | none measured: it gains +0.42 ± 0.05, repeated at +0.46 ± 0.05. It captures 16% of P1. LBR6 never reached its spots, so its robustness is untested | D, F | yes if adopted: untested by an exploiter |
| A coarse patch (k20 at full scale) | 78 GB of training memory against a k200 patch | unknown: Stage 2(b) | Stage 2(b) | yes (unknown) |
| The lab: k10, 45M to 180M, one training a file | full-scale runs and replication | training noise is the size of the effect: E's class A moved +3.16 ± 1.45 between two trainings (material). Transfer: the Mac's G +2.91 ± 1.97 (S's tree only) | E, the Mac's G | yes: unknown, and Stage 2(c) reads it |
| 20,004 hands a table, two seed sets | container-hours | a measurement risk: with stations' SE doubled P1 is z 1.58 and 1.79 | the repeat | no |

## 11. The rules and the six questions

| Rule | Reading |
| --- | --- |
| 1. The curve | **UP**: Δ = +6.17 ± 0.84 |
| 2. Material | **P1 material** (+2.60 ± 0.94, repeat +3.00 ± 0.91). P2 not (-0.16 ± 0.84). `limp-hu` material (+0.42 ± 0.05, repeat +0.46 ± 0.05). `post` not (its repeat -0.05 ± 0.80); `pre`, `one`, `hupost` not |
| 3. Question 5 | **Undertraining**: +3.05 ± 0.42 a doubling, zero at 99M (67M to 147M). Not "inherently worse": P1's lower bound is above 0. B(M180 against S180) is within 2 SE, so P2 is limp handling alone |
| 4. The maximum plausible benefit | **+4.44** (P1's upper bound; +4.78 on the repeat), beside B's +8.84 ± 0.91 |
| 5. Capture | **None captures most of P1.** `post` met the letter on the primary deals only; `limp-hu` is 16% of P1 |
| 6. Training noise | class A **material** (+3.16 ± 1.45, z 2.18); G, B and the total within noise; LBR6 and the arena within noise |
| 7. Robustness flag | S180 and M180 flagged on the letter (upper bounds +20.1 and +21.3; De +4.8 and -2.3); the router and `limp-hu` 0 exactly, because untested |

The brief's six questions:
1. **Does reading a limp as the open distort?** Yes, by a lot. The pot is read at 2.2 to 2.4
   times its size and the SPR at 0.42 to 0.45 of the real one. The limper's range is misread
   both ways, three to nine times what sampling gives. Whether it costs EV at lab scale: at
   equal iterations, the tree that reads limps right gains nothing measurable at the training
   tables (P2). In the arena, against `call` and the loose mixes, it gains (M180 over S180,
   +22.5 ± 9.1, unpaired).
2. **Can a smaller abstraction separate the important limp spots?** Not at lab scale. No scope
   captures most of P1. One limper alone (`one`) gets -0.19, and the postflop half (`post`)
   didn't repeat.
3. **Which captures most at a fraction of the memory?** Of the routers, the translation and
   M, none, by rule 5. `limp-hu` is the one material gain, small (+0.42 to +0.46) and free.
   Arm P (offline subgame solving) wasn't run: Stage 2(e) needs `pre` or `one` material.
4. **Can M be compressed?** On paper, a lot. M's limp part alone is 4.39B slots at k200 (8.8
   GB file); 1.17B at k50 (2.3 GB); 0.52B at k20 (1.0 GB, 9.9 GB to train as a whole M at k20)
   against 88 GB. What coarse buckets cost in play is Stage 2(b). Training the limp part alone
   against a frozen main file is not built.
5. **Undertraining or inherently worse?** Undertraining by rule 3. But it is undertraining of
   both trees: S's tree, trained the same 116M further, gains +3.28 ± 0.71 (G +2.78 ± 0.79) in class A on the same
   deals, and P2 is near 0. At lab scale the limp tree's structure shows no advantage at the
   training tables at equal iterations. Two trainings an arm (Stage 2(c)) would test that.
6. **The maximum plausible benefit.** +4.44 bb/100 at lab scale for what this tree and
   training deliver (+4.78 on the repeat). An exploit of the first decision facing a limp gets
   +8.84 ± 0.91, mostly bigger isolation raises at fish247. That is opponent modelling, outside
   this study's options.

## 12. Stage 2: the proposal (run: (c) in section 16, (b) in section 17)

Stage 1's rules choose the arms (`experiments.md`, "Stage 2: pre-registered separately"):

| Arm | Its condition | Stage 1 | Applies |
| --- | --- | --- | --- |
| (a) A limp floor in training | rule 3 reads "inherently worse", or P1 is not material | the curve is UP (undertraining) and P1 is material | no |
| (b) A coarse patch (k5) | P1 is material | P1 is material | **yes** |
| (c) Second trainings at the decisive budget | always: look 2 of Stage 1's reading | | **yes** |
| (d) More translations | `post` material and `limp-hu` captures little | `post` is not material (its repeat -0.05 ± 0.80) | no |
| (e) A cheaper arm P | `pre` or `one` material | neither is | no |

Together (b) and (c) come to about 17.5 container-hours, over the 10 that send a plan to the
manager first. Both are $0, in this container. Each arm gets its own entry in `experiments.md`,
with its rules and tolerances, before any of its runs.

**My recommendation: (c) first, then (b) only if (c) gives the patch a value at equal
iterations.** The reasons, from the evidence:
- P2 is -0.16 ± 0.84. At equal iterations the merged tree plays limped pots no better than S's
  tree at the training tables, and the extra (section 3) puts P1's gain over S64 on S's own
  extra training.
- E's class A moved +3.16 ± 1.45 between two trainings of one spec (material by rule 6), the
  size of P1 itself. One training an arm can't separate the patch from training noise; (c) is
  the first paired reading of that noise on these tables.
- (b) prices the coarse buckets of a patch. If the patch has no value at equal iterations, (b)
  measures the cost of compressing something worth nothing at the training tables.
- The arena is the exception: M180 over S180 is +22.5 ± 9.1 (unpaired), and (c) reads it again
  on the second trainings.

Dropping or deferring (b) changes the scope of an arm the rules chose, so it is Kevin's call,
not mine. Without a decision, I run the arms in the order (c), (b).

### (c) Second trainings at the decisive budget (180M)

- **Files.** The same spec as S and M (six-lean, 100bb, k10, four threads), with new training
  seeds, registered in the amendment: S' with 1,301,301, trained to 64M and on to 180M (keeping
  S'64 and S'180); M' with 1,301,302, trained to 180M in one trajectory, checkpointing every 30
  minutes.
- **Table runs.** The seven training tables, 20,004 hands a table, replayed 6 times, on P2's
  deals (1,301,311 to 1,301,317). Each run then pairs hand by hand with Stage 1's run on the
  same deals:
  1. M'180 against S'180, original and twin: P2', G and B.
  2. M'180 against S'64, original: P1'.
  3. S'180 against S'64, original and twin: the extra's counterpart.
- **F for the new files.** LBR6-wide-T on S'64, S'180 and M'180 at 1,301,341 (Stage 1's deals,
  so De pairs with the S64 run there and across trainings). The arena at 1,301,351 with S'64,
  S'180, M'180 and `route:S'64;M'180;all`.
- **What it reads** (the rules are fixed in its entry). For P1, P2 and the extra's
  S180-over-S64: each training's figure, the mean over the two, and the difference between the
  trainings, paired by deal. The difference is training noise with the deal noise removed,
  which E could not do (#153 kept no per-hand rows). With two trainings an arm this is still a
  look-2 screen (case B): it can confirm a sign, never pass a method.
- **Cost.** About 11 container-hours: S' 3.8 h and M' 5.6 h of training on this host (Stage
  1's rates), five table runs about 1.2 h, three LBR6 runs 0.4 h, one arena run 0.15 h.

### (b) A coarse patch at 5 buckets

- **File.** M5, the merged tree on 5-bucket tables (`abstraction-build --buckets 5`, the k10
  build's other settings), training seed 1, four threads, to 180M. That is the budget where the
  curve peaked: it was still rising at 180M, the last point measured. M at k5 is 0.286B slots,
  against 0.467B at k10 (section 8).
- **The comparison.** `route:S64;M5;all` against `route:S64;M180;all`, paired. Both routers
  are S64 outside class A, so this is A(M5 against S64) minus A(M180 against S64) on the same
  deals: the cost of coarse buckets in limped pots, the lab's stand-in for a k20 patch beside
  k200.
- **Runs.**
  - M5 against S64, original, on P2's deals (1,301,311). It pairs with the extra's M180
    against S64 there.
  - The repeat on fresh deals (1,301,361 to 1,301,367): M5 and M180 against S64, original.
  - The arena at 1,301,351 with `route:S64;M5;all`.
  - The audit of M's tree (section 2's measurement on M180 against itself, 0.3 h). The
    patch's own off-tree share is then known; section 2 audited S's tree only.
- **Cost.** About 6.5 container-hours: the k5 tables 0.2 h; M5's training 4 to 5.6 h (M at k10
  took 5.6 h to 180M; k5 has 61% of the slots, but an iteration's time is mostly the
  traversal); evaluation about 1 h.

### Free-check coverage (quality safeguards 2 and 3)

Stage 2 is $0, so safeguard 2's check before a paid run doesn't trigger. These arms are
themselves the kind of $0 check a paid full-scale patch would need first, and the coverage is
stated per safeguard 3.

| Opponent or bet sizes | (c) second trainings | (b) coarse patch | What it covers |
| --- | --- | --- | --- |
| The seven training tables (`TUNING_TABLES`), original | yes: P1', P2', S'180 over S'64 | yes: M5 and M180 against S64, two deal sets | limpers from every seat, one to five limpers, class A about 25% of hands; the bots' own isolation and limp-raise sizes, off the agent's menu, so the translation of real raises is exercised |
| The same, twin tables (limps replaced by folds) | yes: G for P2' and the extra's counterpart | not needed: the routers are S64 outside class A | separates limp handling from the trunk |
| Strong limpers | nits only | nits only | nits' limpers are strong: all 296 seen at the flop are in the top 15% (section 2). A small limp-trap population, 6% of nits' hands |
| The arena's five bots | yes: all four new agents | yes: the k5 router | `call` limps every hand and calls every bet; the loose mixes; the bots' own sizes |
| LBR6-wide-T | yes: the full files S'64, S'180, M'180 | not run | off-menu opens of 2, 3.5 and 5bb. It limps rarely (42 preflop check-calls in 24,000 hands, the blinds' completes and checks included), and Stage 1 showed it never reaches a spot a router or `limp-hu` changes. So it can't test (b)'s router: a gap, stated |
| Decisions off the abstract tree | S's tree: section 2 (0.2% to 18.5% of class-A flops, by table); training doesn't change it | M's tree: the audit in (b) | |
| Held-out tables, LBR6-wide-H | never | never | |

Not covered by either arm: a population of strong limpers beyond nits, a limp-trapping
exploiter, and transfer to full scale. The Mac's G covers S's tree only.

## 13. Kevin's Mac: Mark 3 over S at full scale (MAC_LIMPS)

Kevin ran `MAC_LIMPS.md` on his 8 GB M3 MacBook Air on 3 Dec 2026. The records are in
`../limp_alternatives/mac_results/`, cherry-picked from the manager's branch (b61d2a3).
- **What was compared.** Mark 3 (the six-max 1,024M blueprint, k200, `small_blind` limps, S's
  tree) against a lab S64 that the Mac trained itself: the same spec, training seed and
  iterations, on the k10 tables.
- **Where.** The seven training tables, original and twin, 6,000 hands a table, seeds 1,301,761
  to 1,301,767.
- **The figure.** G is paired deal by deal (#153's `analyze.py`).
- **Cost.** 49 minutes of the Mac in all: k10 31 s, S's training 37 minutes, the 14 table runs
  12 minutes. Peak footprint 3.2 GB (k10's build), 1.7 GB (training) and 0.8 GB (play).

| Table | Share A | G | Total | A, original | B, original | A, twin |
| --- | ---: | --- | --- | --- | --- | --- |
| mixed | 23.0% | +4.23 ± 3.77 | +7.28 ± 5.71 | +1.49 ± 3.09 | +5.79 ± 4.67 | -2.74 ± 2.32 |
| stations | 54.9% | +12.43 ± 10.44 | +30.54 ± 11.30 | +19.44 ± 10.05 | +11.10 ± 5.20 | +7.01 ± 3.33 |
| nits | 7.5% | +0.51 ± 1.32 | +6.19 ± 2.62 | +0.50 ± 0.58 | +5.69 ± 2.42 | -0.01 ± 0.93 |
| tags | 5.6% | +0.44 ± 0.60 | +6.77 ± 2.94 | +0.72 ± 0.55 | +6.06 ± 2.90 | +0.28 ± 0.20 |
| lags | 12.6% | +0.56 ± 2.26 | +10.89 ± 5.18 | +2.38 ± 1.55 | +8.51 ± 4.95 | +1.82 ± 1.62 |
| maniacs | 18.2% | +1.22 ± 5.88 | +11.54 ± 8.11 | +0.78 ± 2.93 | +10.76 ± 7.57 | -0.44 ± 4.48 |
| fish247 | 51.9% | +0.97 ± 5.05 | +5.78 ± 5.44 | +1.06 ± 4.76 | +4.72 ± 2.57 | +0.09 ± 2.03 |
| **Pooled** | | **+2.91 ± 1.97** | +11.29 ± 2.47 | +3.77 ± 1.72 | +7.52 ± 1.76 | +0.86 ± 0.95 |

**The pre-registered reading** (`experiments.md`, "S1a: limps without the whole tree"):
- G(Mark 3 over S) is +2.91 ± 1.97, z +1.47. That is within 2 SE of 0, so by the rule Mark 3
  handles limps no better than S, measurably, and G(L) is the estimate at its scale.
- The rule's other branch ("at or above G(L)") holds too, because G(L) is negative (-3.91 in
  #153, and M's G -1.05 on E's second training). When the lab's figure is below 0, the rule
  can't tell the two readings apart. What both say: **at full scale, the tree without limp
  nodes shows no measurable extra loss, or extra gain, in hands with a limp.**
- **Over the line.** The 95% upper bound at stations is +32.89 at the stated SE, and +53.4 with
  stations' SE read at double, as this study reads it for flags. It is over +2, so it goes to
  Kevin under safeguard 1, as E1's bounds did. Maniacs: +12.7, or +24.3 at double.

**Training noise, beside it.** The Mac's S is a third sample of S's training. G stays sound:
the same S plays at the original and twin tables. The comparison with the lab's figures,
though, carries the difference between S samples. E's first reading shows a gap of the same
size: G(M over S) moved +2.86 ± 1.59 between two lab trainings of the pair, and class A
+3.16 ± 1.45. One limit: the Mac's G retrains only S, since Mark 3 is fixed, so its share of
that noise is unknown. On LBR6, S's own σ_T read as about 0 (section 6).

**What it adds to this study** (the trade-offs row "the lab: k10, one training a file",
measured by "E; the Mac's G"):
- **Transfer.** Taking a lab S to full scale, on the same tree with no limp nodes, gains
  +3.77 ± 1.72 in class A and +7.52 ± 1.76 in class B. Class A is about 25% of hands pooled
  (the tables' mean share) and gets 33% of the total gain, within noise of its share.
- **What that means for limps.** More training of S's tree doesn't leave limped hands behind.
  On the Mac alone, it doesn't help them especially either: G +2.91 ± 1.97 is within noise.
  The lab's extra (section 3) measures the same contrast at 180M over 64M on S's tree: G
  +2.78 ± 0.79 (z 3.50), the same size and material there. So more training of the tree
  without limp nodes helps limped pots beyond the rest, for certain at lab scale and by the
  point estimate at full scale.
- **The patch, descriptive only.** Beside that, the lab's limp patch at 180M gets +2.80 ± 0.65
  in class A over S64, over both deal sets (P1, section 3). That is about what a full-scale
  training of the no-limp tree gets there (+3.77 ± 1.72), and what 116M more iterations of the
  lab's S get (+3.28 ± 0.71). A scale yardstick only: other
  deals (1,301,761 against 1,301,211), another sample of S, and Mark 3's k200 against the
  patch's k10. No rule reads it.

## 14. Deviations from the pre-registration, and what was lost

1. **Three container restarts.**
   - During M's session to 64M: about 13 minutes of training lost. Since then the driver
     restarts itself cleanly (every step is skipped when its output exists), and the trainer
     writes a checkpoint every 30 minutes (`train_lab.py --every-minutes 30`).
   - Between 12:07 and 12:32Z, during M's session from 64M to 180M: the session died, and its
     last checkpoint (12:02:05Z) held 123,076,029 iterations. The next session resumed from it.
     train.jsonl holds no CPU for 64M to 123.1M; that part is estimated in
     `results/unlogged_training.json`: 7.8 CPU-hours, or 6.7 at the final session's rate. M180's
     CPU-hours (22.4) include it, marked as estimated.
   - Lost: the work after that checkpoint, 5 to 30 minutes, and about 2 hours of wall time
     (12:02 to 14:06Z). A scheduled check-in noticed the restart at 14:05Z; since then an hourly
     check watches for one.
   - Between 20:29 and 20:42Z, during the first attempt at M180 against S180: S180's training
     had finished and is logged. Only that run's first minutes were lost.
2. **The repeats ran earlier than written.** The order was S180, F, then the repeats. I ran the
   repeats of M180 (original and twin) and of `route:…;post` by hand beside B, before S180's
   training, to read rule 2 sooner. The commands, files and seeds were the driver's; the driver
   skips files that exist. Wrong on procedure: the pre-registration asks for a reorder to be
   written into `experiments.md` before it runs. This one wasn't triggered by an overrun, and it
   is recorded here and in the results entry instead. Cost: B and those runs shared the four
   cores, which is harmless because B's time is not a reported figure. S180's training ran
   alone, so its CPU-hours are clean.
3. **G's memory figure** uses 12 bytes a slot for the full average, not the pre-registration's
   8, which was a slip (`LIMP_ALTERNATIVES.md` section 1 uses 12). The files are unaffected.
4. **The audit (A) gained a null for the TVD**: S64 against itself in the same spot, not
   pre-registered. Without it, a TVD can't be read.
5. **The seeds of the runs not yet done moved** (3 Dec 2026, 20:45Z). The block first
   registered, 1,301,201 to 1,301,300, overlapped main's `s1a-repair-screen-free-check`
   (1,301,201 to 1,301,240). The rest moved to 1,301,301 to 1,301,400, with an amendment in the
   pre-registration before those runs: M180 against S180 1,301,311, limp-hu's repeat 1,301,321,
   LBR6-wide-T 1,301,341, the arena 1,301,351. The runs already done share no deals with the
   free check (the amendment says why). P2 is therefore on other deals than C's, which the
   design allows: P2 is read on its own.
6. **The host** ran 1.37 to 1.41 times slower than #153's. So times compare within this study,
   not with #153's.
7. **Container-hours**: Stage 1 was estimated at 13.5 (training 7.4, evaluation 6) and took
   16.7 hours of wall time, from S64's training (05:07Z) to the driver's end (21:47Z).
   About 2.6 of them were lost to the restarts and the seed move (the longest, 12:02 to 14:06Z),
   so the work itself took about 14.1: training 9.5 (7.5 logged, plus about 2.0 in the session
   the second restart cut) and evaluation about 4.6. The extra added 0.4 (25.8 minutes). Most
   of the overrun is training on the slower host, plus the three restarts. No step was
   reordered for it.
8. **The extra was added after P2** (written into the pre-registration at 21:15Z, before it
   ran, descriptive, with no rule). It used three of the block's seeds again (P2's tables, on
   purpose, to pair with P2), changed no rule and no Stage 2 condition, and nothing in Stage 1
   is reread through it except as description.
9. **The per-hand rows** of the 50 to 60 MB run files are kept compacted in the repository
   (`compact.py`: the replayed-6 values to 4 decimals, the decks and the tags the analysis
   reads). Every class and scope figure of C, D, the repeats and the extra reproduces from
   them, by table and pooled, within 0.0001 bb/100. B's and the audit's per-hand files are
   not kept (their summaries are).

## 15. Files

`limps_approx/` (README there): the scripts, and `results/`:
- each measurement's summaries;
- the per-hand rows of C, D, the repeats and the extra (`results/rows/`, compacted);
- the driver's log (`steps.jsonl`, the restarts in it) and the training log (`train.jsonl`).

The trained files (S64, S180, M8 to M180; 0.3 to 0.9 GB each), B's and the audit's full
per-hand files and the k10 tables are in this container only. If it's reclaimed while Stage
2 is held:
- (c) is unaffected: it trains new files on rebuilt k10 tables (checksums in the pre-registration) and pairs with Stage 1 through `results/rows/` and LBR6's per-deal rows;
- (b) would retrain M180 for its repeat (5.6 h), or pair with the extra's rows only.

## 16. Stage 2(c): the second trainings (6 Dec 2026)

Pre-registration: `experiments.md`, "S1a: cheap approximate limp handling, Stage 2(c) second
trainings". S' (training seed 1,301,301) and M' (1,301,302) on Stage 1's specs, trainer and
k10 tables (sha256s in `limps_approx/results/stage2_files.sha256`). Every table run is on P2's
deals (1,301,311), so each pairs hand by hand with Stage 1's runs there. Units: bb/100, the
training tables pooled (the mean of the tables), replayed 6 times. The stops and restarts are
in section 18.

**The primary reading: INCONCLUSIVE.** Each 180M file's class A against S64 on 1,301,311:

| Arm | File | Class A against S64 |
| --- | --- | --- |
| S | S180 (Stage 1) | +3.28 ± 0.71 |
| S | S'180 | +1.89 ± 0.93 |
| M | M180 (Stage 1) | +3.70 ± 0.94 |
| M | M'180 | +2.96 ± 0.91 |

Δ = +0.75 with SE 0.78 (pooled two-sample t, 2 degrees of freedom). The one-sided 97.5% lower
bound is -2.63, not above 0, so it doesn't PASS. The one-sided 95% upper bound is +3.04, not
under 2, so it doesn't FAIL. As the pre-registration expected, two runs an arm can't settle a
difference this size. There was no PASS, so no re-read on 1,301,371
(`limps_approx/results/stage2/c_primary.json`).

**Beside it, with no rule.** T is the total, A and B the classes, G class A at the original
tables minus at the twin tables, paired:

| Reading | T | A | B | G |
| --- | --- | --- | --- | --- |
| P2 (Stage 1: M180 against S180) | -1.46 ± 1.29 | -0.16 ± 0.84 | -1.30 ± 0.98 | +0.58 ± 0.94 |
| P2' (M'180 against S'180) | +0.97 ± 1.25 | +1.37 ± 0.84 | -0.40 ± 0.92 | +2.38 ± 0.93 |
| X (Stage 1: S180 against S64) | +6.54 ± 1.00 | +3.28 ± 0.71 | +3.27 ± 0.72 | +2.78 ± 0.79 |
| X' (S'180 against S'64) | +4.78 ± 1.04 | +3.60 ± 0.73 | +1.17 ± 0.73 | +3.02 ± 0.80 |
| P1' (M'180 against S'64) | +6.53 ± 1.32 | +5.43 ± 0.91 | +1.09 ± 0.96 | (no twin run) |

- P2' doesn't meet rule 2's first half (T +0.97, under 2 SE). Its B is within 2 SE, so P2' is
  limp handling alone (rule 3's last bullet). Its G, +2.38 ± 0.93 (z 2.56), is over 2 SE, where
  P2's was +0.58: the second pair of trainings reads a limped-pot gain at equal iterations that
  the first pair didn't.
- X' repeats the extra: S's own tree, trained from 64M to 180M, gains +3.60 in class A
  (Stage 1: +3.28) and +3.02 in G (+2.78).
- P1' is the limp patch over its own S'64: +5.43 in class A. P1 (Stage 1, other deals) was
  +2.60 ± 0.94.

**Training noise, paired by deal** (the same deals, Stage 1's file minus Stage 2's):

| Difference | T | A | B | σ_T reading, class A |
| --- | --- | --- | --- | --- |
| P2' minus P2 | +2.43 ± 1.66 | +1.53 ± 1.11 | +0.90 ± 1.24 | |
| X' minus X | -1.77 ± 1.37 | +0.33 ± 0.97 | -2.10 ± 0.97 | |
| S180 minus S'180 (against S64) | +3.00 ± 1.24 | +1.38 ± 0.86 | +1.62 ± 0.91 | 0.77 |
| M180 minus M'180 (against S64) | +0.99 ± 1.30 | +0.74 ± 0.85 | +0.25 ± 0.99 | 0 |

The σ_T reading is sqrt((d² - SE²)/2) from one difference (1 degree of freedom): a reading, not
an estimate. E's (M45 against M45', Stage 1) was +3.16 ± 1.45, a reading of 2.0. At 180M the
class-A training noise reads smaller than at 45M. The four run scores' spread is sd 0.98
(arm S) and 0.52 (arm M), about what the deals alone give, since the pooled t ignores the
pairing.

**LBR6-wide-T** (4,000 deals on 1,301,341, Stage 1's deals; De is the exploiter's gain over the
base, paired by deal; rule 7 flags a 95% upper bound over +20):

| File | Base | De (all-in equity) | 95% upper | Flag |
| --- | --- | --- | --- | --- |
| M'180 | S'180 | -9.6 ± 12.2 | +14.4 | no |
| S'180 | S'64 | +12.5 ± 7.7 | +27.6 | yes |
| S'64 | S64 | +15.6 ± 11.5 | +38.3 | yes |
| S'180 | S64 | +28.1 ± 11.9 | +51.4 | yes |
| M'180 | S64 | +18.6 ± 11.9 | +41.9 | yes |

Stage 1 had M180 against S180 at -2.3 and S180 against S64 at +4.8 (both flagged on the
letter). S'64 is a second training of S64's own spec, and LBR6 already reads +15.6 between
them, so the comparisons against S64 carry that training noise too. The limp tree is no more
exploitable than S's at equal iterations, in either training.

**The arena** (20,000 deals on 1,301,351, all-in equity, Stage 1's deals):

| File | Stage 1 | Stage 2(c) |
| --- | --- | --- |
| S64 / S'64 | +184.4 ± 6.7 | +198.0 ± 6.6 |
| S180 / S'180 | +179.7 ± 6.3 | +180.5 ± 6.2 |
| M180 / M'180 | +202.3 ± 6.6 | +196.4 ± 6.6 |
| `route:S64;M180;all` / `route:S'64;M'180;all` | +201.0 ± 6.6 | +201.2 ± 6.5 |

M minus S at 180M over the two trainings: +19.2, SE 3.0 (pooled t, 2 degrees of freedom,
descriptive; the four runs share the deals). In the arena, against `call` and the loose mixes,
the limp tree's gain repeats. Two trainings of one spec can differ by more than that SE, though: S'64 is +13.6
over S64.

**CPU** (`limps_approx/results/train.jsonl`, 4 threads): M' took 73,813 CPU seconds over its six
sessions (20.5 CPU-hours). S' took 16,149 (64M to 120M) and 16,838 (120M to 180M). Its 64M
sessions were cut by restarts and only the last one's 1,713 are logged; S's own 64M took 19,395.

**What (c) says.** At the training tables the question stays open: one pair of trainings reads no
limped-pot gain at equal iterations (P2), the other reads one (P2', G z 2.56), and the screen over
both is inconclusive. Against `call` and the loose mixes (the arena) the limp tree is ahead in
both trainings. The training noise at 180M reads smaller than E's at 45M.

## 17. Stage 2(b): a coarse patch (6 Dec 2026)

Pre-registration: `experiments.md`, "S1a: cheap approximate limp handling, Stage 2(b) a coarse
patch".
- **The k5 tables:** `abstraction-build build --buckets 5`. Every setting but the buckets matched
  k10's build log, checked before training. The sha256s are in `stage2_files.sha256`.
- **M5:** M's spec (training seed 1) on the k5 tables, to 180M.
- **M5's cost:** 62,644 CPU seconds (17.4 CPU-hours; M' took 73,813). It peaked at 4.8 GB
  resident (M': 6.0 GB) and its file is 0.57 GB (M180: 0.93 GB). The trainer counted 65.0M
  touched slots, against M's 95.9M.

**The primary reading: CAN'T TELL.** Δb is A(M5 against S64) minus A(M180 against S64), paired
deal by deal. Both routers play S64 outside class A, so Δb is also `route:S64;M5;all` minus
`route:S64;M180;all`:

| Deals | Δb | Δb - 2.5 SE | Upper 95% |
| --- | --- | --- | --- |
| P2's (1,301,311) | -2.41 ± 0.92 | -4.72 | -0.89 |
| The repeat (1,301,361) | +0.31 ± 0.88 | -1.89 | +1.76 |

- NO-WORSE needs Δb - 2.5 SE above -2 on both deal sets. P2's deals miss it at -4.72.
- WORSE needs P2's upper bound under -2. It's -0.89.
- So the reading is CAN'T TELL. The bar's LBR condition can't be read, since LBR6 never reaches
  a spot a router changes. That is a stated gap, not a pass
  (`limps_approx/results/stage2/b_primary.json`).

Δb by table, P2's deals then the repeat: mixed +0.12 and -1.46, stations -6.59 and +6.90, nits
-0.44 and +0.92, tags -1.13 and -0.15, lags -1.15 and +0.42, maniacs -2.61 and -2.29, fish247
-5.07 and -2.14. Only maniacs and fish247 are negative both times.

**Beside it.** M5 against S64 on P2's deals reads T +0.60 ± 1.44, A +1.29 ± 0.97 and B -0.68 ±
1.06. On the repeat its class A is +3.14 ± 0.94, against M180's +2.83 ± 0.91 there. M180's class
A on P2's deals was +3.70 ± 0.94.

**The arena** (Stage 1's seed): `route:S64;M5;all` +193.9 ± 6.5 against `route:S64;M180;all`
+201.0 ± 6.6, so k5 minus k10 is -7.1 ± 9.3 (unpaired). Over S64 (+184.4) the k5 router gains
+9.5 ± 9.3, and the k10 router +16.6 ± 9.4.

**The audit of M's tree** (M180 against itself on 1,301,311, the hook of measurement A, all seven
tables; section 2 has S's):
- **Limps:** read as limps 48,241 times of 48,241. S's tree read none of its 48,931 as limps
  (it reads them as opens or calls of an open).
- **Flop pot and SPR:** read at their real size, median ratio 1.00 at every table. S's tree read
  the pot at 2.20 to 2.33 times and the SPR at 0.42 to 0.45. At maniacs the lower quartile of the
  pot ratio is 0.78: bigger multiway pots than the tree's sizes.
- **Decisions off the tree:** preflop 0.6%, flop 2.9%, turn 2.9%, river 3.0% (S's tree: 0.2%,
  1.5%, 1.6%, 1.8%).
- **Class-A flops off the tree:** under 1% at four tables, 4.2% at mixed, 5.2% at lags and 23.7%
  at maniacs (S's tree: 18.5% at maniacs).
- **The limper's range:** the total variation distance between the range the tree believes and
  the real one is 0.69, hands-weighted, against 0.12 from sampling alone (S's tree: 0.65 against
  0.13). The limp tree reads the limp right, but its idea of who limps is as far from the bots'
  as S's: the bots don't limp what equilibrium limps.

**Kevin's list** for every comparison of both stages: `limps_approx/results/stage2/kevin_list.md`
(`report.py`, extended with Stage 2's rows).

**What (b) says.** The k5 patch can't be shown no worse than the k10 one. It loses 2.41 in class
A on P2's deals, ties on the repeat, and the arena points the same way without significance.
- **Saves:** 39% of the patch's slots by the pre-registration's count, 15% of the CPU, 20% of
  the peak memory and 39% of the file.
- **Costs:** up to about 2.4 bb/100 in limped pots at the training tables, not ruled out.

Nothing is adopted.

## 18. Stage 2: stops, deviations and files

- **Stops.** Container restarts 4 to 9 (3 and 4 Dec) were each logged with what was lost:
  - S' lost about 33, 6, 25 to 30 and under 10 minutes; M' started from zero twice.
  - Restarts 5 to 9 came within about 10 minutes of the session going idle. A watch that wakes
    the session (on each step, and every 30 minutes) kept the container up from 6 Dec on: no
    restart in 12 hours.
  - Checkpoints have been every 10 minutes since the sixth restart (#185); Stage 1 used 30.
  - Kevin paused Stage 2 from 4 Dec 08:35Z to 6 Dec 09:54Z to save usage
    (`limps_approx/STATUS.md`). M' then started from zero. Every file was checked against
    `stage2_files.sha256` before the resume.
- **The code.** After #173 merged, the drivers ran from main's tree. Its one change they use,
  `compare.py` in #180, alters only how `search6:` workers start; blueprint and route agents fork
  and preload as before. `report.py` gained Stage 2's rows, which is analysis only.
- **CPU.** S'64's first two pieces are estimated (`results/unlogged_training.json`, about 13,880
  s); every other session is logged.
- **Not run, as pre-registered:** (c)'s re-read on 1,301,371 (no PASS), and LBR6 for (b).
- **Cost.**
  - (c): about 3.3 h of S' training, 5.2 h of M' and 1.6 h of runs, against 11.3 estimated.
  - (b): 4.4 h of M5 and 0.7 h of runs, against 6.5.
  - All at $0, in this container.
- **Files** (`limps_approx/results/`):
  - `stage2/`: the summaries, the primary readings (`c_primary.json`, `b_primary.json`), LBR6's
    reports and rows, the arenas, the audit's summary, the k5 build log, Kevin's list;
  - `rows/c2/` and `rows/b2/`: the compacted per-hand rows;
  - `stage2_files.sha256`, `steps.jsonl` and `train.jsonl`.

  The trained files and the k5 and k10 tables are in this container only.
