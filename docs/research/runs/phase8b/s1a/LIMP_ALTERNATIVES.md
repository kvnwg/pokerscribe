# S1a: limps without the whole tree (2 Dec 2026)

For Manager Fred, on Kevin's request of 2 Dec 2026: before choosing among limp options A (off),
B (the index layout, $16 to $72) and D (the dense layout with the full average, 512 GB), find
whether limped pots can be supported without making the whole blueprint 7.3 times larger. $0,
this container's 4 cores; no paid or cloud run. Pre-registered in `docs/research/experiments.md`
("S1a: limps without the whole tree, pre-registered") before any evaluation; seeds
`s1a-limp-alternatives` (1,301,701 to 1,301,780). Scripts and results:
`limp_alternatives/`. The Mac brief: `MAC_LIMPS.md`.

**In short** (3 Dec 2026):

- **At lab scale and equal compute, no EV is lost to limps.** G(L), what full limp support gains
  in the hands where a bot limped, net of the same deals without the limp, is -3.91 ± 1.14 bb/100
  at the training tables (z -3.4), -1.31 ± 1.18 on fresh seeds, -2.61 ± 0.82 over both: full
  limps do worse there than reading a limp as the open, not better (section 3.1, 3.5).
- **The decision rules**: (1) not material; over the line, yes: the 95% upper bound of G(L) at
  a table reaches +6.78 (fish247), and +10.48 (stations) on fresh seeds, so that goes to Kevin.
  (2) Recovery doesn't apply: **nothing cheap recovers EV, because none is measurably lost.**
  (3) The totals against S are equal within noise (L -8.86, M -8.61, F -8.78, each about ± 1.5), so
  memory ranks them: F 2.16x, M 2.49x, L 7.32x; F carries E2's flag and E3's collapse. (4) The
  repeat (an extra here) keeps the sign at a third of the size.
- **The caveat Manager Fred asked for, and it holds for all three trees**: at equal compute the
  bigger trees are thinner everywhere. L, M and F all lose outside the limped hands too (class B
  -4.94, -3.75, -5.73) and visited 7 to 15% of their information sets against S's 16%. G nets
  out the same deals without the limp, but not the thinness of the limp subtrees, so a negative
  G partly measures undertraining. It is not proof that limps are worthless at full compute.
- **One training per tree** (training seed 1, 4 threads, each): in `EVALUATION.md`'s terms this
  compares training configurations (case B) on one run an arm, and every SE here is evaluation
  noise only. The training-seed noise of the training tables and the arena on these trees is
  not measured anywhere, so every gap between trees (G, the totals, M against L, the arena's
  opposite sign) can contain training noise of unknown size. On LBR6-wide-T it is measured at
  this lab scale: about 13 bb/100 a run (95% 2.5 to 94), so E2's differences and F's flag are
  within it. The repeat used fresh evaluation seeds (new deals) on the same four files, not new
  trainings: L's 2.5 SE move between the two seed sets is therefore evaluation noise beyond the
  stated SEs, not training noise, which would shift both seed sets alike.
- **M (merged limp lines) is L at a third of the memory**: the same G and total (paired
  differences +0.01 ± 1.17 and +0.25 ± 1.54), every limp on the tree, 88 GB of full average on
  the 128 GB machine. **F (`first_in`)** is level at the tables but loses 153 bb/100 in the arena
  (a second limp read as a raise, from the big blind).
- **Robustness** (LBR6-wide-T): no limp tree measures more exploitable than S; F's bound crosses the
  +20 flag by 0.8. **Arena**: L and M do better than S (+16.7 and +20.5, z 1.7 and 2.1), the
  opposite sign to the tables.
- **Coverage**: a quarter of all hands have a limp before us; 70% of those have one limper (what
  `first_in` keeps); seat restrictions keep 4.5 to 33%; part (c) could act, preflop only, in at
  most 49%. **Arm P was not run**: its leaf build would take about 43 hours here.
- **Extras**: the limp trees without their own limps (alternative (i)) change little pooled
  (+0.4 to +1.1) and G stays negative; S without its over-limps gains nothing clear
  (+0.26 ± 0.34).
- **Recommendation** (section 6): keep limps off the tree for now; run the Mac brief (about
  2 hours of the Mac, $0); if limps go on the tree later, M rather than L.

## 1. The alternatives: memory, cost, limits, work

Sizes from `blueprint size --players 6 --stack 100 --menu six-lean --buckets 200 --limp RULE`
(measured; the new rules are prototypes built for this, `abstract_game::Limp::Limited` and
`Limp::Merged`, off by default), or counted by `examples/limp_merge_sizes.rs` (the layouts not
built as trees: "counted"). Memory at k200: the full average everywhere (12 bytes a slot, today's
layout, what option D pays for), and the strategy file (2 bytes a slot). Training at full scale:
`six-lean` took about 64 core-hours to its stop stage (ROADMAP section 13); the low end scales
that by the slots, the high end by Pluribus's rate, 4.4 times more (the range ROADMAP's R1 used,
$16 to $72 for full limps); dollars at $0.024 a core-hour where the full average fits the
128 GB machine, $0.035 on the 512 GB machine otherwise. An estimate, not a measurement: the
work an iteration and the iterations to the stop rule both change with the tree.

