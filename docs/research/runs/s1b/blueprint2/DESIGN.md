# S1b: the second blueprint's game, a design (10 Dec 2026)

A worker for Manager Fred, 10 Dec 2026. $0: nothing here is paid, launched, trained or promoted.
It answers the brief for a richer six-max base blueprint: what strong agents did for abstraction
and training scale (section 1), where Mark 3 loses and which abstraction choice addresses each
loss (section 2), and three concrete richer games with their menus, buckets, information sets,
memory in training and in play, iterations and engine changes, checked against the trainer's own
data structures (sections 3 to 7). It feeds `PLAN.md` here (PR #237), which prices the routes
and holds the decisions for Kevin; nothing here overrides it. Figures are bb/100, plus or minus
one standard error, unless marked. **Established** means measured in this repository or stated
by a source; **estimate** means arithmetic on established figures; **hypothesis** means not
measured.

Every tree size here comes from a counter added with this file,
`engine/crates/abstract_game/examples/bp2_sizes.rs` (section 3.4). On `six-lean` it reproduces
`blueprint size` exactly (38,836 / 584,724 / 2,036,672 / 4,269,338 decision points by street)
and the r0_search pilot's 45,999 two-player turn starts.

## 0. In one page

- **What strong agents did** (section 1): Pluribus, the only published superhuman six-max agent,
  used a fine preflop (up to 14 raise sizes at a decision point), a coarser flop, at most three
  sizes on the turn and river, 200 buckets a street after the flop, and real-time search on every
  postflop decision; its blueprint was about 665M action sequences, trained in 12,400 core-hours
  in under 0.5 TB. Heads-up agents with more buckets (Libratus, Modicum, Tartanian7) show that
  card abstraction matters for exploitability, and where both were measured (Libratus, Modicum)
  search on the blueprint gained far more than the blueprint alone. Our six-lean blueprint plus
  S_pf already follows Pluribus's shape; its preflop is the part much coarser than Pluribus's.
- **What our results say** (section 2): R0-P's loss to B0 is preflop. Hands with a limp read as
  an open carry about -11.0 of -19.4, unlimped preflop -7.4 (mostly 3-bet sizes against
  maniacs), postflop in unlimped pots -0.19. Off the tree, 70% of LBR6-wide-T's size gain is
  preflop (re-raises of 2 pots, 1.1 pots and the minimum; opens to 5bb and 2bb), and S_pf's
  preflop search covers only pots of two. The turn and river are not where it loses (menu error
  0.12, bucket error 0.26).
- **The structural fact** (section 3): in our trees every preflop line owns its own postflop
  tree, so preflop sizes multiply the whole game: postflop is 99.5% of `six-lean`'s slots, and
  the full set of preflop sizes the evidence points to (opens 2x and 5x, re-raises of the
  minimum, 1.1 and 2 pots, two more 4-bet sizes) makes 64.1B slots at k200, 22 times Mark 3.
  That is why every richer preflop menu tested so far cost 2.6 to 7.3 times the tree and lost at
  equal compute.
- **The design idea**: let preflop lines that reach the flop with the same players, the same last
  raiser and a similar stack-to-pot ratio share one postflop tree (imperfect recall of the
  preflop sizes after the flop; the engine's `Limp::Merged` already does this for limp lines at
  exact states, and the lab found no cost against full limp lines: +0.01 ± 1.17 at the tables).
  Counted with 13 ratio bands, that
  64.1B becomes 6.8B, and two-player turn starts (the leaf tables of S_pf) fall from 849,168 to
  19,694.
- **Three designs** (section 4), all trained with Mark 3's algorithm and full average:

| | A: re-raises, exact tree | B: rich preflop, shared postflop | C: B with limps and more |
| --- | --- | --- | --- |
| Preflop | six-lean, plus 3-bets of the min, 1.1 and 2 pots | opens 2x, 2.5x, 5x; 3-bets min, 3x, 1.1 and 2 pots; 4-bets min, 2.25x, 1.1 pots | B's, plus limps for everyone |
| Postflop | six-lean, plus a multiway flop raise | six-lean, shared by stack-to-pot band | B's, plus a multiway flop raise |
| Buckets (pre / flop / turn / river) | 169 / 200 / 200 / 200 | 169 / 1,000 / 200 / 200 | 169 / 1,000 / 200 / 200 |
| Slots (Mark 3: 2.94B) | 10.31B | 7.43B (64.1B unshared) | 18.0B (500B unshared) |
| Training memory, export peak | 124 GB, 184 GB | 90 GB, 132 GB | 217 GB, 320 GB |
| Leaf tables, f32 / f16 (Mark 3: 118 / 59 GB) | 459 / 229 GB | 50 / 25 GB | 224 / 112 GB |
| Strategy file (Mac fallback) | 20.6 GB | 14.9 GB | 36.1 GB |
| Training, central, r = 3 / r = 12 iterations a set | 15 h $35 / 58 h $141 | 16 h $39 / 65 h $157 | 52 h $127 / 209 h $507 |
| Engine work before training | a named menu (half a day) | shared postflop by band, on the full tree (1.5 to 3 weeks) | B's, without the full tree (2 to 3 more weeks) |
| Main unknown | does Q_re overtake six-lean with training (the crossover worker) | what forgetting the preflop sizes costs | B's, plus whether limps pay |

- **My recommendation** (technical, Kevin decides): B is the design I would build. It carries
  every preflop size the evidence names, in pots of two and of three or more, for less memory
  than A, with leaf tables smaller than Mark 3's own, so its search plays in less memory than
  today's. Its one real unknown, the cost of forgetting preflop sizes after the flop, is
  measurable at $0 in the lab under Kevin's no-worse rule before anything is paid (section 7).
  A is ready now on today's engine, but it is the plan's Route 2 with a multiway raise, and its
  leaf tables (459 GB in f32) need f16 even on the 512 GB machine. C waits for B's lab results.
  None of this replaces the plan's Route 1, which strengthens today's base cheaply while B is
  built.
- **Not shown**: that any richer game beats Route 1 at the tables by more than about +1. The case
  for B is robustness (preflop translation, multiway preflop), the field the app will meet (more
  sizes, limps), and a base whose search fits in less memory. It is a hypothesis until section
  7's checks run.

## 1. What strong agents did

Sources are listed in section 10. "Stated" means the source says it; "inference" is mine.

### 1.1 Pluribus (six-max) [PLU], [PLU-S]

- **Action abstraction** (stated): between 1 and 14 raise sizes at a decision point, chosen by
  hand; "particularly fine-grained on the first betting round", coarser on the second; on the
  third and fourth rounds at most three sizes for the first raise (0.5 pot, 1 pot, all-in) and
  at most two for later raises (1 pot, all-in). The size lists themselves are not published.
- **Card abstraction** (stated): lossless preflop (169); 200 buckets a street after it, k-means
  on domain-specific features, imperfect recall; the search used 500 buckets a later street,
  potential-aware with earth mover's distance, built per flop.
- **Size and training** (stated): 664,845,654 action sequences, 413,507,309 encountered; regrets
  allocated only on first visit (more than twice less memory); external-sampling Linear MCCFR
  with pruning of regrets under -300M in 95% of iterations; the average strategy kept only
  preflop, later streets from snapshots of the current strategy; 8 days on one 64-core node,
  12,400 core-hours, under 0.5 TB; play on 28 cores and 128 GB. Inference: 413.5M times 200
  buckets times 4-byte regrets is 331 GB, which fits "under 0.5 TB" only if an action sequence is
  an edge, so the game was roughly 130B slots in our terms, about 45 times Mark 3.
- **Play** (stated): the blueprint plays preflop unless an opponent's raise is far from every
  blueprint size with at most four players left (then search); search on every later decision,
  to the end of the round or the start of the next with four continuation strategies at the
  leaves; unsafe search re-solved from the start of the round; 1 to 33 s a subgame.
- **For us**: our S_pf is this shape (search on every postflop decision, preflop search in pots
  of two). Two differences matter here. Pluribus's preflop was much richer than six-lean's (two
  sizes at most at any level), and Kevin's 2 Dec decision keeps the full average on every street
  (snapshot averages failed BR6 here), which costs 12 bytes a slot where Pluribus paid about 4.

### 1.2 Heads-up agents: Libratus, Modicum, Tartanian7, Slumbot [LIB], [MOD], [BGS15], [SLUM13]

- **Libratus** (stated): no card abstraction on the first two rounds, 2.5M turn and 1.25M river
  buckets in the blueprint; about 10^12 decision points; off-tree first-round sizes the opponents
  used most were solved and added to the blueprint every night (the "self-improver"). The raw
  blueprint lost to Baby Tartanian8 by 8 ± 15 mbb a game; with nested search it won by 63 ± 28.
- **Modicum** (stated): 169 and 30,000 buckets, 5 GB, 700 core-hours; the blueprint alone lost to
  Baby Tartanian8 by 57 ± 13, depth-limited search on it won by 6 ± 5.
- **Tartanian7** (stated): 30,000 buckets a postflop round beat its 5,000-bucket version against
  both top 2013 agents at every timestamp.
- **Slumbot 2013** (stated): first bets with 11 sizes, raises 8, 3-bets 3; "a reasonably high
  quality card abstraction can be achieved with relatively few buckets, but ... different bet
  sizes is vital".
- **Translation** (stated, [SAFE]): an off-tree 0.75-pot bet translated by pseudo-harmonic
  mapping left 1,465 mbb/h of exploitability against 119 to 150 for nested search.
- **For us**: search on top matters more than a finer blueprint; off-tree sizes cost most where
  nothing searches. In S_pf that is preflop in pots of three or more.

### 1.3 Card abstraction and imperfect recall

- Imperfect recall beat perfect recall at equal size in every pairing in limit hold'em; k-means
  with earth mover's distance for the early rounds and opponent-cluster hand strength (8
  clusters) on the river was best [J13]; potential-aware EMD beat it on the flop [GS14]. Our
  `abstraction` crate builds exactly this (potential-aware EMD k-means on flop and turn, OCHS on
  the river), so the method is current; only the counts are open.
