# S1a: limps without the whole tree (2 Dec 2026)

For Manager Fred, on Kevin's request of 2 Dec 2026: before choosing among limp options A (off),
B (the index layout, $16 to $72) and D (the dense layout with the full average, 512 GB), find
whether limped pots can be supported without making the whole blueprint 7.3 times larger. $0,
this container's 4 cores; no paid or cloud run. Pre-registered in `docs/research/experiments.md`
("S1a: limps without the whole tree, pre-registered") before any evaluation; seeds
`s1a-limp-alternatives` (1,301,701 to 1,301,780). Scripts and results:
`limp_alternatives/`. The Mac brief: `MAC_LIMPS.md`.

RESULTS_SUMMARY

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
| (iv) Part (c): two-player preflop search on today's tree (`pfsearch:`, P) | 2.94 B | 1.00 | as today, plus the preflop leaf tables | 128 GB | 64 (+ a leaf build, + solves at play) | $1.5 | none: a limp is solved, preflop only, once two players are left | built (a3d8089, its PR from the Phase 8b worker) |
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
  (`search::table_preflop`, `pfsearch:<file>`, built at a3d8089) is the piece that exists: once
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
  on the same deals.
- AIVAT is not used: three of the four menus have limps, outside its approval; every figure is
  the plain one (luck-adjusted replays at the tables, all-in equity in the arena and LBR6).

LAB_RESULTS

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