| Approach | Slots, k200 | vs today | Full average; file | Machine | Core-hours (low to high) | Dollars | Limps on the tree | Work |
| --- | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| Today, `six-lean` (S: the small blind completes; any other limp read as the 2.5bb open) | 2.94 B | 1.00 | 35.3 GB; 5.9 GB | 128 GB | 64 | $1.5 | SB only | none |
| **Full limps** (`everyone`, L; options B and D) | 21.52 B | 7.32 | 258.3 GB; 43.0 GB | 512 GB | 468 to 2,061 | $16 to $72 | all | built (PR #137) |
| (i) We never limp, read theirs | 21.52 B | 7.32 | as full | 512 GB | as full | as full | all (theirs) | a play-time switch |
| (iii) One limper (`first_in`, F) | 6.36 B | 2.16 | 76.3 GB; 12.7 GB | 128 GB | 138 to 609 | $3.3 to $15 | the first limp; a second read as a raise | built here |
| (iii) Up to 2 limpers (`limited:all:2`) | 10.28 B | 3.50 | 123.4 GB; 20.6 GB | 512 GB (128 too tight) | 224 to 984 | $8 to $34 | two limps | built here |
| (iii) Up to 3 limpers (`limited:all:3`) | 14.54 B | 4.94 | 174.5 GB; 29.1 GB | 512 GB | 316 to 1,392 | $11 to $49 | three | built here |
| (vi) BTN and SB, one limper (`limited:btn+sb:1`) | 2.95 B | 1.00 | 35.4 GB; 5.9 GB | 128 GB | 64 to 283 | $1.5 to $7 | BTN, SB | built here |
| (vi) BTN, SB, CO, one limper | 3.02 B | 1.03 | 36.2 GB; 6.0 GB | 128 GB | 66 to 289 | $1.6 to $7 | CO, BTN, SB | built here |
| (vi) BTN, SB, CO, two limpers | 3.09 B | 1.05 | 37.1 GB; 6.2 GB | 128 GB | 67 to 296 | $1.6 to $7 | CO, BTN, SB | built here |
| (vi) BTN, SB, CO, HJ, one limper | 3.43 B | 1.17 | 41.2 GB; 6.9 GB | 128 GB | 75 to 329 | $1.8 to $8 | all but UTG | built here |
| **(ii)/(v) Merged limp lines** (`merged`, M: every limp; after the flop, limp lines that reach the same state share one tree) | 7.33 B | 2.49 | 88.0 GB; 14.7 GB | 128 GB | 160 to 702 | $3.8 to $17 | all | built here |
| (v) Merged, reusing `six-lean`'s own postflop where a limp line reaches its flop state | 6.41 B | 2.18 | 76.9 GB; 12.8 GB | 128 GB | 139 to 613 | $3.3 to $15 | all | counted; a few days |
| (ii) Full limps, limped pots at 10 / 20 / 50 buckets after the flop | 3.96 / 4.88 / 7.65 B | 1.35 / 1.66 / 2.60 | 47.5 / 58.6 / 91.9 GB | 128 GB | 86 to 733 | $2.1 to $18 | all | counted; a bucketer by line, about a week |
| (ii)+(v) Merged, limped pots at 10 / 20 / 50 buckets | 3.25 / 3.46 / 4.11 B | 1.10 / 1.18 / 1.40 | 39.0 / 41.5 / 49.3 GB | 128 GB | 71 to 393 | $1.7 to $9 | all | counted (from the merge's counts); a week or more |
| (iv) Part (c): two-player preflop search on today's tree (`pfsearch:`, P) | 2.94 B | 1.00 | as today, plus the preflop leaf tables | 128 GB | 64 (+ a leaf build, + solves at play) | $1.5 | none: a limp is solved, preflop only, once two players are left | built (PR #143; the lab used its commit a3d8089) |
| (iv) Search every limped pot at play time | 2.94 B | 1.00 | as today | 128 GB | 64 (+ play-time solves) | $1.5 | none (solved) | weeks: preflop search of three or more players is deferred; postflop multiway search is Phase 8b's |
| (v) Mark 3's postflop through the open (what play does today) | 2.94 B | 1.00 | as today | none | 0 | $0 | none | none |

What the rows mean, and what each leaves out:

- **(i) Separating our limps from theirs saves no memory.** In a self-play blueprint the
  subtrees after a limp are where every seat's limp leads, ours and theirs; to read an
  opponent's limp at the right pot, the tree needs the limp node and everything below it, and
  the strategy found there is the one every seat plays. What is left is a play-time choice: never
  limp ourselves (renormalize over fold and raise). Pluribus found limping a mistake for every
  seat but the small blind (main paper, p. 890), so the switch should rarely act; the lab
  measures how often L limps (section 3).
- **(iii) Restricting the number of limpers** cuts the tree to 2.2, 3.5 or 4.9 times. The first
  limp is read right; a limp behind it is off the tree and read as the raise above it (a misread
  like today's, one level later). At the training tables, most class-A hands have one limper
  before us (section 3 gives the shares).
- **(vi) Restricting the seats** is almost free (1.00 to 1.17 times) but the training tables'
  bots limp from every seat: an UTG or HJ limp is still read as the open. Its value is the share
  of real limps it covers, measured in section 3.
- **(ii) and (v) Merging the limp lines after the flop** keeps every limp on the tree and every
  pot right, and gives up perfect recall of the preflop order among limp lines: two preflop
  sequences that start the flop with the same players in and the same chips put in (for example
  UTG limp, BTN limp, blinds in, against HJ limp, CO limp, ...) play one postflop strategy. The
  six-lean lines (raised pots, the small blind's complete) keep their own trees. That costs
  2.49 times, and the full average fits the 128 GB machine (88 GB), so no new memory layout is
  needed. Reusing `six-lean`'s own postflop where a limp line meets one of its flop states saves
  a little more (2.18 times; 1,628 of 8,553 limp flop starts are also `six-lean`'s).
- **(ii) Fewer buckets in limped pots** (the dedicated sub-abstraction, as Gibson's
  three-player agents did the other way round, finer buckets on the sequences that matter) cuts
  the full tree to 1.35 times at 10 buckets, and the merged one to 1.10 times. It needs a bucketer
  that depends on the betting line (today's takes the street only): the trainer, the file and
  play all change. Not built; the cost of coarse buckets in limped pots is not measured here.
- **(iv) Solving limped pots at play time** needs no memory in the blueprint. Part (c)
  (`search::table_preflop`, `pfsearch:<file>`, PR #143; the lab used its commit a3d8089) is the piece that exists: once
  the pot is down to two players after another seat's action more than a big blind from every
  menu size (a limp counts, the smallest open being 2.5bb), it solves the rest of the preflop
  with the folded seats' chips dead and the flop valued from the file's preflop leaf tables; after
  the flop the blueprint plays, reading the limp as the open as today. So it can fix a heads-up
  limped pot's preflop decisions (the big blind against one limper; an isolation raise called by
  the limper alone), and nothing in a pot of three or more, nor any postflop decision: the pot
  and ranges after the flop are still read through the open. Searching three or more players
  preflop (Pluribus allowed up to four) is deferred, and postflop multiway search is Phase 8b's
  work; leaves for limped states would still need values the tree without limps doesn't have.
  Section 3 gives the share of class-A hands it can reach, and arm P its effect in the arena.
- **(v) Reusing the heads-up blueprint** fits only limped pots that reach the flop two-handed
  (a limper against the big blind), at 200 big blinds and without the folded blinds' dead money;
  section 3 gives the share of limped pots that are heads-up at the flop.

## 2. How the lab measured it

As pre-registered. Four lab blueprints of `six-lean` (6 players, 100bb) on the same k10 tables
and training settings (the free check's), differing only in the spec's `limp`: **S** (today's
tree, Mark 3's: a limp by any seat but the small blind is read as the 2.5bb open), **L** (full
limps), **F** (`first_in`) and **M** (`merged`). S trained 64M iterations in one session:
14,106 CPU seconds (3.92 core-hours, 1.7 GB at its peak). L, F and M trained to the same CPU
seconds (two sessions to 16M, then one to the matched count):

| Agent | `limp` | Iterations | CPU seconds | vs S | Sessions (CPU s) | Peak memory | File (k10) | Information sets visited |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: | --- |
| S | `small_blind` | 64M | 14,106 | 1.000 | one (wall 3,734 s) | 1.72 GB | 0.32 GB | 11.8M of 75.5M (15.7%) |
| L | `everyone` | 47M | 15,517 | 1.100 | 2,135 + 2,451 + 10,931 | 9.88 GB | 2.35 GB | 38.4M of 549.8M (7.0%) |
| F | `first_in` | 47M | 13,782 | 0.977 | 2,077 + 2,434 + 9,271 | 3.82 GB | 0.69 GB | 21.4M of 162.7M (13.2%) |
| M | `merged` | 45M | 14,653 | 1.039 | 2,150 + 2,528 + 9,976 | 5.77 GB | 0.93 GB | 31.5M of 213.1M (14.8%) |

L's last session ran slower an iteration than its 8M to 16M session (the estimate the rule uses),
so it ended 10% over S, outside the 5% tolerance; as pre-registered it is reported as is. The
excess favours L. Builds and a size count ran beside some sessions (a few minutes in all), which
slows wall time, not CPU seconds.

- **E1, the training tables**: `limp_alternatives/limp_tables.py`, tools/compare.py's paired
  duplicate comparison (replayed 6 times, 100bb), each of L, F and M against S at the seven
  training tables, 20,004 hands a table (the first run took 114 s, well under the 12 minutes
  that would have halved it), seeds 1,301,701 to 1,301,707. Every hand is tagged before the two
  agents can differ: **class A** when a bot limped before the agent's first action.
  The **twin tables** are the same bots and the same deals with every such limp turned into a fold;
  class A is the same set of deals at both (checked hand by hand). **G(Y)** = Y's class-A gain over
  S at the original tables minus its gain on the same deals at the twin tables: what Y gains
  because the limp is there, net of whatever Y gains in those hands anyway (its bigger tree's
  thinner training, a loose bot at the table). G(L) is the EV that S, and so today's reading,
  loses to limps.
- **E2, LBR6-wide-T** (it limps, and opens to 2, 3.5 and 5bb): 4,000 deals against each agent,
  seed 1,301,721, paired by deal. BR6 is not used: it compares strategies of one tree.
- **E3, the arena**: each agent against `mixed`, `mixed-loose`, `call`, `tag` and `tag-loose`
  (three of them limp), 20,000 deals, seed 1,301,731; arm P (S with part (c)'s preflop search)
  on the same deals was pre-registered, but its leaf build couldn't finish in the 2 hours allowed
  (section 3.4).
- **One training per tree.** S, L, F and M were each trained once, on training seed 1 and 4
  threads (not reproducible bit for bit on 4 threads, `MAC_LIMPS.md`). The comparison is of
  training configurations (case B in `EVALUATION.md`, 3 Dec 2026) on one run an arm: every SE
  in section 3 counts the deals, not the trainings, so the gaps between trees can hold training
  noise of unknown size (unmeasured for the training tables and the arena; about 13 bb/100 a
  run on LBR6-wide-T, section 3.3). Every fresh seed in this study is an evaluation seed.
- AIVAT is not used: three of the four menus have limps, outside its approval; every figure is
  the plain one (luck-adjusted replays at the tables, all-in equity in the arena and LBR6).

## 3. What the lab measured

### 3.1 E1: the EV lost to limps, at the training tables

Each Y against S, pooled over the seven training tables (the mean of the tables), bb/100 over all
hands, luck-adjusted replays (6), deck-clustered SEs, 20,004 hands a table:

| Y against S | Memory, k200 | G(Y) | z | Total | Class A, original | Class B, original | Twin total | Own limps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| L, full limps | 7.32x | -3.91 ± 1.14 | -3.43 | -8.86 ± 1.46 | -3.92 ± 1.03 | -4.94 ± 1.03 | -4.06 ± 1.10 | 8,251 |
| M, merged | 2.49x | -3.91 ± 1.15 | -3.40 | -8.61 ± 1.47 | -4.85 ± 1.05 | -3.75 ± 1.03 | -4.24 ± 1.11 | 8,012 |
| F, `first_in` | 2.16x | -1.76 ± 1.10 | -1.59 | -8.78 ± 1.46 | -3.05 ± 1.01 | -5.73 ± 1.04 | -5.62 ± 1.13 | 10,431 |

Own limps: the hands (of 140,028) where Y called the big blind before any raise from outside the
blinds, open or behind a limper; S does it 1,070 times (reading a limp as the open, it sometimes
calls it). G by table:

| Table | Class A | G(L) | G(M) | G(F) |
| --- | ---: | ---: | ---: | ---: |
| mixed | 22.8% | -0.35 ± 2.30 | -0.69 ± 2.33 | -3.21 ± 2.42 |
| stations | 56.4% | -19.05 ± 5.95 | -15.40 ± 6.18 | -4.38 ± 5.97 |
| nits | 6.7% | +0.10 ± 0.31 | +0.61 ± 0.30 | -0.64 ± 0.30 |
| tags | 5.8% | -1.46 ± 0.70 | -0.79 ± 0.50 | -1.20 ± 0.68 |
| lags | 11.7% | -4.23 ± 1.64 | -4.28 ± 1.77 | -2.73 ± 1.41 |
| maniacs | 18.9% | -3.55 ± 3.37 | -5.37 ± 3.19 | -2.37 ± 3.04 |
| fish247 | 51.7% | +1.15 ± 2.88 | -1.44 ± 2.75 | +2.21 ± 2.56 |
| Largest 95% upper bound | | +6.78 (fish247) | +3.95 (fish247) | +7.31 (stations) |

**The decision rules, as pre-registered:**

1. **Material: no.** G(L) is -3.91 ± 1.14, 3.4 SEs below zero: at lab scale and equal compute,
   full limp support loses in the hands with a limp, against reading the limp as the open.
   **Over the line: yes.** G(L)'s 95% upper bound is +6.78 at fish247 (and +4.16 at mixed), so
   at those tables the noise leaves room for S losing more than 2 bb/100 to limps. That goes to
   Kevin (section 5).
2. **Recovery: does not apply**, G(L) not being material; the alternatives are told apart by
   memory and robustness. In the ratio's terms M gets exactly what L gets (the same G) at a
   third of the memory, and F's G is the least negative.
3. **Ranking by the plain total**: L -8.86, M -8.61, F -8.78, each ± 1.47: the same within
   noise, all about 9 bb/100 under S at equal compute. Then memory: F (2.16x), M (2.49x), L (7.32x).
4. **Repeat**: not required; run as an extra (section 3.5): the same sign, at a third of the
   size (-1.31 ± 1.18 on fresh seeds; both seed sets together -2.61 ± 0.82).

**What this does and doesn't show.** The negative G partly measures undertraining. At equal
compute the three bigger trees are thinner everywhere: they lose in class B as well (-3.8 to
-5.7), they visited 7 to 15% of their information sets against S's 16%, and they still limp
themselves 8,000 to 10,400 times (Pluribus's blueprint dropped limping outside the small blind
only after long self-play). G nets out what Y gains or loses in the same deals without the limp,
but not the thinness of the limp subtrees themselves, which only the bots' limps reach. So: at
lab scale and equal compute, putting limps on the tree doesn't pay, in any of the three shapes;
that is not proof that it wouldn't at full compute, where the limp subtrees get many more
visits. The Mac brief (section 7) measures the other side at full scale: Mark 3 against S.

**Where the difference comes from** (`first_moves.py`, stations, E1's deals, raw results
without replays, so a description only): in class A, S folds 70% of hands, checks the big
blind 16% and over-limps 6%. In about 500 hands both L and M over-limp behind the limper where
S folds (reading the limp as the 2.5bb open), and lose 3 to 4 bb on each against callers who
don't fold. In the 1,550 hands where both check the big blind, L does 1.3 bb a hand worse
than S afterwards and M 0.6 better: there the difference is the postflop play in the limped
pot. Where S over-limps and the limp trees fold, S loses 10 to 12 bb a hand; but those are the
hands the limp trees chose to fold, and removing S's over-limps as a whole gains nothing clear
(extra (e), section 3.7).

### 3.2 Which limps each cheap tree keeps (coverage, from E1's tags)

| Table | Class A | 1 limper | 2 | 3+ | A preflop decision with two players left | Our first decision two-handed | Two-handed at the flop | `first_in` keeps | BTN, SB, one | + CO | + HJ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| mixed | 22.8% | 87.7% | 11.5% | 0.7% | 71.8% | 6.9% | 52.4% | 87.7% | 5.7% | 18.3% | 43.3% |
| stations | 56.4% | 53.7% | 32.0% | 14.3% | 25.6% | 2.6% | 24.4% | 53.7% | 2.7% | 9.6% | 24.1% |
| nits | 6.7% | 96.7% | 3.3% | 0.0% | 90.3% | 18.6% | 61.6% | 96.7% | 12.8% | 29.3% | 55.5% |
| tags | 5.8% | 96.1% | 3.6% | 0.3% | 90.6% | 14.5% | 51.8% | 96.1% | 10.3% | 27.6% | 53.6% |
| lags | 11.7% | 93.3% | 6.3% | 0.3% | 82.2% | 7.0% | 35.1% | 93.3% | 4.4% | 17.8% | 44.3% |
| maniacs | 18.9% | 84.4% | 14.4% | 1.2% | 77.5% | 1.0% | 25.1% | 84.4% | 1.5% | 7.2% | 28.5% |
| fish247 | 51.7% | 63.8% | 28.7% | 7.5% | 37.9% | 6.0% | 35.0% | 63.8% | 5.3% | 14.7% | 32.5% |
| All hands | 24.9% | 70.2% | 22.6% | 7.1% | 49.4% | 5.3% | 34.4% | 70.2% | 4.5% | 13.9% | 33.2% |

Shares after "Class A" are of class-A hands. The limpers' seats over all tables: UTG 41.7%, HJ
28.5%, CO 18.6%, BTN 11.2% (the small blind's complete is not a limp here). Two limpers at most
(`limited:all:2`) keeps 92.9% of class-A hands, three 99.2%.

- **(iii) `first_in`** reads every limp right in 70% of class-A hands (one limper); in the rest
  the second limp is off its tree.
- **(vi) Seat restrictions** keep little at these tables: the bots limp most from UTG and HJ.
  BTN and SB with one limper keeps 4.5%, adding CO 13.9%, adding HJ 33.2%.
- **Part (c)** can act at most in the 49.4% of class-A hands where some decision before the flop
  had two players left (a bot's or ours; ours is a subset), and at least in the 5.3% where our
  first decision is already two-handed (in the big blind against a lone limper, mostly). In none
  of them does it change the play after the flop.
- **(v) A heads-up blueprint after the flop** would fit the 34.4% of class-A hands that reach the
  flop two-handed (at 200bb, without the dead blinds).

### 3.3 E2: LBR6-wide-T (robustness)

LBR6-wide-T against each agent on the same 4,000 deals (24,000 hands, seed 1,301,721); De is the
win against Y minus the win against S, paired by deal (`e2.py` on `--deal-rows`), bb/100:

| Agent | LBR6-wide-T wins (all-in equity) | A6 | De | De, A6 | De's 95% upper bound | LBR6's limps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S | +341.1 ± 12.7 | +347.3 ± 9.8 | | | | 50 |
| L | +322.7 ± 12.3 | +325.0 ± 9.4 | -18.4 ± 12.2 | -22.3 ± 9.5 | +5.5 | 85 |
| F | +337.5 ± 12.6 | +330.0 ± 9.9 | -3.6 ± 12.4 | -17.3 ± 9.9 | **+20.8: flag** | 102 |
| M | +329.6 ± 12.9 | +333.7 ± 9.7 | -11.5 ± 13.2 | -13.6 ± 10.0 | +14.4 | 122 |

None of the limp trees is more exploitable than S by this measure; all three point the other
way (L by 1.5 SEs, 2.3 on A6). F's upper bound crosses the pre-registered +20 by 0.8, so F
carries the flag (a flag, not a verdict: Te is not adopted). LBR6 itself limped only 50 to 122
times in 24,000 hands: its wins come from opens and raises, so this says little about limps
specifically. At k10 and 45M to 64M iterations every lab file is very exploitable (+323 to +341).
**Training noise swamps these differences**: `EVALUATION.md` (section 3) measures LBR6-wide-T's
training sd at this lab scale (`six-lean`, k10, 64M, 4 threads) at about 13 bb/100 a run on A6
and 10.6 on all-in equity, so a difference of two single runs carries about 15 to 18 from
training alone, more than any De here; F's flag and the three trees' lower figures are
plausibly training noise.

### 3.4 E3: the arena, and arm P (part (c)'s preflop search)

Each agent in seat 0 against `mixed`, `mixed-loose`, `call`, `tag` and `tag-loose`, 20,000
duplicate deals (120,000 hands), seed 1,301,731, all-in equity; differences against S with an
unpaired SE (conservative, as pre-registered):

| Agent | Wins, bb/100 | Against S | z | By seat (BTN, SB, BB, UTG, HJ, CO) |
| --- | ---: | ---: | ---: | --- |
| S | +183.8 ± 6.6 | | | +172, +127, +234, +157, +192, +221 |
| L | +200.5 ± 7.2 | +16.7 ± 9.7 | +1.72 | +184, +183, +171, +168, +248, +249 |
| M | +204.3 ± 7.1 | +20.5 ± 9.7 | +2.12 | +195, +177, +225, +174, +215, +240 |
| F | +30.8 ± 7.0 | **-153.0 ± 9.6** | -15.97 | +164, +76, **-260**, +81, +42, +82 |
| P (S with part (c)) | not run | | | its preflop leaf build ran at about 700 iterations a second here, 42 to 45 hours to its 112M against the pre-registered 2 hours; stopped after 627 s |

Against these bots L and M do somewhat better than S (z 1.7 and 2.1), the opposite sign to E1's
tables: the arena's `call` bot limps every hand and calls every bet, a different population from
the training tables'. E1 is the pre-registered main figure; E3 says the sign depends on the
opponents.

**F's collapse in the arena is a reading failure of (iii) as built.** On F's tree a second limp
is off the tree and read as the raise above the first, so a pot with several limpers lands F on
lines its training rarely visits. In the big blind with 7-2 offsuit after three limps and the
small blind's complete, F goes all in 35% of the time (8-3 offsuit 41%), where S checks 100%
and 90%. Against a bot that limps every hand and calls every all-in, that costs about
150 bb/100, almost all of it from the big blind. M (+225 in the big blind) and S play those
spots better, but not well: M shoves 9-5 suited 85% there and S shoves 8-3 offsuit 10%. Lines
with three or more limpers are thin in every lab file. A restricted tree needs a better reading
for the limps it leaves off (for example an extra limper read as folded, its chip left in the
pot), and no such reading is built.

### 3.5 L's repeat on fresh seeds (extra (a))

L against S again, original and twin, on the fresh evaluation seeds 1,301,711 to 1,301,717
(new deals at every table), 20,004 hands a table, the same two files (no new training):

| Table | Class A | G(L), E1 | G(L), repeat | Total, E1 | Total, repeat |
| --- | ---: | ---: | ---: | ---: | ---: |
| mixed | 22.6% | -0.35 ± 2.30 | -1.32 ± 2.35 | -1.31 ± 3.62 | -5.83 ± 3.55 |
| stations | 56.9% | -19.05 ± 5.95 | -2.39 ± 6.56 | -25.88 ± 6.42 | -10.72 ± 7.01 |
| nits | 6.0% | +0.10 ± 0.31 | +0.22 ± 0.38 | +2.28 ± 1.41 | +2.53 ± 1.56 |
| tags | 6.2% | -1.46 ± 0.70 | +0.32 ± 0.45 | -2.15 ± 1.79 | -0.47 ± 1.61 |
| lags | 11.3% | -4.23 ± 1.64 | +0.31 ± 1.41 | -7.00 ± 3.20 | -0.37 ± 2.98 |
| maniacs | 18.8% | -3.55 ± 3.37 | -3.36 ± 3.12 | -22.25 ± 5.08 | -3.95 ± 5.00 |
| fish247 | 51.0% | +1.15 ± 2.88 | -2.93 ± 2.68 | -5.68 ± 2.97 | -5.93 ± 3.15 |
| **Pooled** | | **-3.91 ± 1.14** | **-1.31 ± 1.18** | **-8.86 ± 1.46** | **-3.53 ± 1.50** |
| Largest 95% upper bound | | +6.78 (fish247) | +10.48 (stations) | | |

(Class A's share is the repeat's.) Class A in the repeat: -1.40 ± 1.08; class B: -2.13 ± 1.04;
the twin total -1.41 ± 1.13; L limps itself 8,239 times.

- **Rule 4, as written: repeated, narrowly.** The same sign, and |G| = 1.31 over its SE of
  1.18 (z -1.11). Rule 4 asked for the repeat only if G(L) were material, which it isn't, so
  this is reported, not used.
- **The size did not repeat.** G(L) is a third of E1's; the difference, -2.60 ± 1.64 (z -1.6),
  is within noise. The total did worse: -8.86 against -3.53, a difference of -5.32 ± 2.10
  (z -2.5) for the same two files on new deals, nearly all of it at stations (-25.9 against
  -10.7) and maniacs (-22.3 against -4.0, in class B). Those two tables have the largest pots
  and the heaviest tails; the deck-clustered SEs there seem to understate how much a 20,004-hand
  sample moves, so E1's per-table figures at stations and maniacs should be read with about
  twice their stated SE.
- **Both seed sets together** (independent deals, the mean of the two): G(L) -2.61 ± 0.82
  (z -3.2); the total -6.20 ± 1.05; class B -3.54 ± 0.73. The sign stands for these two files:
  at lab scale and equal compute this L does worse than this S, in the limped hands and outside
  them. Whether another training of each would agree is training noise, not measured (section 2).
- **Over the line again**: the repeat's largest table bound is +10.48 at stations (E1's:
  +6.78 at fish247), so the safeguard-1 flag stands on both seed sets, at different tables.


### 3.6 Reading the bots' limps without making our own (extra (d))

Alternative (i) as a play-time switch (`limp_tables.py --no-own-limp`): the limp tree never calls
the big blind before a raise from outside the blinds (its other chances there renormalized), so
it keeps reading the bots' limps on its tree and makes none itself. L, M and F against S again,
original and twin, on E1's seeds and deals (S plays exactly as in E1: its own limps are the same
1,070, table by table). Pooled over the seven tables, bb/100:

| Y against S, no own limps | Own limps | G(Y) | Total | Class B | Against Y with its limps, paired: G | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L | 0 (was 8,251) | -3.43 ± 1.14 | -8.02 ± 1.43 | -4.33 ± 0.99 | +0.49 ± 0.49 | +0.84 ± 0.71 |
| M | 0 (was 8,012) | -3.98 ± 1.13 | -8.21 ± 1.42 | -3.75 ± 1.00 | -0.07 ± 0.51 | +0.40 ± 0.72 |
| F | 0 (was 10,431) | -2.57 ± 1.12 | -7.67 ± 1.45 | -4.90 ± 1.04 | -0.81 ± 0.40 | +1.12 ± 0.65 |

The switch's effect on the total, by table (paired against the same tree with its limps):

| Table | L | M | F |
| --- | ---: | ---: | ---: |
| mixed | -2.75 ± 1.85 | -1.05 ± 1.72 | +0.07 ± 1.96 |
| stations | +4.44 ± 3.11 | -0.69 ± 3.38 | +8.00 ± 2.31 |
| nits | -2.90 ± 0.83 | -2.30 ± 0.70 | -2.66 ± 0.94 |
| tags | -2.43 ± 1.04 | -2.49 ± 1.01 | -5.39 ± 1.11 |
| lags | -1.05 ± 1.63 | +1.71 ± 1.67 | +0.11 ± 1.71 |
| maniacs | +2.87 ± 2.25 | +0.10 ± 2.12 | +2.45 ± 2.26 |
| fish247 | +7.69 ± 1.52 | +7.51 ± 1.59 | +5.23 ± 1.14 |

- **Reading the bots' limps on the tree doesn't help once our own limps are gone.** G stays
  negative for all three (-2.6 to -4.0, z -2.3 to -3.5), and the totals stay about 8 bb/100
  under S. So the trees' deficit is not their own limping: it is their play in the limped pots
  and elsewhere (class B), at this training.
- **Never limping ourselves is about neutral pooled** (+0.4 to +1.1, none over 2 SE) and not
  neutral by table: it gains 5 to 8 bb/100 at fish247 (a table that calls limps and raises
  alike) and loses 2.3 to 5.4 at nits and tags, tight tables (why is not measured here). Pluribus's finding (no limps outside the small blind)
  is for its own population, self-play; against these bots a limp can pay.
- **fish247 without our limps**: G(L) +3.82 ± 2.91, total +2.01 ± 2.94; G(M) +2.32 ± 3.01,
  total -1.44 ± 3.05; G(F) -0.52 ± 2.80, total -6.30 ± 2.91. The one table where a limp tree
  without its own limps is level with S; its largest bounds are fish247's (L +9.52, M +8.21,
  F +4.97), so the over-the-line flag stands there.

### 3.7 S without its over-limps (extra (e))

`first_moves.py` at stations (section 3.1) showed S losing 10 to 12 bb a hand, raw, in the hands
where it over-limps and L or M fold. Extra (e) asked whether removing those over-limps pays,
with no new tree: S with `--no-own-limp` against S itself, original and twin, E1's seeds and
deals. S's 1,070 over-limps become fold or raise in proportion to S's own strategy there (the
switch renormalizes without the call); nothing else changes, and at the twin tables, where no
bot limps, no hand differs.

| Table | Hands that differ | S without over-limps, against S |
| --- | ---: | ---: |
| mixed | 157 | -1.03 ± 0.58 |
| stations | 383 | +0.27 ± 2.06 |
| nits | 40 | -0.09 ± 0.09 |
| tags | 33 | +0.08 ± 0.13 |
| lags | 67 | -0.15 ± 0.32 |
| maniacs | 85 | +0.44 ± 0.48 |
| fish247 | 339 | +2.27 ± 0.89 |
| **Pooled** | | **+0.26 ± 0.34** (z +0.75) |

- **No clear gain.** +0.26 ± 0.34 pooled; the largest table bound is +4.31 (fish247, +2.27 ±
  0.89), and mixed leans the other way (-1.03 ± 0.58). As a change to the agent's play it would
  need the normal bar of CLAUDE.md (2.5 SE in paired simulation, a repeat on fresh seeds, the
  exploiter condition, the held-out tables for judging only); this result is nowhere near it,
  so it is not a candidate on this evidence.
- **Why the raw figure misled** (`first_moves.py --no-own-limp`, raw, E1's deals at stations,
  fish247 and mixed): where S over-limped, the switched S raises small in 55 to 60% of those
  hands and folds in the rest. At stations the folds gain about 6 bb a hand and the raises lose about 3,
  so the two cancel; at fish247 both gain about 2.6; at mixed the folds lose 8 bb a hand (there
  S's over-limps win). The 10 to 12 bb a hand of section 3.1 were the hands that L and M chose
  to fold, a selection by their own reading, not S's over-limps as a whole.
- **Not run**: a fold-only switch (over-limp becomes fold, never raise). The raw split suggests
  it could gain at stations and fish247 and lose at mixed; unmeasured.



## 4. Literature: what published systems did with limps

From the papers themselves (read this session; paraphrased, printed page numbers):

- **Pluribus** (Brown and Sandholm, Science 2019, and its supplement): fold and call were always
  in the tree when legal, in the blueprint and in search (supplement p. 13), so every seat could
  limp. The blueprint tried limping early in self-play and dropped it for every seat but the
  small blind (main p. 890; no frequency or EV given). Preflop off-tree raises were translated
  with the randomized pseudo-harmonic mapping unless they were more than one big blind from every
  blueprint size and four or fewer players remained, when it searched (supplement p. 15, 18).
  Regrets were allocated on first visit except preflop; 38% of the action sequences were never
  visited (supplement p. 3-4, 13).
- **Libratus** (Science 2018; Brown's thesis 2020): detailed first two rounds, nested subgame
  solving for off-tree actions from the turn (p. 421), and a nightly self-improver adding three
  first-round sizes. Whether the blueprint had the small blind's limp is not in what I could read;
  its self-improver subgames left out the opponent's call at the game's first action (thesis
  p. 186). Its predecessor Claudico was named for limping (thesis p. 180).
- **DeepStack** (Science 2017) and **Supremus** (2020): continual re-solving, so opponents' actions
  are never translated; both have call at the first preflop action (DeepStack Table 4, p. 22;
  Supremus Table 2).
- **Student of Games** (2023) and **ReBeL** (2020): call at every decision; off-tree actions added
  to the search tree, no translation.
- **Slumbot** (2013): 11 first-bet sizes, runtime translation; most capacity spent on the betting
  abstraction (sections 5.1-5.2). The later Slumbots' menus are not published in what I found.
- **Gibson's three-player agents** (2013): limit poker, so calls are always on the tree; the 2012
  agent spent fine buckets on the 0.023% of betting sequences that mattered most (frequency times
  pot) and coarse ones elsewhere, with half the information sets of the 2011 agent and better
  results (sections 7.2-7.3). That is (ii)'s idea, the other way round.
- **Translation's cost when exploited**: 1,465 mbb/hand against 119 to 150 for nested solving
  (Flop Hold'em, Brown and Sandholm 2017, Table 4); LBR winning 2,403 mbb/hand from a bot
  exploitable by 90 inside its abstraction (Lisy and Bowling 2017, Table 3). A limp is not a size
  between two sizes, so none of the published mappings covers it; reading it as a fold or a raise
  is untested in the literature.
- **No published system kept limps off its own tree while reading opponents' limps**; every one
  whose preflop menu I could check had the call (Pluribus for all six seats). Waugh et al. (AAMAS
  2009) show abstractions are not monotone: giving either side more actions can make a strategy
  more exploitable when the other side is abstracted too, so the effect of limps has to be
  measured against opponents who limp, not assumed.

Sources, each read here: Pluribus main and supplement (noambrown.com/papers/19-Science-Superhuman.pdf
and _Supp.pdf); Libratus (noambrown.com/papers/17-Science-Superhuman.pdf) and the thesis
(CMU-CS-20-132); Safe and Nested Subgame Solving (arXiv 1705.02955); Ganzfried and Sandholm,
IJCAI 2013; Gilpin, Sandholm and Sorensen, AAMAS 2008; Schnizlein, Bowling and Szafron, IJCAI
2009; Lisy and Bowling (arXiv 1612.07547); Modicum (arXiv 1805.08195); DeepStack (arXiv
1701.01724); ReBeL (arXiv 2007.13544); Supremus (arXiv 2007.10442); Slumbot (AAAI 2013 workshop);
Student of Games (arXiv 2112.03178); Gibson (arXiv 1305.0034); Waugh et al., AAMAS 2009.

## 5. Trade-offs (quality safeguard 1)

Each choice below saves money, memory or time at a possible cost to play. Costs are in bb/100,
with how they were measured. "To Kevin" where the cost could be over 2 bb/100 against some
opponent group, or is unknown (an unknown cost counts as over the line).

| Choice | Saves | Cost to play, bb/100 | Measured by | To Kevin |
| --- | --- | --- | --- | --- |
| **Keep limps off the tree** (option A: a limp read as the 2.5bb open) | the 7.3x tree: 258 GB of full average, the 512 GB machine, $16 to $72 | At lab scale a gain, not a cost: G(L) -3.91 ± 1.14 pooled, -1.31 ± 1.18 on fresh seeds, -2.61 ± 0.82 over both. But the 95% upper bound of the cost reaches +6.78 at fish247 and +4.16 at mixed (E1), +10.48 at stations (the repeat), and the arena points the other way (L +16.7 ± 9.7 over S). At full scale: unknown | E1's G(L) by table and its repeat; E3; the Mac's G(Mark 3 over S) | **Yes**: the bound is over 2 at several tables on both seed sets, the arena's sign is the opposite, and the full-scale cost is unknown |
| **(ii)/(v) merged limp lines** instead of full limps | 2.9x less memory (88 against 258 GB); the 128 GB machine | None detected: G(M) - G(L) = +0.01 ± 1.17 paired (so a cost over about 2.3 is excluded at 95%, at lab scale); totals -8.61 and -8.86; arena +20.5 and +16.7 over S; LBR6 De -11.5 and -18.4. At full scale unknown | E1 paired (`g_diff.py`), E2, E3 | **Yes** if adopted: the bound reaches 2.3 and full scale is unknown |
| **(iii) `first_in`** instead of full limps | 3.4x less memory (76 against 258 GB) | At the tables none: G(F) - G(L) = +2.15 ± 1.16. In the arena -153.0 ± 9.6 against S (its reading of a second limp, from the big blind); LBR6's flag (De's upper bound +20.8); G(F)'s upper bound +7.23 at fish247 | E1, E3, E2 | **Yes**: the arena's collapse and the flag |
| **(vi) limps from some seats only** | memory 1.00 to 1.17x | Not measured (not trained); keeps 4.5 to 33% of class-A hands on the tree at these tables | coverage only | **Yes** (unknown) |
| **(ii) fewer buckets in limped pots** | to 1.10 to 1.66x | Not measured (not built) | none | **Yes** (unknown) |
| **(i) never limp ourselves** (a play-time switch, on any tree) | nothing in memory | Pooled, a gain within noise: +0.84 ± 0.71 (L), +0.40 ± 0.72 (M), +1.12 ± 0.65 (F), paired against the same tree with its limps. By table, a cost of 2.3 to 5.4 at nits and tags (F at tags -5.39 ± 1.11) and a gain of 5 to 8 at fish247. Reading the bots' limps stays a loss (G -2.6 to -4.0) | extra (d), paired by hand | **Yes**, if adopted: the cost is over 2 at nits and tags |
| **S never over-limps** (the same switch on today's tree) | nothing | No clear gain: +0.26 ± 0.34 pooled; mixed -1.03 ± 0.58 (the cost's bound 2.2), fish247 +2.27 ± 0.89 | extra (e), paired | Not proposed. If it were: **yes**, the bound at mixed is over 2 |
| **(iv) part (c)**, preflop search of pots of two, on today's tree | no new tree | Not measured: arm P was not run (its leaf build, about 43 hours here). It can act in at most 49% of class-A hands, preflop only | coverage only | **Yes** (unknown) |
| **The lab itself**: k10, 45M to 64M iterations, one training per tree | the full-scale runs ($16 to $72 for L alone), and three or more trainings per arm | Unknown: the limp subtrees are undertrained at this scale (L visited 7% of its information sets), so the lab's sign may not hold at full compute; and with one training per arm (case B, `EVALUATION.md`) the gaps between trees hold training noise of unknown size at the tables and the arena (about 13 a run on LBR6-wide-T) | the Mac measures Mark 3 against S, not a full-limp Mark 3; training noise not measured | **Yes** (unknown) |
| L's compute 10% over S's | | Favours L; the conclusion doesn't change | `train.jsonl` | no |
| E2 at 4,000 deals | hours of LBR6 | SEs 12 to 13: rules out only a De over about +25 | E2 | no (the flag is reported) |
| E1 at 20,004 hands a table, one seed set | hours of the 4 cores | Not a cost to play: a measurement risk. L's total moved 2.5 SE between the two seed sets, at stations and maniacs, so the stated SEs there look too small | the repeat (section 3.5) | no (reported; the pooled reading uses both seed sets) |

**fish247, as Manager Fred asked** (the table where the over-the-line flag fires): class A is
51.7% of hands; G(L) +1.15 ± 2.88 (upper bound +6.78), G(M) -1.44 ± 2.75 (+3.95), G(F)
+2.21 ± 2.56 (+7.23); the totals against S there are L -5.68 ± 2.97, M -8.95 ± 3.17,
F -11.53 ± 2.91. No tree gains at fish247 within the noise, and none can be shown not to. On
the fresh seeds G(L) there is -2.93 ± 2.68. Without their own limps (extra (d)), the limp trees
do best there: G(L) +3.82 ± 2.91 and total +2.01 ± 2.94, G(M) +2.32 ± 3.01 (total -1.44),
G(F) -0.52 ± 2.80 (total -6.30); the bounds rise to +9.52, +8.21 and +4.97. So fish247 is
where reading limps on the tree is most likely to pay, if anywhere, and the lab can't settle it.

## 6. Recommendation, ranked

Recommendations, not findings: the measured part is sections 3.1 to 3.7, and every choice
below with a cost over 2 bb/100 or an unknown one is Kevin's (section 5).

1. **Keep option A, limps off the tree, and don't pay for B or D on this evidence.** At lab scale
   and equal compute no EV is lost to limps: G(L) is -3.91 ± 1.14, -1.31 ± 1.18 on fresh seeds,
   -2.61 ± 0.82 over both; L's total is 3.5 to 8.9 bb/100 under S. So no cheap alternative
   "recovers" anything here: there is nothing measurable to recover. The flags that go to Kevin
   with this: the bounds over +2 at fish247, mixed and stations, the arena's opposite sign
   (+16.7 ± 9.7 for L), and the unknown cost at full compute, where the limp subtrees get far
   more training than here.
2. **Run the Mac brief** (`MAC_LIMPS.md`, about 2 hours, $0). It is the one full-scale reading
   available for free: whether Mark 3's training already improves the limped pots relative to the
   rest (section 7). A clearly negative G(Mark 3 over S) is the evidence that would justify
   paying for a limp tree at full scale.
3. **If limps go on the tree, M (merged limp lines) rather than L.** M matches L everywhere it
   was measured, one training each (G(M) - G(L) +0.01 ± 1.17 and totals +0.25 ± 1.54, paired; arena +20.5 against
   +16.7; LBR6 De -11.5 against -18.4) at a third of the memory: 88 GB of full average on the
   128 GB machine, $3.8 to $17 against $16 to $72. Before a paid M run: its own pre-registered
   gate at full scale, safeguard 2's free check, and a review of imperfect recall after the flop
   (`Limp::Merged` is a prototype, off by default, tested on its tree's shape but never trained
   past this lab).
4. **Not `first_in` (F) as built.** At the tables it is level with L and M, but in the arena it
   loses 153 bb/100 to S from the big blind (a second limp read as a raise) and it carries E2's
   flag. It would need a better reading of the limps it leaves off the tree (for example an extra
   limper read as folded with its chip in the pot), which isn't built or measured.
5. **Not the play-time switches as defaults.** Never limping ourselves (extra (d)) is neutral
   pooled and costs 2.3 to 5.4 bb/100 at the tight tables; S without its over-limps (extra (e))
   gains nothing clear. Both are table-dependent: candidates for an opponent-dependent choice
   later, not a fixed rule.
6. **Not the seat restrictions (vi).** Almost free in memory, but they keep 4.5 to 33% of the
   class-A hands at these tables, where the bots limp most from UTG and HJ.
7. **Part (c) is unmeasured for limps.** It can act, preflop only, in at most half of the class-A
   hands, and its leaf build for S takes about 43 hours on these 4 cores. Its measurement belongs
   with its own work (Phase 8b), where the leaf tables are built anyway.
8. **Fewer buckets in limped pots (ii)**: not built and its cost unknown; worth building only if a
   full-scale limp tree shows a gain and memory then becomes the limit.

## 7. The Mac: Mark 3 against S at full scale

`MAC_LIMPS.md`: plain Terminal commands for Kevin, about 2 hours of the Mac (1.5 to 3; 10 to
15 minutes in the window, the rest one background command that can stop and run again), no
cloud, under 2 GB of new disk. It builds the k10 tables, trains a fresh S (the same spec, seed
and iterations; 4 threads, so not the lab's bytes), and plays it against Mark 3 at the seven
training tables, original and twin, 6,000 hands a table, seeds 1,301,761 to 1,301,767. Every
step ran here first on a full-size Mark 3 stand-in under an 8 GiB cap (the brief's last
section; `limp_alternatives/dryrun/`).

What it measures: G(Mark 3 over S), how much more Mark 3 gains over the lab S in hands where a
bot limped before it than in the same deals with the limp folded. Mark 3 has today's tree, so
it reads every limp as the open, as S does. Nothing at $0 can train a full-limp tree at full
scale, so the Mac can't measure G(L) there; it answers the question next to it: does Mark 3's
far longer training (1,024M iterations at k200, against 64M at k10) make the misread cost less
than it does at lab scale?

- **G(Mark 3 over S) near 0** (within 2 SE): Mark 3 handles limps no better than S, relative to
  the rest of its play. The misread's cost at full scale is then S's, and the lab's G(L) is the
  only estimate of what full support would add; it says nothing is lost at lab scale, with the
  bounds of section 5.
- **G(Mark 3 over S) clearly positive**: full-scale training already improves the limped pots on
  today's tree, beyond what it improves elsewhere; reading limps as opens costs less at full
  scale, and paying for full support is worth even less than the lab says.
- **G(Mark 3 over S) clearly negative**: Mark 3's gain over S is smaller in limped pots than in the
  same deals without the limp: its extra training doesn't reach those spots, the misread costs
  relatively more at full scale, and the case for testing a limp tree at full scale (M first,
  the cheapest that keeps every limp) is stronger.

As pre-registered, the original reading was "at or above G(L), Mark 3 already gets what full
support gets"; with G(L) negative, that reading holds trivially and the three cases above are
the useful ones.

## 8. Files

- `limp_alternatives/`: the scripts. `limp_tables.py` (E1: the tagged, paired comparison, the
  twin tables, `--no-own-limp`), `analyze.py` (G and the decision rules), `g_diff.py`
  (G(Y) - G(X) paired by hand), `coverage.py`, `first_moves.py`, `e2.py` (LBR6's paired
  difference), `arena.py` (E3), `mac_limps.py` (the Mac's run, its dry run here).
- `limp_alternatives/results/`: every figure above, as run. `e1/`, `e1r/` (the repeat), `e1i/`
  (extra (d)), `e1s/` (extra (e)): each run's summary (the run's JSON without its per-hand
  records, 3.3 to 4.3 MB a run, which stay out of the repository) and its printed output;
  `G_*.json` (`analyze.py`; `G_L_repeat.json` the repeat, `G_Li`, `G_Mi`, `G_Fi` extra (d),
  `G_Si` extra (e)), `gdiff_*.json` (`g_diff.py`), `coverage_*.json`, `first_moves/`
  (`first_moves.py`: L and M at stations; S without its over-limps at stations, fish247 and
  mixed), `e2/` (LBR6's reports and deal rows) and `e2.json`, `e3/arena.json`, `train.jsonl`
  (the four trainings), `steps.jsonl` (every step's start), `p_leaf.out` (arm P's stopped leaf
  build), and `drivers/` (the shell and Python drivers that ran it all, this container's scratch
  path written as `$SP`).
- `limp_alternatives/dryrun/`: the Mac dry run's records.
- The prototypes `abstract_game::Limp::Limited` and `Limp::Merged` (off by default) and
  `examples/limp_merge_sizes.rs`: section 1's sizes.
- `docs/research/experiments.md`: the pre-registration, its addendum, the extras, and the
  results entry.