- More buckets lower exploitability in the blueprints of [SAFE] (small flop game: 886.9, 373.7
  and 91.3 mbb/h at 200, 2,000 and 30,000 buckets), and "considerably more exploitability can be
  attributed to card abstraction as opposed to betting abstraction" in LBR's study of the 2016
  bots [LBR]. Here: Phase 5 heads-up, k200 beat k50 by +3.57 ± 0.14 and k50 beat k10 by +13.28,
  while LBR did not improve past k50; on Mark 3, the card-bucket error on the turn and river is
  0.259 ± 0.064 at the tables.
- **Imperfect recall of the betting** (the idea of section 3.3): CFR keeps regret bounds in a
  general class of imperfect-recall games, and imperfect recall can trade a small increase in
  regret for a large cut in memory [LGBZ12]; solution-quality bounds for imperfect-recall
  abstractions exist independent of the algorithm [KS16]; forgetting earlier information to
  afford finer current information won the 2008 AAAI competition events [WZJ09] (there for card
  information). Forgetting preflop sizes after the flop is the same trade for betting history;
  I found no published measurement of it in no-limit hold'em, so its cost here is a hypothesis
  until section 7's check.

### 1.4 Agents without a blueprint

ReBeL, Student of Games and Supremus (heads-up) replace the blueprint with value networks
trained on GPU clusters, with 4 to 9 actions [REBEL], [SOG], [SUP]. None has a six-max version,
and Pluribus's leaf values and beliefs still came from its blueprint. Not a route for this design.

### 1.5 What this implies for the design

1. Put the richness preflop: the blueprint plays preflop in pots of three or more alone.
2. Keep the turn and river at Pluribus's coarseness; search covers them.
3. Buckets: finer where they are cheap and don't feed the leaf tables (the flop).
4. Size the game to the memory: full average makes our slot four times Pluribus's, so a Pluribus
   size (130B slots) is out of reach on one 512 GB machine without sharing.

## 2. Where Mark 3 loses, and which choice addresses each

Sources: `PLAN.md` 1.2 (R0-P against B0, each hand credited to its first parting decision; mean of
the seven training tables -19.4), `experiments.md` "S1b.0" and the menu job's before-the-turn
files, `../preflop/results/README.md`, `../../phase8b/s1a/LIMP_ALTERNATIVES.md`, Phase 5 and 8.

| Where | Size | Abstraction choice | Evidence for the choice | In |
| --- | --- | --- | --- | --- |
| Hands with a limp read as a 2.5bb open | -11.0 of -19.4 (attribution), stations and fish247; much of it B0 exploiting limpers | limps for every seat in the tree, postflop shared | lab: no gain at equal iterations (-0.16 ± 0.84), ceiling about +3.0; merged limp lines cost nothing against full limps (+0.01 ± 1.17) | C |
| Unlimped preflop, facing raises | -7.40 (maniacs -26.9, 3-bet sizes) | 3-bets of the min, 1.1 and 2 pots | Q_re at 256M lab: -3.7 ± 0.8 at matched iterations, closing +1.7 a doubling; +1.8 ± 0.8 against R at 64M (about equal iterations a set); maniacs +7.5 | A, B, C |
| Preflop off the menu (robustness) | LBR6-wide-T +320.3 ± 17.5; preflop 88.9 of its 126.3 over fcpa: re-raises of 2 pots, 1.1 pots and the min 75.6, opens to 5bb and 2bb 12.5 | those sizes on the tree; S_pf searches pots of two only | Q_re's LBR6-wide-T fell 96 in the lab without search; S_pf -85.1 ± 6.9 | 3-bets A, B, C; opens and 4-bets B, C |
| Multiway preflop | not separable at the tables; 57% to 59% of off-menu preflop decisions are in pots of three or more | the same rich lists in pots of three or more | indirect | A, B, C |
| Multiway raises after the flop | misread all-ins -0.47 a table (R+ reads them now) | a multiway flop raise (1 pot or all-in) | weak: off-tree categories -0.10 a table | A, C |
| Postflop translation | wide-T: flop 18.6, turn 12.9, river 6.0 (min bets 15.2) | none in the blueprint: S_pf searches every postflop decision | S_pf -85 on wide-T | none |
| Turn and river sizes on the tree | 0.121 ± 0.027 | none | under the bar of 1 | none |
| Card buckets | turn and river 0.259 ± 0.064; heads-up k200 beat k50 +3.57 | flop 1,000 (cheap when shared); turn kept at 200 (leaf tables grow with its square) | literature 1.3 | B, C |
| Training | 4x steps +19.9, +8.1, +3.5; lab ratio 0.53 a doubling | r = 12 iterations an information set (Route 1's 16,384M) | `PLAN.md` 2 | all |
| B0 exploiting the bots | the residual | none: opponent modelling (L3) | `PLAN.md` 1.3 | none |

## 3. The trainer's game, and where the size goes

### 3.1 What the engine fixes (established, from the code)

- **Menus** (`abstract_game::TableMenus`): a list of sizes per street and per raise level, one set
  for pots of two (players not folded, including those yet to act) and one for three or more;
  opens by seat at the first raise only; `Limp::{Nobody, SmallBlind, Everyone, Limited,
  Merged}`; sizes are `Pot(x)`, `Times(x)`, `AllIn`, `MinRaise`; at most 64 a list. Not there:
  postflop menus by pot type, 3-bet sizes by seat, buckets by players in the pot.
- **Tree limits**: a node index is a `u32` with an end bit (2^31), edges `u32`, actions `u16`;
  the trainer refuses trees over 2^30 decision points (`MAX_TABLE_DECISIONS`).
- **Information set**: the decision point and the current street's bucket (imperfect recall);
  bucket counts are per street (`[u64; 4]`); the bucket tables take 1 byte a hand up to 256
  buckets, 2 above (at most 65,535).
- **Memory** (`blueprint` README, `../../phase8b/s1a/`): the dense layout with the full average
  is 12 bytes a slot (an `i32` regret and an `f64` sum) plus 24 bytes a decision point (Mark 3:
  35.46 GB); an export adds 2 bytes a slot (the file) and 8 an information set (the weights);
  a checkpoint is the arrays; the strategy file is 2 bytes a slot. The index layout instead
  costs 51 to 52 bytes a met information set (Mark 3 had met 10.5% by 1,024M).

### 3.2 The multiplication

Each preflop line owns its postflop tree, so a preflop size multiplies everything after it.
Slots at 169 / 200 / 200 / 200 buckets (counted with `bp2_sizes`):

| Preflop | Slots | Times Mark 3 | Preflop slots | Two-player turn starts | Leaf tables, f32 |
| --- | ---: | ---: | ---: | ---: | ---: |
| six-lean (Mark 3) | 2.94B | 1.0 | 14.1M | 45,999 | 118 GB |
| + 3-bets min, 1.1, 2 pots (Q_re) | 9.39B | 3.2 | 55.5M | 138,731 | 355 GB |
| + opens 2x, 5x (Q_op) | 7.59B | 2.6 | 42.1M | 113,963 | 292 GB |
| both (Q_joint) | 27.20B | 9.2 | 159M | 365,880 | 937 GB |
| both, 4-bets min, 2.25x, 1.1 pots (B's preflop) | 64.09B | 21.8 | 406M | 849,168 | 2,174 GB |
| six-lean, limps for everyone | 21.52B | 7.3 | 105M | 355,367 | 910 GB |
| B's preflop, limps, multiway flop raise (C's) | about 500B | about 170 | 3.0B | 9,085,584 | about 23 TB |

Preflop itself never exceeds 1% of slots without limps; the rest is postflop trees repeated per
line. Two more observations from the counter:
- A multiway flop raise (`0.5,a / 1,a`) adds 8% to six-lean's slots but 19% to its two-player turn
  starts (54,829): raises in multiway pots often end in pots of two.
- The turn and river hold about 90% of the slots of every tree here without limps at k200, so
  turn and river buckets are the expensive ones, and the turn's also set the leaf tables
  (two-player turn starts times the turn buckets squared times 16 lanes times 4 bytes).

### 3.3 Sharing the postflop trees

Three levels, counted (slots at k200):

| Sharing key at the flop | six-lean | Q_re | B's preflop | six-lean with limps |
| --- | ---: | ---: | ---: | ---: |
| none (today) | 2.94B | 9.39B | 64.09B | 21.52B |
| exact state and last raiser (`Limp::Merged` generalized) | 1.97B | 6.91B | 38.37B | 9.92B |
| players in, last raiser, raise count (0 to 3+) | 0.96B | 2.07B | 3.86B | 3.35B |
| players in, last raiser, stack-to-pot band (6 bands) | 0.97B | 2.47B | 4.57B | 3.58B |
| **players in, last raiser, stack-to-pot band (13 bands)** | **1.05B** | **2.81B** | **6.78B** | **3.77B** |

- The stack-to-pot ratio is the smallest stack behind among the players in, over the pot, at the
  flop. The 13 bands split at 0.5, 1, 1.5, 2, 3, 4, 6, 8, 11, 16, 22 and 32. Heads-up after the
  big blind calls, a 2x and a 2.5x open (ratios about 21.8 and 17.7) share a band and a 5x open
  (about 9) does not; a min 3-bet pot and a 2-pot one (about 10 and 2) fall far apart. The raise
  count is too coarse (it pools a min 3-bet with a 2-pot one); 13 bands is the design's choice,
  and the lab check can try others.
- What is shared: the regrets and averages of postflop information sets. What is not: the game.
  Each line keeps its real chips and payoffs; only its storage group is shared. Within a group
  the action lists must match by meaning (a 0.75-pot bet is the same slot for every member); a
  member whose list differs (a size that is all-in for its stacks but not for others) keeps its
  own group. The counts take each group's largest member, so they are estimates of the engine's
  figure (section 3.4).
- What is forgotten: after the flop, the preflop sizes within a band and the order of preflop
  actions among the same players. Positions, who is in, who raised last and the depth are
  kept. Our own precedent: `Limp::Merged` forgets the order of limp lines at the same state, and
  the lab measured no cost against full limps (+0.01 ± 1.17, `LIMP_ALTERNATIVES.md` 3.1).
- It also shrinks play time: the leaf tables are one per shared two-player turn start, 6,811 for
  six-lean (against 45,999) and 19,694 for B's preflop (against 849,168). The leaf build would
  store values in pot units so that one table serves every member (E5, section 8).

### 3.4 The counter

`engine/crates/abstract_game/examples/bp2_sizes.rs`, `KEY=VALUE` arguments: `pre_hu`, `pre_mw`,
`flop_hu`, ..., `river_mw` (levels split by `/`, sizes by `,`: `2.5x` times the bet faced, `0.75`
a pot fraction, `a` all-in, `m` the min raise, `-` none), `open_sb`, `open_N` for seat N, `limp`
(`none`, `sb`, `all`, `merged`), `skip=1` for trees too large for the library's own count. One
JSON line: decision points and actions by street (and by players in), two-player start nodes by
street, the uniform-traversal nodes an iteration, and the shared counts of 3.3. The designs'
arguments are in section 4; the raw lines and the cost script are in `sizes/` here.

## 4. Three designs

Common to all three: 100bb, six seats, Mark 3's trainer (external-sampling Linear MCCFR, the
regret floor, pruning as Kevin sets it), the dense layout with the full average, Mark 3's read
rules (R+: never all-in, near all-in, the pseudo-harmonic map), the existing card abstraction
method, lossless preflop.

### 4.1 Design A: re-raises on an exact tree (today's engine)

- **Preflop** (pots of two and of three or more alike): opens 2.5x or all-in (small blind 3x or
  all-in); 3-bets of the min, 3x, 1.1 pots, 2 pots or all-in; 4-bets 2.25x or all-in; then
  all-in. The small blind may complete; nobody else limps. This is `six-lean-reraises`.
- **Postflop**: six-lean (pots of two: flop 0.33, 0.75, 1.5 pots, all-in, then 0.75 or all-in,
  then all-in; turn and river 0.5, 1, 1.5, all-in, then 0.75 or all-in, then all-in), and in
  pots of three or more the flop gets a raise: bet 0.5 or all-in, raise 1 pot or all-in, no
  re-raise; turn and river 0.66 or all-in, then all-in.
- **Buckets**: 169 / 200 / 200 / 200 (Mark 3's tables).
- **Counted** (`pre_hu=pre_mw=2.5x,a/m,3x,1.1,2,a/2.25x,a/a flop_mw=0.5,a/1,a/-`): 24.2M decision
  points, 4.83B information sets, 10.31B slots (preflop 0.06, flop 0.77, turn 3.09, river 6.39),
  179 nodes an iteration; 179,127 two-player turn starts, 6,753 two-player flop starts.
- **Memory**: dense 124 GB, export peak 184 GB, checkpoints 124 GB, strategy file 20.6 GB: the
  512 GB machine.
- **Training** (section 5's model): 275,000 iterations a second central. r = 3: 14.5B iterations,
  15 h, $35 (slow 20 h, $49). r = 12: 58B, 58 h, $141 (slow 82 h, $198).
- **Engine**: a named menu (`six-lean-reraises` plus the multiway raise; half a day with its
  count test). Optional: sharing by exact state and last raiser (E2, a few days) cuts about a
  quarter (Q_re: 9.39B to 6.91B).
- **Play**: leaf tables 459 GB in f32, 229 GB in f16: f16 is needed on the 512 GB machine.
  Preflop leaf about 5.4 GB (6,753 starts at Mark 3's 0.80 MB a start).
- **What it fixes**: the 3-bet sizes (unlimped preflop, wide-T's re-raises), multiway raises.
  Not the opens, 4-bets or limps.
- **Its unknown**: whether Q_re overtakes six-lean with training; the crossover worker measures
  it in the lab now (`crossover/`), and the plan prices this as Route 2.

### 4.2 Design B: rich preflop, shared postflop (recommended)

- **Preflop** (pots of two and of three or more alike): opens 2x, 2.5x, 5x or all-in at every seat
  (small blind 2x, 3x, 5x or all-in); 3-bets of the min, 3x, 1.1 pots, 2 pots or all-in; 4-bets
  of the min, 2.25x, 1.1 pots or all-in; then all-in. The small blind may complete; nobody else
  limps. These are all the preflop sizes LBR6-wide-T profits from (section 2) plus 4-bet sizes
  to answer them.
- **Postflop**: six-lean's menus, every postflop information set shared by (players in, last
  preflop raiser, stack-to-pot band of 13).
- **Buckets**: 169 / 1,000 / 200 / 200. The flop at 1,000 costs 0.65B slots (9%) once shared; the
  turn stays at 200 because the leaf tables grow with its square; the river stays at 200
  (its bucket error is part of the 0.26, and S_pf searches it).
- **Counted** (`pre_hu=pre_mw=2x,2.5x,5x,a/m,3x,1.1,2,a/m,2.25x,1.1,a/a open_sb=2x,3x,5x,a`, the
  13-band share): 15.9M shared decision points (149.6M in the full tree), 3.45B information
  sets, 7.43B slots (preflop 0.41, flop 0.82, turn 1.43, river 4.77), 278 nodes an iteration;
  19,694 shared two-player turn starts. Unshared it would be 64.1B slots: 773 GB dense (over
  the 512 GB machine), about $1,530 to r = 12, and 2.2 TB of leaf tables.
- **Memory**: dense 90 GB, export peak 132 GB (the 512 GB machine; with a streamed export, E3,
  about 97 GB with the tree and the process, which should fit the 128 GB machine at two thirds of
  the price; the calibration confirms), checkpoints 89 GB, strategy file 14.9 GB. The full
  tree's structure (149.6M nodes, 321M edges) adds about 5 GB.
- **Training**: 177,000 iterations a second central. r = 3: 10.4B iterations, 16 h, $39 (slow
  23 h, $55). r = 12: 41.5B, 65 h, $157 (slow 91 h, $220); on the 128 GB machine with E3, $104
  central.
- **Engine**: E1 (named menus), E4a (shared postflop by band over the full tree, 1.5 to 3 weeks),
  E5 (leaf tables per shared start, in pot units, about a week), E6 (mixed bucket counts, a day);
  E3 optional.
- **Play**: leaf tables 50 GB in f32, 25 GB in f16, less than Mark 3's 118 GB; preflop leaf under
  0.5 GB (at most a few hundred two-player classes).
- **What it fixes**: every preflop size on wide-T's list, in multiway pots too, and the 3-bet
  sizes at the tables; finer flop buckets.
- **Its unknown**: the cost of forgetting preflop sizes after the flop. Section 7's L1 measures
  it at $0 under Kevin's no-worse rule; L2 measures B's gain over six-lean at lab scale.

### 4.3 Design C: B with limps, the multiway raise and finer buckets

- **Preflop**: B's, and every seat may limp and limp behind (`Limp::Everyone`).
- **Postflop**: B's, plus A's multiway flop raise; shared by band as in B.
- **Buckets**: 169 / 1,000 / 200 / 200; a river-500 variant is counted below.
- **Counted** (B's arguments plus `limp=all flop_mw=0.5,a/1,a/- skip=1`): 40.6M shared decision
  points (1.17B in the full tree, over the trainer's 2^30), 8.37B information sets, 18.0B slots
  (preflop 3.00, flop 1.40, turn 3.49, river 10.15), about 328 nodes an iteration (estimated
  from the counted trees beside it); 87,446 shared two-player turn starts. Unshared it would be
  about 500B slots.
- **Memory**: dense 217 GB, export peak 320 GB, checkpoints 216 GB, strategy file 36.1 GB: the
  512 GB machine. The river-500 variant: 33.3B slots, dense 400 GB, export peak 590 GB: it needs
  a 768 GB to 1 TB machine (not priced; quota unknown).
- **Training**: 133,000 iterations a second central. r = 3: 25B iterations, 52 h, $127 (slow 72
  h, $175). r = 12: 100B, 209 h (about 9 days), $507 (slow 289 h, $699).
- **Engine**: B's, plus E4b (shared postflop without the full tree: the trainer walks the preflop
  tree, then the band's postflop tree with the real chips carried, since the full tree passes
  2^30 decision points; 2 to 3 more weeks).
- **Play**: leaf tables 224 GB in f32, 112 GB in f16; strategy file 36.1 GB (u8 18.0 GB).
- **What it fixes**: B's, plus limped pots on the tree (the largest attributed loss) and
  multiway raises.
- **Its unknowns**: B's; whether limps pay at all (the lab says not at equal iterations); 8.2M
  preflop decision points (1.39B preflop information sets), most on rare limp-raise lines, which
  may converge slowly. A smaller limp tree (iso-raises of one size after a limp) would cut that
  and is worth counting before C is built.

## 5. Training: iterations, speed and cost

- **Iterations**: r iterations per information set of the trained game, as `PLAN.md` matches
  them: r = 3 is Mark 3's 4,096M file (2.96), r = 12 is Route 1's 16,384M. A richer game is fairly
  compared with Route 1's base only at a similar r: in the lab, Q_re at about equal iterations a
  set beat R by +1.8 ± 0.8, and lost at equal iterations (G256 -3.7 ± 0.8). For a shared game,
  r counts the shared sets; a shared set is visited by every line in its band, so this is
  conservative (hypothesis).
- **Speed**: `PLAN.md` 4's 410,000 iterations a second central (330,000 slow) on 64 vCPUs at 144
  nodes an iteration (Mark 3 without pruning), scaled by 144 over the design's nodes an
  iteration, divided by a memory factor of 1.0 up to 40 GB of table, 1.2 to 150 GB and 1.35 above
  (slow: plus 0.15). The factor is a hypothesis anchored on the lab, where Q_re took 1.47 times
  R's time an iteration for 1.24 times the nodes (1.19 from the table); a short calibration
  run measures it for any design (about $4).
- **Price**: $2.42 an hour (c4a-highmem-64 with disk, `PLAN.md` 4) when the export peak passes
  110 GB, else $1.60 (c4a-highcpu-64). One 64-vCPU machine at a time at today's 72-vCPU quota.
- **Against Pluribus** (inference): Mark 3 to 4,096M took about 205 core-hours for 2.94B slots, 70
  core-hours a billion slots; Pluribus about 12,400 for roughly 130B, 95. At r = 12, B is about
  4,200 core-hours for 7.4B slots, 560 a billion: well past Pluribus's training per slot, at a
  third of its compute.
- **Checkpoints and Spot**: checkpoints are 124 GB (A), 89 GB (B) and 216 GB (C), 3 to 7 minutes
  at Mark 3's 0.5 GB/s, past Spot's 30-second notice: a preemption loses the time since the last
  timed save, as for Q_re in `PLAN.md`.
- **Wall time**: r = 12 is about 2.5 days (A), 2.7 (B), 9 (C) on one machine; a higher quota does
  not shorten one run.

## 6. Play time: memory and the 10-second deadline

Reported, not a gate in research. Kevin's app must decide in under 10 s, always, on a Mac, with the
blueprint as the fallback. The latency harness (`engine/crates/arena/README.md`, "Latency")
measures any agent behind a deadline.

| | Mark 3 (Route 1) | A | B | C |
| --- | ---: | ---: | ---: | ---: |
| Strategy file (2 B a slot) | 5.9 GB | 20.6 GB | 14.9 GB | 36.1 GB |
| Same at 1 B a slot (E7) | 2.9 GB | 10.3 GB | 7.4 GB | 18.0 GB |
| S_pf leaf tables, f32 / f16 | 118 / 59 GB | 459 / 229 GB | 50 / 25 GB | 224 / 112 GB |
| Preflop leaf (pots of two) | 1.4 GB | about 5.4 GB | under 0.5 GB | under 0.5 GB |
| Fits the 512 GB machine with search | yes | in f16 only | yes, either | yes, either |
| Blueprint fallback fits Kevin's Mac (18 GB free disk, 8 GB memory) | yes | only at 1 B a slot | yes (tight), or 1 B | only at 1 B, barely |

- **The fallback** is one lookup in a memory-mapped file: microseconds when its page is in
  memory (established for lab files: p99 0.013 to 0.08 ms, worst 0.5 to 2.9 ms), one page read
  from the disk when not (about a millisecond at most, hypothesis). It meets 10 s for every
  design. What a bigger file changes on the Mac is whether it fits on the disk, and how much of
  it the 8 GB can keep cached.
- **Search's latency** (S_pf, lab, one thread: p50 378 ms, p95 16.0 s, p99 28.9 s, worst 51.7 s):
  the search's own tree is set by its own menu, not the base, so its solve time should not change
  with the design (hypothesis, measured at each version). What the base changes:
  - **Residency**: the leaf tables must be in memory or each solve reads its tables (about 2.6 MB
    each in f32) from the disk. B's 25 to 50 GB stay resident where A's 229 to 459 GB compete
    with everything else; B is the best of the three for latency on a given machine.
  - **Fewer preflop searches**: S_pf searches preflop in pots of two when a size is off the menu;
    with B's or C's preflop, most of the field's sizes are on it, so fewer preflop decisions
    search (hypothesis; the harness counts them).
  - **Range lookups**: one blueprint lookup per hand and past decision, as now; more cold pages
    with a larger file. Small next to a solve.
- **On the Mac**: none of these leaf tables fit 8 GB; search there is the deployment track's (L5:
  smaller tables, fewer lanes, f16, or a value network). B's are the smallest starting point.

## 7. What to check first, at $0, and the four safeguards

### 7.1 Lab checks (k10, a container, before any paid step)

- **L0 (A's premise)**: the crossover worker's lab run of Q_re against six-lean with training
  (`crossover/`), already running.
- **L1 (B's premise, the cost of forgetting)**: six-lean on the exact tree against six-lean with
  its postflop shared by band (the same menu), equal iterations, trained to 64M and 256M. Judged
  as a memory-saving change under Kevin's no-worse rule (CLAUDE.md, 29 Nov): x - 2.5 SE > -2.0
  at the seven tuning tables (60,000 hands a table), LBR6-fcpa6 and LBR6-wide-T not winning more
  against it (paired), repeated on fresh seeds; BR6 and the arena reported. About 2 container-days
  once E4a runs at lab scale. If it fails, B and C stop here, and the exact-state share (E2) is
  the fallback.
- **L2 (B's value)**: B's preflop, shared, against six-lean exact, at equal compute and at equal
  iterations a set (as t256), same opponents and exploiters. At k10, B is about 0.75B slots (9
  GB dense), so it fits the 15 GB container. About 3 container-days.
- **L3 (C only)**: at k10, C's preflop alone is 3.0B slots (36 GB), over the container: its lab
  check needs a smaller limp tree or the 128 GB machine. Not before L1 and L2.
- **Calibration** (paid, under the small-run rule, before a full run): a short run of the chosen
  design at full size for speed, memory and the checkpoint time.

### 7.2 Safeguard 1: trade-offs

| Design | Choice | Cost estimate | Measured by | To Kevin |
| --- | --- | --- | --- | --- |
| all | turn and river buckets at 200 | 0.259 ± 0.064 on Mark 3 | the spot bank's bucket error | no |
| all | six-lean's turn and river sizes | 0.121 ± 0.027 | menu error | no |
| all | r = 3 instead of r = 12 | on Mark 3's tree about +1.3 (+0.5 to +2.5) left unrealized (`PLAN.md`, A1) | the curve rule's readings | yes (cost x4) |
| A | no opens 2x and 5x, no 4-bet sizes | unknown against exploiters (wide-T's opens 12.5 by local value) | LBR6-wide-T | yes (unknown) |
| A, B | limps read as opens (status quo) | unknown at full scale; lab: limps no gain at equal iterations | the tables' limp rows | yes (unknown) |
| B, C | preflop sizes forgotten after the flop | unknown until L1 | L1, then BR6 and LBR6-wide-T at full scale | yes (unknown) |
| B, C | 13 bands rather than exact states | part of the above | L1 | yes |
| C | limps for everyone | lab -0.16 ± 0.84 at equal iterations | L3 | yes |
| B, C | leaf values in pot units for shared starts | none expected (the strategy below is shared) | equivalence on unshared starts | no |

### 7.3 Safeguards 2 to 4

- **Free check**: L1 and L2 are the free check for B (the tuning tables, LBR6-fcpa6,
  LBR6-wide-T with sizes off the menu, the arena, BR6); L0 for A. Each reports the share of
  decisions off the tree by street and anything systematic, and stops the design if it loses
  clearly.
- **Coverage**: as `PLAN.md` 9.3: the tables bring the bots' own sizes (mostly off six-lean's
  menu: 74.8%), LBR6-wide-T sizes between the menu's, the arena and BR6 the menu's only.
- **Independent review**: every design leads to more than $10, so a fresh session reviews the plan
  and the engine change (E4a's code in particular: the share must not change unshared trees,
  which a bit-for-bit test checks) before any paid run.

## 8. Engine changes and effort

Effort is in worker time, with tests; a hypothesis, from the sizes of comparable past changes
(the dense layout, `Limp::Merged`, the near-all-in read).

| | Change | For | Effort | Storage rule (Kevin, 2 Dec) |
| --- | --- | --- | --- | --- |
| E1 | Named menus for A, B, C (or a menu spec string, as `bp2_sizes` parses), count tests | all | half a day | no |
| E2 | Share postflop by exact state and last raiser (`Limp::Merged` generalized: the key gains the raiser and covers raised lines) | A (optional) | a few days | yes: BR6, LBR6-wide-T, equivalence |
| E3 | Streamed export: write the file group by group, drop the weights as it goes (peak = training) | B on 128 GB, C's river variant | 1 to 2 days | the file must be byte-identical (test) |
| E4a | Shared postflop by band over the full tree: a group id per node (band, last raiser, postflop actions by meaning), the dense layout indexed by group, the file by group, play and search look up the node's group; unshared trees bit for bit as today | B | 1.5 to 3 weeks | yes |
| E4b | The same without the full tree: preflop tree, then the band's postflop tree with the real chips carried (payoffs from the state, not precomputed endings) | C (past 2^30 decision points) | 2 to 3 more weeks | yes |
| E5 | Leaf tables per shared two-player turn start, values in pot units | B, C with S_pf | about a week | no (search) |
| E6 | Mixed bucket counts (flop 1,000, turn and river 200): the builder and the trainer already take per-street counts; a full-size test | B, C | a day | no |
| E7 | A 1-byte play file for the Mac | deployment | 2 to 3 days | yes |

## 9. Recommendation and questions for Kevin

Technical recommendation (Kevin decides; the plan's Route 1 goes ahead regardless):
1. Build B's engine work at $0 (E1, E4a at lab scale), then run L1 and L2 (about a week of
   container time after the code). Read L0 when the crossover worker reports.
2. If L1 passes the no-worse rule and L2 shows B ahead at equal iterations a set: a calibration
   run, then B at full size, r = 3 first ($39 central, $55 slow), then doublings toward r = 12
   under the plan's curve rule ($157 central to r = 12). The base for S1b's search moves to B
   only if B beats Route 1's file at the tables with the exploiter guards.
3. If L1 fails: A (or A with E2) on the crossover result, as the plan's Route 2.
4. C after B's results, with a smaller limp tree counted first.

Questions:
- May workers spend the 2 to 4 weeks of $0 engine work on E4a, E5 and E6 now (a scope decision,
  not a cost)?
- Training target for the chosen design: r = 3 or r = 12 per information set (four times the
  cost)?
- Limps in the tree (C) or the status quo (B): an unknown trade-off under safeguard 1.

## 10. Sources

- [PLU] Brown, Sandholm. Superhuman AI for multiplayer poker. Science 365, 2019.
  https://par.nsf.gov/servlets/purl/10119653
- [PLU-S] Its supplementary materials. https://noambrown.com/papers/19-Science-Superhuman_Supp.pdf
- [LIB] Brown, Sandholm. Superhuman AI for heads-up no-limit poker: Libratus beats top
  professionals. Science 359, 2018. https://noambrown.com/papers/17-Science-Superhuman.pdf
- [MOD] Brown, Sandholm, Amos. Depth-Limited Solving for Imperfect-Information Games. NeurIPS
  2018. https://arxiv.org/abs/1805.08195
- [SAFE] Brown, Sandholm. Safe and Nested Subgame Solving for Imperfect-Information Games.
  NeurIPS 2017. https://arxiv.org/abs/1705.02955
- [BGS15] Brown, Ganzfried, Sandholm. Hierarchical Abstraction, Distributed Equilibrium
  Computation, and Post-Processing. AAMAS 2015.
  https://www.cs.cmu.edu/~sandholm/hierarchical.aamas15.pdf
- [SLUM13] Jackson. Slumbot NL. AAAI-13 Workshop on Computer Poker.
  https://cdn.aaai.org/ocs/ws/ws0979/7044-30516-1-PB.pdf
- [J13] Johanson, Burch, Valenzano, Bowling. Evaluating State-Space Abstractions in
  Extensive-Form Games. AAMAS 2013. https://poker.cs.ualberta.ca/publications/AAMAS13-abstraction.pdf
- [GS14] Ganzfried, Sandholm. Potential-Aware Imperfect-Recall Abstraction with Earth Mover's
  Distance. AAAI 2014. https://www.cs.cmu.edu/~sandholm/potential-aware_imperfect-recall.aaai14.pdf
- [GS13] Ganzfried, Sandholm. Action Translation in Extensive-Form Games with Large Action Spaces.
  IJCAI 2013. https://cdn.aaai.org/ocs/ws/ws1109/7185-30512-1-PB.pdf
- [LBR] Lisý, Bowling. Equilibrium Approximation Quality of Current No-Limit Poker Bots. 2017.
  https://arxiv.org/abs/1612.07547
- [LGBZ12] Lanctot, Gibson, Burch, Zinkevich, Bowling. No-Regret Learning in Extensive-Form Games
  with Imperfect Recall. ICML 2012. https://arxiv.org/abs/1205.0622
- [KS16] Kroer, Sandholm. Imperfect-Recall Abstractions with Bounds in Games. EC 2016.
  https://arxiv.org/abs/1409.3302
- [WZJ09] Waugh, Zinkevich, Johanson, Kan, Schnizlein, Bowling. A Practical Use of Imperfect
  Recall. SARA 2009. https://webdocs.cs.ualberta.ca/~bowling/publications/b2hd-09sara.html
- [REBEL] Brown, Bakhtin, Lerer, Gong. ReBeL. NeurIPS 2020. https://arxiv.org/abs/2007.13544
- [SOG] Schmid et al. Student of Games. Science Advances 2023. https://arxiv.org/abs/2112.03178
- [SUP] Zarick et al. Unlocking the Potential of Deep Counterfactual Value Networks. 2020.
  https://arxiv.org/abs/2007.10442
- This repository: `PLAN.md` (here); `../S1B0_DECISION.md`; `../preflop/results/README.md`;
  `../menu_mark3/results/README.md`; `../r0_search/pilot_results/`;
  `../../phase8b/s1a/LIMP_ALTERNATIVES.md`, `NO_WORSE.md`, `README.md`; `../../phase8/`;
  `experiments.md` (Phase 5, Phase 8, S1b); the `abstract_game`, `abstraction`, `blueprint` and
  `cfr` crates.
- Not covered: Libratus's own size lists (its supplement could not be fetched); GTO Wizard's
  multiway preflop solver (seen only as a news item); no peer-reviewed six-max agent since
  Pluribus was found.
