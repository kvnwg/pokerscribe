# Phase 9: value networks at the search's depth limit, the plan

Pre-registered 30 Nov 2026, before any run. Written by a worker session for Manager Fred.
Nothing has been launched and nothing spent. B0, the gates already set and the roadmap's rules
are unchanged. Every cap below is a proposal: Kevin approves caps.

The roadmap's decisions of 28 Nov 2026 put value networks for re-solving (DeepStack, Supremus)
back in: "first a small test, a learned turn-start value against the leaf tables, after Phase
7. A full GPU build comes back to Kevin with its cost." This is that plan. The GTO Wizard
Benchmark stays the final exam: nothing here uses its hands.

## In short

- **The change.** Phase 7's agent (call it S) ends its flop solves at the end of the flop and
  values those leaves from tables: the blueprint's play for the rest of the hand, by 200 flop
  buckets, with each player picking one of four continuation strategies (16 lanes, 22.2 GB).
  The play after the leaf is the blueprint's whatever ranges reach it, give or take the four
  continuations. A counterfactual value network adapts: given both players' ranges, the board
  and the pot, it predicts what each hand is worth when both play well from there. Stage 1
  replaces the flop's leaf tables with such a network and changes nothing else. The new agent
  is V.
- **Three networks**, built in order: T (start of the turn, after the turn card), F (end of the
  flop, before the turn card: T averaged over the 49 turn cards, the one V uses) and R (start
  of the river, for the turn's depth limit, Stage 3). Per-combo inputs (2 x 1,326 range
  weights, the board, the pot), 3.5M to 20M parameters, the size picked on validation.
- **Data**: random turn subgames solved exactly by our own `subgame` solver (turn and river to
  the end, to 0.5% of the pot), half of them at ranges the agent really reaches, half random
  as DeepStack made them. Measured here: about 40 core-seconds a solve on a C4A core, so about
  $0.26 per 1,000 on a c4a-highcpu-64 Spot machine. Stage 1 buys 42,000 (DeepStack used 10M
  for its turn network, Supremus 20M). River solves are about 300 times cheaper. No GPU is
  needed for data or training at these sizes.
- **Inference** in Rust, a new crate. F adds about 0.1 to 0.3 s to a flop solve on 4 threads
  (up to 1 s at the iteration cap), and V drops the 16 lanes. V needs no leaf tables, so it
  should fit Kevin's 8 GB Mac (about 2 GB, against S's 24 GB). F does not touch the turn (p95
  13.5 s); R would bring it to about 2 to 4 s on these 4 threads (estimate; Stage 3).
- **The gate** for V, in CLAUDE.md's shape: V beats S by 2.5 SE in a paired match on AIVAT
  (duplicate deals, shared randomness), LBR wins less against V than against S, and both repeat
  on fresh seeds. Before any match, an offline check must show F's values closer than the
  tables' to exact solves; if not, the run stops there. R is judged on Kevin's no-worse bar.
  The quality safeguards of 1 Dec 2026 add, for Kevin, a check against other play before each
  stage's match and a free small version before each launch (section 12).
- **Cost**: about $100 for Stages 1 to 3 (central estimate; $12 to $23 if the offline check
  stops it after Stage 1). As measured and with section 12's checks: about $112, and $19 to $30
  after Stage 1 alone (section 6). Proposed caps: Stage 1 $30, Stage 2 $50, Stage 3 $55, and $40 for
  an optional Stage 1+ (more data) only if its rule calls for it. A full Supremus-style build
  (Stage 4) is not planned here: roughly $300 to $1,000 on GPUs, back to Kevin with a measured
  price later.

## 1. What the networks predict

A public belief state (PBS) is the public state (board, pot, stacks, whose turn) with both
players' ranges over the 1,326 hands. A network takes a PBS at a round boundary and returns,
for each player and each hand, the hand's counterfactual value there: what it wins on average
over the rest of the hand against the other player's range, as a share of the pot, when both
play an equilibrium of the remaining game. That is DeepStack's definition [DS]; Supremus and
ReBeL use the same [SU], [R].

| Network | Where it sits | Used by | Like |
| --- | --- | --- | --- |
| T, turn start | after the turn card, before any turn bet | labels for F; a timed variant at the flop's leaves | DeepStack's and Supremus's turn network |
| F, flop end | after the flop's betting, before the turn card: T's values averaged over the turn card | **V's flop leaves** (Stage 1) | DeepStack's auxiliary network, which averages the flop network over all 22,100 flops |
| R, river start | after the river card, before any river bet | the turn's depth limit (Stage 3) | Supremus's river network |

"The remaining game" is the one the agent will actually search next, so the leaf predicts what
the agent's own turn search does: the turn with the blueprint's menu (bets of 0.33, 0.75 and
1.5 of the pot and all in; a raise of 0.75 or all in; then all in), and the river with the turn
search's smaller "075" menu, exactly the tree `search` builds for a turn today (`street.rs`).
R's labels use the river's full menu, the one the agent plays on the river.

Why F and not T at the flop's leaves: a flop leaf comes before the turn card, so T needs one
evaluation for each of the 49 turn cards at every leaf and every CFR iteration (DeepStack ran
this on a GPU). F needs one. It is the drop-in for the leaf tables, which are also averages over
the turn card.

**Inputs**: each board card as 52 one-hot values; the pot as a share of all the chips (40,000
at 200 big blinds); each player's range as 1,326 probabilities that add up to 1 (hands that
share a board card are 0). Before anything else the suits are renamed to a standard order of
the board, and the ranges with them: the 24 renamings are the same game, so this divides what
the network must learn by up to 24, and the outputs are renamed back. Per combo, not per
bucket: ReBeL's inputs were per combo [R]; DeepStack and Supremus compressed hands and board
into 1,000 buckets [DS], [SU], which we don't have for turn boards. Buckets stay a fallback if
validation error is poor (risk 2).

**Outputs**: 1,326 values for each player. A last layer makes the two players' range-weighted
values add up to the pot exactly (DeepStack's zero-sum layer [DS], also in Supremus [SU]).

**Sizes**, a plain feed-forward network (ReBeL used GeLU and LayerNorm [R]; DeepStack and
Supremus 7 layers of 500 [DS], [SU]):

| Size | Hidden layers | Parameters | f32 file |
| --- | --- | ---: | ---: |
| S | 4 x 512 | 3.5M | 14 MB |
| M | 6 x 1,024 | 10.7M | 43 MB |
| L | 6 x 1,536 (ReBeL's) | 20.0M | 80 MB |

The size with the lowest validation loss is kept, and a size within 2% of the best loses to a
smaller one. Validation loss decides only the size, never whether V is better.

## 2. How the training data is made

**One example** is a PBS at the end of a flop's betting, a turn card, and the exact values of
the turn subgame that follows:

1. **The PBS.** Half are harvested: in S's flop solves (S against the it512M blueprint, the
   Phase 7 setup), the reaches of both players at each leaf, taken at one random iteration of
   the solve. A random iteration, as ReBeL samples [R], because the network is queried at every
   iteration of a solve, not only with the final ranges. The other half are random, as DeepStack
   made them [DS]: a random flop, a pot drawn from the harvested pots, and each player's range
   from DeepStack's recursive procedure (split the hands in half by hand strength and the
   probability at a random point, again and again). Why both: ReBeL found a network trained on
   random beliefs alone "fails to learn anything valuable" in its small hold'em game [R], while
   DeepStack and Supremus trained on random ranges, but with 10M to 50M examples.
2. **The turn card**: uniform over the 49 cards not on the flop, from the example's seed and
   number. Hands that hold it leave both ranges.
3. **The solve**: the turn subgame in the tree above, solved by `subgame`'s Discounted CFR (the
   search's settings) to 0.5% of the pot or at most 1,000 iterations, hands under 0.1% of the
   largest weight left out as the search leaves them out (they get no label from the solve;
   the amendment below gives them one). Each hand's value at the root, for both players, is the
   label. DeepStack solved with 1,000 CFR+ iterations and only fold, call, pot and all in [DS];
   Supremus with 4,000 DCFR+ iterations a player [SU].

**Amendment, 30 Nov 2026** (Manager Fred; decided before any data was made; the gate is
unchanged). Every hand off the board that a solve leaves out, under the prune or not in the
range at all, is labelled too, with its best-response value against the other player's solved
strategy: what it would win if it were dealt, taking the best action at each of its decisions.
On for the registered Stage 1 data (`phase9.json`, `data.solve.best_response`). The reason:
zero-reach hands are exactly what the flop search queries (its leaves' ranges hold hands the
turn solves' ranges don't reach), and a zero-reach hand's equilibrium value is its
best-response value, as in safe re-solving's counterfactual values [SS]; its strategy in a solve
is arbitrary, so its value under that strategy isn't unique. O1 is range-weighted, so its
reading doesn't change. The shards mark which labels are best responses' (format `PSVEX02`;
mask code 2 in the training arrays, 1 for a solved label), so the trainer can weight or mask
them: `networks.training.best_response_weight`, 1.0 in `phase9.json` (a best response's label
counts as much as a solved one). F's labels from T are marked the same way: code 2 on the hands
with no weight in the flop-end range. Tested on small exact games
(`engine/crates/subgame/tests/best_response.rs`): the label equals the hand's best response
worked out by brute force over its pure strategies, and is at least the hand's value under the
solve's own strategy for it.

**What it costs** (measured here on 4 Xeon threads, random full ranges, a tree like the
search's at 200 big blinds; `measure/timing.md`): a deep pot (SPR 23.6) took 21 to 28 s to 1%
and 30 s to 0.5% on 4 threads; leaving out the tiny weights as the search does brought 0.5% to
18 to 24 s (54 s on one thread, 775 MB). Shallow pots are much cheaper: 11.5 s at SPR 8, 5.0 s
at SPR 4, 1.2 s at SPR 1.5 (to 1%). On a C4A core that is about 3 to 63 core-seconds a solve;
the plan uses **40 (30 to 60)**, so a c4a-highcpu-64 Spot machine ($1.48 an hour) makes about
5,760 examples an hour, **about $0.26 per 1,000**, with 64 solves at once in about 50 GB.

**How many**: Stage 1 makes 40,000 (20,000 harvested, 20,000 random) and a test set of 2,000
(1,000 of each) that is used for nothing but the reports and the offline check. For scale,
DeepStack's turn network had 10M examples and took over 175 core-years on 6,144 cores [DS];
Supremus had 20M for the turn and 50M for the river [SU]. A learning curve (T trained on the
first 20,000 and on all 40,000) says whether more would help (Stage 1+).

**F's labels** come from T, as DeepStack labelled its auxiliary network from its flop network
[DS]: for each flop-end PBS, T's values for each of the 49 turn cards, averaged with card
removal. That costs network evaluations, not solves, so F can learn from many more PBSs: all the
harvested leaves (about 100,000) and random ones, 1M in all. The solved examples check F
without bias: a random turn card's exact values average to the true flop-end values, so F's
error against them is fair (section 5, O1).

**R's data** (Stage 3): random and harvested river PBSs solved with the river's full menu to
0.5%. Measured here: 72 to 211 ms a solve on one thread with random ranges (pruned as the
search prunes), so 1M examples take about 0.6 hours on a c4a-highcpu-64, under $1.

**CPU or GPU.** The labels come from our solver, which runs on CPUs, so data is made on the
same C4A machines `tools/cloud` already runs. Training at these sizes is small: about 5 PFLOP
for Stage 1 (T in three sizes on 40,000 examples, F's labels and F in two sizes on 1M), about 2
hours (1 to 3) of PyTorch on the 64 cores. A GPU would do it in minutes (an L4 machine,
g2-standard-8, is $0.51 an hour Spot [C]), but `tools/cloud` only runs C4A machines, and at
these sizes building GPU support costs more than it saves. Training also fits Kevin's Mac (the
40,000 examples are about 0.4 GB), as an option. GPUs matter at Stage 4.

## 3. Where the networks run, and how fast

**Inference in Rust**, in a new crate (`engine/crates/valuenet`): a feed-forward network is a
few matrix products, so a plain Rust forward pass with a fixed order of sums, batched, with no
outside model runtime. PyTorch is used only to train; the weights are exported to a file with a
checksum. Apple's Accelerate library could be an option on the Mac for the app; judged runs use
the plain Rust path, so they repeat bit for bit.

**Speed measured here** (a forward pass, numpy with OpenBLAS on the 4 Xeon threads, random
weights; `measure/timing.md`): batch of 20, S 0.8 ms, M 2.4 ms, L 4.3 ms; batch of 960, S 13
ms, M 39 ms, L 67 ms. The Rust pass is to be measured in Stage 0; these are the planning
figures.

| Use | Network calls | Added time a solve, 4 threads here (S / M size) | Today |
| --- | --- | --- | --- |
| F at the flop's leaves (V) | one batch an iteration, one row a leaf (about 13 to 20) | 0.1 / 0.3 s at the flop's mean 123 iterations; 0.33 / 1.0 s at its cap of 400 | flop p95 1.93 s, of which both players choosing costs about a third (1.45 times one chooser); V has no choosing |
| T at the flop's leaves (a timed variant) | one batch an iteration, a row for each leaf and turn card (640 to 980) | 1.1 to 1.6 / 3.2 to 4.8 s; 3.6 to 5.4 / 10 to 16 s at the cap | |
| R at the turn's leaves (Stage 3) | one batch an iteration, a row for each river start and river card (600 to 900) | 1.4 to 2.0 s (S) at the turn's mean 156 iterations; 2.7 to 3.9 s at its cap of 300, replacing the 48 river subtrees | turn p50 4.9 s, p95 13.5 s |

- **On Kevin's 8 GB M3 Mac.** Memory: S's bench peaked at 24.2 GB with 22.2 GB of leaf tables
  (the bundled checks run), so about 2 GB besides them; V has no leaf tables and adds a 14 to 80
  MB network, so it should run in about 2 to 3 GB, the first search agent here that fits the
  Mac. Speed is not measured: Stage 0 includes one bench Kevin runs on the Mac (`search bench`
  with an untrained network of the chosen size, since speed doesn't depend on the weights).
- **In the cloud.** Matches run one deal a thread. F adds about 0.3 to 0.9 thread-seconds to a
  flop solve that takes about 2 to 5 now (p50 to p95), and V drops the choosing, so a match
  should cost about what S's does. R would make the turn, most of a deal's time, about 2.5 to
  3.5 times cheaper (5 to 7 thread-seconds at the mean, against about 15 now), so matches would
  get cheaper too.
- **The 13 s turn.** F and T don't touch it: the turn still solves to the end of the hand. R
  does, to an estimated 2 to 4 s at p95 on these 4 threads, about half that with a smaller river
  network, and likely less on the Mac's matrix unit (to be measured).

## 4. What changes in the agent

V is S (`runs/phase7_slumbot/results/checks/decision.json`: it512M, both players choosing at
the leaves, each solve's average, flop 1% or 400 iterations, turn 2% or 300, river 0.5% or
1,000, prune 0.001, f32, preflop search off) with one change: at each flop leaf with chips
behind, the flop solve takes both players' values from F, called once an iteration with the
current reaches at every leaf. There are no continuation strategies to choose (F's value is
already that of good play by both from the leaf, given the ranges), so the leaf-choice setting
has nothing to do. Folds, all-in calls, the turn, the river, preflop, the ranges, re-solving
and every cap are as in S. One change, so a result is the leaf values'.

Not changed now, noted for later: Supremus's DCFR+ (the average strategy weighted from
iteration 100 on) and updating both players at once, which it found faster with networks at
the leaves [SU]; safe re-solving.

## 5. The gate for V (Stage 2), pre-registered

### Before any match: two checks, pass or stop

- **O1, closer than the tables.** On the 1,000 harvested test PBSs (real flop leaves of S, so
  each has its abstract turn start in the tables), each solved after one random turn card: for
  each PBS, the range-weighted mean squared error over both players' hands in the solve, of F's
  values and of the tables' lane 0 values (the blueprint for both players, read with card
  removal as the flop solve reads them), against the exact values. **Passes if F's error is
  lower, paired over the 1,000, at z <= -2.5.** It is fair although a turn card is random: the
  card adds the same noise to both errors, so their difference compares each with the true
  average. If O1 fails, the run stops: no match is played.
  Reported beside it: T's error on its test set; the tables' error on all 16 lanes and on the
  best lane for each PBS (a reading in the tables' favour); the label noise (100
  test PBSs solved again to 0.1% of the pot); the learning curve.
- **O2, V's bench**: 200 hands against the blueprint on 4 threads, seed 7581 (Phase 7's, so the
  times compare), the slowest decision within Phase 7's bounds (flop 40 s, turn 65 s, river 2
  s), no illegal action, peak memory reported. Over a bound, the run stops.

### The match

- **V against S**, heads-up at 200 big blinds in the Rust arena, duplicate deals (each deal
  played twice with the seats swapped), both seats on one stream of random numbers
  (`--shared-randomness 1`), 64 threads. Scored with AIVAT as in the f16 check (both agents
  report the chances they played with; neither answers for situations the hand didn't reach),
  the plain figure (all-in equity) beside it. If a result has no AIVAT figure or either agent
  has an unexplained decision, it is read on the plain figure, with the same N and z.
- **Pilot**: 2,000 deals on seed 9601, for the sd a deal. Never pooled.
- **N** = (3.34 x sd / 8)^2 deals, sd the pilot's AIVAT sd a deal in bb/100, rounded up to a
  multiple of 2,000, at least 8,000 and at most 40,000: an 80% chance to pass if V's edge is 8
  bb/100. Above an sd of 479 the cap binds, and the edge seen at 2.5 SE is then 2.5 x sd / 200.
  The job writes N and the seeds before the gate match.
- **G1, the match**: N deals in chunks of 2,000, chunk k on seed 9610 + k. **Passes when the
  pooled AIVAT figure has z = bb/100 / SE >= 2.5**, read on the gate match alone: no extra
  deals, no other seeds, no pooling with the pilot or the repeat.
- **G2, LBR wins less**: LBR `fcpa14` and `b56_14`, 10 runs of 1,000 hands each against V on
  seeds 7301 to 7310 and 7401 to 7410, paired deal by deal with Phase 7's LBR runs against S on
  the same seeds (the bundled checks played S's `b56_14` runs on 7401 to 7410 again and got the
  same figures). A run whose S file is missing or isn't on the same deals is played against S
  again in the same run. The difference (V minus S) is pooled over the runs with equal weights.
  **Passes if it is below 0 on both settings.** z is reported. (Kevin may choose the strict
  reading instead, before the launch: section 7.)
- **G3, fresh seeds**, played only after G1 and G2 pass: N deals on chunk seeds 9650 + k, read
  alone, z >= 2.5; and LBR on fresh seeds against both V and S (`fcpa14` on 9701 to 9710,
  `b56_14` on 9711 to 9720), the same reading as G2.
- **Promotion**: G1, G2 and G3 pass. Then V replaces S as the agent, and Kevin decides whether
  the Slumbot match and the GTO Wizard Benchmark play V.
- **Reported, not judged**: V against it512M, 8,000 deals in 4 chunks (seeds 9741 to 9744),
  beside S's +20.9 bb/100; the bench of the T variant (T at the flop's leaves over every turn
  card), for its time; each street's times and the run's peak memory.

Run order: O2, pilot, G1, G2, V against it512M, then G3 if G1 and G2 passed. Nothing in V is
changed after the run starts; a bug found means the whole plan is played again from O2 on the
same seeds, and both runs are logged.

**Proposed 2 Dec 2026** (section 12, safeguard 3; for Kevin): O5, V against S at other play, after
O2, and G2 moved before the pilot, each with a stop. The run order would be O2, O5, G2, pilot,
G1, V against it512M, then G3.

### Stage 3's gate: R at the turn, on the no-worse bar

R only saves time, so it is judged on Kevin's no-worse bar (29 Nov 2026), never as a claim of
strength.

- **C** is the agent after Stage 2 (V if promoted, else S). **C_R** is C with R at the end of
  the turn's betting in place of the river subtrees; the river is still solved in full when it
  comes.
- **O3**: on 1,000 test river PBSs (seed 5302), R's error against full-menu river values is not
  clearly worse than that of the "075" river the turn solves today: the paired difference (R
  minus 075) has z < +2.5; else stop.
  **O4**: C_R's bench (seed 7581) has a lower turn p95 than C's; else stop.
- **The match**: C_R against C as above, pilot seed 9801, N = (3.34 x sd / 2.0)^2 from 8,000 to
  40,000 (Kevin may raise the cap to 60,000), chunk k on seed 9810 + k. **Passes if bb/100 -
  2.5 SE > -2.0.** LBR as G2 on 7301 to 7310 and 7401 to 7410, paired with C's runs from Stage
  2: fails if LBR wins more against C_R at z >= +2.5 on either setting. Repeat after a pass on
  chunk seeds 9850 + k and LBR seeds 9901 to 9910 (`fcpa14`) and 9911 to 9920 (`b56_14`), the
  same reading.
- **Proposed 2 Dec 2026** (section 12, safeguard 3; for Kevin): O6, C_R against C at other play, after
  O4, and the LBR reading moved before the pilot, each with a stop.

## 6. Stages, costs and caps

All cloud runs are `tools/cloud` jobs on a c4a-highcpu-64 Spot machine at $1.48 an hour, each
with its own cap, launched from Kevin's Mac. A cap stops a run without losing what is done; it
goes on after a resume. Times use the measurements above, a two-searcher deal at about 1.1 s on
64 threads (1.03 to 1.24 s in the bundled checks' f16 chunks), a searcher against the blueprint
at 0.6 s (0.57 there) and Phase 7's LBR at 1.3 h for 20 runs against a searcher. Those matches
spread each flop solve over the idle threads. A harvest can't: its searcher runs on one thread
so that a chunk is the same bytes on any machine (section 11, item 4), so it is counted in
core-seconds. Stage 1 measured S against it512M at about 26 core-seconds a deal (a 250-deal
chunk in 13.7 min on 8 of 64 threads, 1 Dec 2026, because the arena played 32 deals a block).
Since 2 Dec 2026 a harvest plays one deal a block, so every thread works: about 0.11 h per
1,000 deals of S on 64 threads, plus each chunk's slowest deals at its end.

| Stage | What | Time | Estimate | Proposed cap |
| --- | --- | --- | --- | --- |
| 0 | Build and test (section 9), the 20bb dry run here, V's bench on Kevin's Mac | days of sessions | $0 | |
| 1 | `p9-data`: start and S's tables from the bucket's 34 parts (0.4 h), harvest 5,000 deals and 1,000 test deals (5.5 h as launched, on 8 of 64 threads; planned 0.8 h), 42,000 solves (7.3 h; 5.5 to 10.9), training (2 h; 1 to 3), O1 and reports (0.2 h) | 13 to 20 h, central 15.4 h (planned 8 to 15 h) | $19 to $30, central $23 (planned $12 to $23) | **$30** |
| 1+ | Optional, only by the rule below: V's own harvest (12,000 deals, one deal a block: 2.5 to 4 h, from Stage 1's 26 core-seconds a deal of S and V's slower flop; planned 2 h), 80,000 more solves (13.9 h; 10.4 to 20.8), retraining, O1 again. Estimated again from Stage 1's measured solves and training before it is proposed | 15 to 28 h | $22 to $42, central $29 | **$40** |
| 2 | `p9-gate`: O2, O5 (2 h, section 12), G2, pilot, G1, V against it512M, G3 | 13 h at N = 8,000 to 33 h at 40,000 (about 26 h at N = 28,000, an sd of 400) | $20 to $49, central $38; $12 to $27 if G1 fails (no repeat); about $4 if O5 stops it (before section 12: $17 to $46, central $35) | **$50** |
| 3 | `p9-river`: river harvest (from C's turn solves, one deal a block: about 0.1 to 0.2 h per 1,000 deals, its deals not set yet; in blocks of 32 about 8 times that) and 1M solves (0.6 h), R (1.5 h), O3, O4, O6 (2 h, section 12), LBR, pilot, match, repeat | 15 h at N = 8,000 to 34 h at 40,000 (the likely N on this bar) | $22 to $51 (before section 12: $19 to $48) | **$55** |
| 4 | Not planned here: the full set (flop-start and preflop networks, depth-limited search on every street, millions of examples) | | roughly $300 to $1,000 on GPUs | Kevin, later |

**In all**: about $112 for Stages 1 to 3 (central: $23, $38 and $51), $19 to $30 if O1 stops
it after Stage 1, up to about $130 ($170 with Stage 1+). Caps: $135, or $175 with Stage 1+.
(Before section 12's checks against other play: about $106. Before Stage 1's harvest was
measured: about $100, central $16 for Stage 1.) Stage 2's high end, $49, is close to its $50
cap: a cap stops the run near the end of G3, and it goes on after a resume (section 7).

**Quality safeguards** (`CLAUDE.md`, Kevin, 1 Dec 2026, after Phase 8's G4): section 12. Stage 1
was launched before them; Stages 2 and 3 meet all four before launch, and the manager checks
them. Section 12 adds a check against other play before each stage's match (O5 and O6, about
$3 each, in the rows above) and free small versions before each launch.

**Stage 1+'s rule**, fixed now: it is proposed only if O1 failed, or G1 failed with a positive
point estimate, and in either case T's validation loss on all 40,000 examples was at least 10%
below its loss on the first 20,000. Half of its PBSs are harvested from V's own flop solves (V
against it512M), so the data follows the agent that uses it, as ReBeL's self-play does [R].
After it, O1 is read again on the same test set; a V trained on the larger set is a new version
and goes through the whole of section 5 again, on new seeds registered before it runs.

**Stage 4** is a different scale: at Supremus's sizes (50M river, 20M turn, 5M flop and 10M
preflop examples [SU]) turn labels from exact CPU solves alone would cost about $5,000 at
$0.26 per 1,000, so it would need Supremus's route (each network's labels from depth-limited
solves with the network below at the leaves, as its river, turn, flop and preflop networks were
built in that order) on GPUs, and GPU machines in `tools/cloud`. It comes back to Kevin with a
price measured from Stages 1 to 3, only if they show the networks help.

## 7. For Kevin, before any launch

1. The caps: Stage 1 $30; Stage 2 $50; Stage 3 $55; Stage 1+ $40 if its rule calls for it.
2. G2's reading. Proposed: LBR's paired difference below 0 on both settings. The strict reading,
   z <= -2.5 on at least one and below 0 on both, would need about 4 times the LBR hands to
   have a fair chance (LBR's SE is about 34 bb/100 on 10,000 hands): about 16 more hours and
   $23 more in Stage 2 (G2's and G3's LBR, against V and S), with its cap at $75.
3. Stage 3's cap on N: 40,000 (proposed) or 60,000 (about $18 more, cap $75). At 40,000 deals
   and an sd of 200 the SE is 1.0, so C_R passes only if its measured figure is above +0.5
   bb/100; at 60,000 the SE is 0.82 and the bar is +0.04.
4. Whether a promoted V plays the Slumbot match and the GTO Wizard Benchmark (Phase 7's other
   two gate conditions), in place of S.

**Decided** (Kevin, 30 Nov 2026, relayed by Manager Fred). Stage 0 starts now.

1. Caps approved: Stage 1 $30, Stage 2 $50, Stage 3 $55. Stage 1+ ($40) was not discussed: it
   stays a proposal, and runs only if its rule calls for it and Kevin approves it then.
2. G2's reading: the proposed one, LBR's paired difference below 0 on both settings.
3. Stage 3's cap on N: 40,000.
4. Not decided yet.

**For Kevin, under the quality safeguards** (2 Dec 2026, section 12; the manager checks all four
rules before each launch):

1. Safeguard 1's rows over the line, each with a recommendation:
   - V's own choices (40,000 examples, the harvest from S, labels to 0.5%, F's labels from T,
     F's size): each unknown alone and measured as a sum by G1, G2 and O5. Recommended: adopt.
   - G2's reading and Stage 3's LBR reading, both chosen before the rule: in LBR's figure, G2
     lets a V that LBR beats by 34 bb/100 more than S pass 2.5% of the time, and Stage 3's lets
     a C_R 85 more pass half the time. To reconfirm, or the strict readings (G2's: about $23
     more, item 2 above).
   - O5's and O6's size: 500 deals an opponent (about $3 each) sees a pooled loss of about 10 to
     20 bb/100; 1,000 (about $6 each) about 7 to 14.
   - The choices inherited from S (the blueprint's abstraction, the solves' caps, the `075`
     river, the prune). Recommended: keep them for Phase 9.
2. Safeguard 3: O5 before Stage 2's pilot and O6 before Stage 3's, and each stage's LBR moved before
   its pilot, with their stops (about $3 a stage; the stages' estimates in section 6 include
   them).
3. The held-out reading after G3: a condition, reported only, or not run.
4. Kevin's Mac for the free versions (safeguard 2): about 13 hours before Stage 2 (22 with S beside
   V) and 10 before Stage 3; and, if A4's Mac brief hasn't put S's table file on the Mac,
   whether to download it for this (about $3.40), so the free version meets S itself.
5. Stage 2's cap: the estimate's high end ($49) is close to the $50 cap; a cap stop near the end
   of G3 resumes after Kevin's approval.

## 8. Risks, and what makes us stop

1. **Random ranges teach little.** ReBeL's random-belief network failed in its small game [R].
   Half the data is harvested for that reason, and Stage 1+ harvests from V. O1 shows it.
2. **Too little data.** 40,000 against DeepStack's 10M (with bucketed inputs). Suit renaming and
   per-combo inputs help; the learning curve shows the slope. Fallbacks: Stage 1+, or bucketed
   inputs as DeepStack had.
3. **Label noise.** 0.5% of the pot against Supremus's 4,000 iterations. Measured on 100 test
   PBSs re-solved to 0.1%; if it is near F's error, the target tightens (about 1.4 times the
   cost for each halving, measured).
4. **Errors add up** from T to F. O1 measures F itself against exact solves, so the sum is what
   is judged.
5. **Networks can lose to simpler leaves.** Modicum tried a small network in place of its
   rollouts and found it 11 ± 10 mbb/g worse (`STATE_OF_THE_ART.md`, [M]); a DeepStack
   reimplementation lost to Slumbot by 63 ± 40 mbb/g until Supremus fixed the details [SU]. So
   the gate is head to head against S, with one change.
6. **A small gain can't be seen.** With an sd of 479 or more at N = 40,000, the smallest edge
   seen at 2.5 SE is 6 bb/100 or more. A real gain of 3 bb/100 would fail and be reported as
   such.
7. **Other opponents.** Slumbot or LBR can put ranges where the harvest never went; the random
   half is there for them, and G2 checks LBR. Section 12 adds O5 and O6, the agents against
   the tuning styles and bets off the menu before each match, and free versions before launch.
8. **Repeatability.** Judged runs use the plain Rust forward pass with a fixed order of sums;
   the Mac's Accelerate path (if built) is for the app only.
9. **Cost.** Solve times could be off by half (30 to 60 core-seconds); Spot machines can be
   taken back (runs resume). The caps stop a run with its results kept.
10. **CI.** The trainer's tests need PyTorch, and the Python check fails when a test is
    skipped, so `python.yml` installs CPU PyTorch.

**Stop the value-network line** (back to Kevin with the measured errors, and the finer blueprint
and preflop work go first) if: O1 fails after Stage 1 and the learning curve is flat; or O1 fails
again after Stage 1+; or G1 fails with a point estimate at or below 0; or LBR wins more against
V at z >= +2.5 on either setting.

Rules: B0 is untouched. Labels come from our own solver, never from recorded play (rule 3). All
play is offline against our own agents. GTO Wizard Benchmark hands are never data or a
choice between versions. No code from TexasSolver, postflop-solver or any other solver or
network project is read or copied; the papers are paraphrased.

## 9. What must be built first (Stage 0)

Engine and solver work, so the sessions run at xhigh effort (CLAUDE.md).

1. **`engine/crates/valuenet`** (new): the network file (sizes, the suit-renaming version, the
   training data's hash, a checksum), the batched forward pass in plain Rust, suit renaming of
   board and ranges, the zero-sum layer. Tests: outputs equal PyTorch's on 1,000 fixed inputs
   (a fixture) to 1e-5; the two players' weighted values add up to the pot; all 24 renamings of
   a PBS give the same values.
2. **`search`**: a leaf-source setting (`tables`, the default; `fnet`; `tnet` for the timed
   variant), and the harvest (each flop leaf's reaches at one seeded random iteration of each
   solve). Tests: on a small game, with an exact oracle in the network's place (the rest of the
   hand solved for the leaf's current ranges), a depth-limited flop solve reaches the full
   game's values within its target (ReBeL's "perfect value net" check [R]); with the default
   settings, every decision is main's bit for bit (as the f16 and preflop work checked).
3. **`subgame`**: each hand's value at the root for both players (its best-response code
   already computes values hand by hand).
4. **The data job** (`search valuedata --config`): harvested or random PBSs (DeepStack's
   procedure with a real hand-strength order), the turn card, the solve, the labels, in shards
   with checksums, under the `tools/cloud` contract (SIGTERM exits 75 within a second; a resume
   solves nothing twice; the same shards bit for bit on any number of threads). Test: the mean
   of sampled-card labels equals the exact average over turn cards on a small game.
5. **`tools/valuenet/`** (Python, PyTorch): the data reader, the trainer (Adam, Huber loss as
   in DeepStack, Supremus and ReBeL, batch 1,024, early stopping on validation, combos left out
   of a solve masked), export, F's labels from T, O1, the learning curve and the reports.
6. **`runs/phase9/phase9.json`** (the seeds of section 10 and the sizes above, as the jobs read
   them, checked by a test against this file) and a checker `gate.py` that reads every
   decision again from the downloaded results, as Phase 7's did.
7. **The dry run**, here at 20 big blinds and $0: the groundwork's 20bb blueprint trained again,
   a few thousand turn solves, small T and F, V against S for 2,000 deals (reported, not
   judged), to find problems before money is spent. And V's bench at 200 big blinds on Kevin's
   Mac with an untrained network, for its speed.

## 10. Seeds

None of these appear in the repository's earlier plans or configs (checked 30 Nov 2026), except
7581 and the LBR seeds 7301 to 7310 and 7401 to 7410, which are Phase 7's on purpose.

| Seeds | Use |
| --- | --- |
| 5201, 5202 | random flop-end PBSs: training; test |
| 5211 to 5213 | harvest, S against it512M (2,000, 2,000 and 1,000 deals): training |
| 5214 | harvest, S against it512M, 1,000 deals: test |
| 5221 to 5226, 5231 | Stage 1+: V's harvest (6 x 2,000 deals); random PBSs |
| 5251 to 5253 | training (initial weights and order) for sizes S, M and L |
| 5261 | random flop-end PBSs for F's labels |
| 5301, 5302, 5311 to 5313 | Stage 3: random river PBSs (training, test); harvest from C's turn solves |
| 7581 | benches (O2, O4) |
| 7301 to 7310, 7401 to 7410 | LBR `fcpa14`, `b56_14` (G2, and Stage 3's first reading) |
| 9601; 9611 to 9630 | Stage 2: pilot; gate chunks (seed 9610 + k) |
| 9651 to 9670 | Stage 2: repeat chunks (9650 + k) |
| 9701 to 9710, 9711 to 9720 | Stage 2: fresh LBR seeds, `fcpa14`, `b56_14` |
| 9741 to 9744 | Stage 2: V against it512M (reported) |
| 9801; 9811 to 9830; 9851 to 9870 | Stage 3: pilot; chunks (9810 + k); repeat chunks (9850 + k) |
| 9901 to 9910, 9911 to 9920 | Stage 3: fresh LBR seeds |

## 11. As built (Stage 0)

What the Stage 0 code does where section 9 left a choice open or said it another way. Nothing
here changes a gate, a seed or a cap.

**The engine** (`engine/crates/valuenet`, `search`, `subgame`):

1. **The exact-oracle check is one street lower.** There is no full flop-to-river solver to
   compare with (`subgame` solves river and turn spots), so `search/tests/phase9.rs` runs the
   flop's depth-limited solver (`flop.rs`, the code V uses) on a turn tree: its leaves at the end
   of the turn's betting are valued by an oracle that solves the river exactly for every river
   card at the leaf's current ranges and averages over the card as `netleaf` averages a T
   network over the turn card. It is compared with `subgame`'s full turn solve: the values agree
   within twice the sum of the three solves' exploitabilities. The same code paths are tested
   as on the flop (network leaves, the conversion to the solver's units, the batched calls, the
   average over the next card).
2. **The zero-sum check is in centered form**: values are shares of the pot less one half, so
   the two players' weighted values add up to 0 (the same as the shares adding up to the pot).
   The network's zero-sum layer makes them do.
3. **Two network calls an iteration**, one for each player's walk, each batched over every leaf
   of the flop. A player who doesn't reach a leaf at an iteration is given its range at the
   start of the street, so its combos still get values for their regrets.
4. **The harvest**: a leaf neither player reaches at the drawn iteration is left out; a player
   who doesn't reach it is recorded with its range at the start of the street, as the network is
   asked. S's flop is solved on one thread while harvesting (`flop_parallel` false), so a
   harvest chunk is the same bytes on any machine and any number of threads; harvesting changes
   no decision (tested). Since 2 Dec 2026 the chunk's match plays one deal a block
   (`valuedata::HARVEST_BLOCK`; the arena's `MatchConfig::block`, 32 before): a thread plays one
   block at a time, so in blocks of 32 a 250-deal chunk kept 8 of 64 threads busy (Stage 1, 13.7
   min a chunk). A chunk is the same bytes in blocks of 1, 7 or 32 on 1 to 3 threads (tested);
   the match's sums in its `.json` differ only in their last bits.
5. **Main's decisions bit for bit** are checked by a fingerprint recorded on main (8 hands and
   two off-tree bets on the small blueprint), exactly on x86_64 Linux, where it was recorded:
   elsewhere the system library's `powf` can differ in the last bit, and the test checks that
   the decisions repeat.
6. **Pruning and the turn card**: combos under `solve.prune` (0.1%) of the largest weight are
   left out at the end of the flop, before the turn card is drawn. Then an example's values,
   scaled by (47/45)(R_c/R) (R the other player's range, R_c without the combos holding the
   card), are an unbiased estimate of the flop-end value; `tests/valuedata.rs` checks that their
   mean over every turn card is the exact average.
7. **Seeds within the job**, so the registered seeds are all it needs: chunk k of the harvest
   run with seed s plays on seed 1000 s + k (5,211,000 and up, far from section 10's); the
   harvested states solved are the first by a hash of their key; each example's turn card is
   drawn from a hash of its run's seed and its number.
8. **Two more outputs of the data job**: the leaf tables' values for the harvested test states
   (`tables-test.tab`), which O1 compares with F's, and the label noise (the first test
   examples solved again to a tighter target, `noise-NNNNN.vex`).
9. **Stops**: a SIGTERM gives up only the unit being run (a leaf part, a harvest chunk or a shard
   of solves); the resume does that unit again and nothing else.
10. **The forward pass** uses the `matrixmultiply` crate's `sgemm` (pure Rust) in fixed blocks of
    64 outputs, so it is the same on any number of threads. Measured on the same 4 Xeon threads
    as section 3 (`valuenet/README.md`): batch of 20, S 1.43 ms, M 3.50 ms, L 5.52 ms; batch of
    960, S 28 ms, M 83 ms, L 117 ms. That is 1.3 to 2.2 times numpy's OpenBLAS figures in
    section 3, and with two calls an iteration (item 3) F adds about 0.35 / 0.86 s (S / M) to a
    flop solve at its mean of 123 iterations and 1.1 / 2.8 s at its cap of 400, against section
    3's 0.1 / 0.3 and 0.33 / 1.0 s. T at the leaves (the timed variant) would add about 7 s (S)
    at the mean. Both are far inside O2's flop bound of 40 s, and O2's bench measures V's real
    times; a faster pass (another matrix library, or one call an iteration) can come later if
    the times matter.
11. **The PyTorch comparison** (1,000 fixed inputs to 1e-5) passes: the engine's outputs are at
    most 3e-8 from PyTorch's, on outputs of sd 0.06, on 1 and 3 threads
    (`tools/valuenet/tests`).

**The trainer** (`search netdata`, `netvalues`, `o1`; `tools/valuenet`):

12. **The engine makes the training arrays** (`.npy`) in the network's standard naming of the
    suits (`valuenet::standard_row`), so Python never renames suits and the networks train on
    exactly the inputs they get in play. A label is kept where the solve labels a combo and no
    board card blocks it, with its code (1 solved, 2 a best response's, item 24).
13. **F's labels**: T averaged over the turn card at each flop-end state, by the code the flop
    search runs (`NetLeaves`), on the ranges pruned as the solves prune them (combos under 0.1%
    of the largest weight out); a combo is labelled where its pruned weight is above 0, and
    with the best responses on, every other combo off the flop with code 2 (item 24).
14. **F's states and sizes**: every harvested training state (`pool-train`, one of each) and
    900,000 random ones from seed 5261, so about 1M in all with the about 100,000 harvested
    (section 2). Section 2 says "F in two sizes": S and M, the two section 3 times.
15. **The validation part** is one state in ten by a hash of its key (`splitmix64(key) % 10 ==
    0`), for T and F, so a state is on the same side in every run and in the learning curve's
    first 20,000 rows.
16. **Training, where section 9 named no value**: Adam at a learning rate of 0.001, halved after
    4 epochs without a better validation loss, stopped after 10 such epochs or at 200; the best
    epoch's weights kept; the Huber loss's delta 1, averaged over the labelled values (a best
    response's at `best_response_weight`, item 24). A run repeats on the same machine with the
    same threads.
17. **The error** in the reports and O1: for each player, the squared error over the labelled
    combos weighted by the player's range, divided by that range's labelled weight; then half
    the sum over the two players. O1's target is each solved example's flop-end estimate (item
    6), and the tables' lanes (`tables-test.tab`) are read at the same pruned ranges as the
    solves, so F and the tables are judged on the same hands.
18. **A network's `data_sha256`** is the sha256 of its arrays' description (`t.json` or
    `f-train.json`), which holds the data job's manifest's sha256.
19. **The solves' shard** is 512 states, so 64 threads stay busy to the end of a shard; a stop
    gives up at most one shard (about 5 minutes).
20. **Memory**: `search netvalues` holds F's labels in memory, about 45 GB for 1M states, inside
    the c4a-highcpu-64's 128 GB; training reads its arrays from disk as it goes.

**The plan file, the checker, the pipeline**:

21. **`phase9.json`** holds the Stage 1 data job's config as `search valuedata` reads it (its
    `data` key), then the networks, O1, Stage 1+'s rule, the bench, Stages 2 and 3 and the caps.
    `tools/valuenet/tests/test_plan.py` checks it against this file's text and tables, and
    `search/tests/valuedata.rs` that the data job takes its `data` key as it is.
22. **Stage 1 is one command**, `python -m tools.valuenet stage1` (`tools/valuenet/README.md`),
    and `gate.py 1 OUT` reads its decisions again. It runs on any machine with PyTorch. On the
    cloud machine PyTorch comes from pinned wheels (Manager Fred, 30 Nov 2026: option (a)):
    `tools/cloud`'s `TRAINER_PYTHON_REQUIREMENTS`, off by default, names a file of wheels pinned
    by version and sha256 (`tools/valuenet/requirements-cloud.txt`, PyTorch 2.15.0's CPU build
    for C4A and its dependencies), installed into a venv at the machine's setup, which fails if
    a hash doesn't match (`tools/cloud/tests`, both paths). On the machine it runs as
    `python3 -m tools.valuenet.job` (`job.py`, under the trainer contract), with WORK and OUT
    one folder, so the data job's finished files and every result are top-level artifacts that
    a new machine gets back (`cloud-stage1.env.example`; `LAUNCH_STAGE1.md`, Kevin's brief).
    A move costs the step it stopped in: the table file is put together again from the parts,
    and the arrays are made again (T's in minutes; F's labels with `search netvalues`).
    O1's two files are in OUT itself (`o1.jsonl`, `o1.json`), not in `OUT/o1`.
    `stage1_rehearsal.py` runs the job under the real supervisor with the real engine on a
    small blueprint, moving machine twice (`experiments.md`).
23. **Stages 2 and 3's jobs are not built** (section 9 doesn't list them). `gate.py` reads their
    results under Phase 7's file names (`bench.json`, `pilot.json`, `match-NN.json`,
    `compare-SETTING-NN.json` and so on, its docstring); the jobs, when built, write those names.
    In `search match --against search`, V is side B (`search-b`, with `--b-leaf-source fnet
    --b-value-net F`) and S side A (`phase9.json`, `stage2.match`).

**The best-response labels** (section 2's amendment of 30 Nov 2026):

24. **How they are made**: after a turn solve, `subgame` walks the same tree again with the
    labelled player's range holding every combo off the board (the solved ones at their
    weights, the left-out ones at 0), taking the best action for each combo at each of its
    decisions against the other player's solved strategy
    (`exploit::best_response_root_values_for`). A combo at weight 0 changes nothing for the
    other player, so the walk is the solve's own game; the values become counterfactual values
    as the solved ones do. Two walks a solve: in the dry run the same 480 turn solves (about
    61 iterations each) took 1.7% longer with them than without, within the timing's noise
    (`dryrun/results/best_response_timing.json`).
    `search::solve` gives them by lbr index for every combo (`StreetSolve::best_response`);
    over the solved combos they add up to the solver's own exploitability
    (`search/tests/phase9.rs`). The examples mark them (`Example::best`, `PSVEX02`), the arrays
    carry code 2 (`search netdata`; `search netvalues --best-response on`), and the trainer
    weights them by `best_response_weight` (`--best-response-weight`, 1.0; 0 leaves them out),
    reporting the validation loss over each kind of label as well. `gate.py` checks the weight
    and that F's labels were made as the plan says.

## 12. Quality safeguards for Stages 2 and 3

Proposed 2 Dec 2026 by a worker session for Manager Fred, at $0: nothing here has been run or
spent, and each change to a stage below is for Kevin (section 7). `CLAUDE.md`'s four quality
safeguards (Kevin, 1 Dec 2026, after Phase 8's G4) apply to every plan that trains, changes or
certifies an agent. Stage 1 was launched before them. Stages 2 and 3 meet all four before
launch, and the manager checks them.

### Safeguard 1: the trade-offs

A trade-off's cost is what the cheaper choice could cost in play, in bb/100, against each kind
of opponent: S (the current best), it512M, LBR, the tuning styles and bets off the menu. V
differs from S in one thing, the flop's leaf values, but that one change is built from several
cheaper choices whose costs can't be measured one at a time at a sensible price. The gate
measures their sum: against S (G1), LBR (G2) and, with this section, other play (O5). So most
rows read "unknown alone", which the rule counts as over the line: they go to Kevin, each with
a recommendation.

**Stage 2: V's own choices**, made in Stage 1, which is paid for. Recommended: adopt them, as
the gate measures their sum against S, LBR and other play.

| Choice | Saves | Estimated cost | How it is measured | Over the line |
| --- | --- | --- | --- | --- |
| 40,000 solved examples (DeepStack had 10M, Supremus 20M) | about $2,600 for 10M, at $0.26 per 1,000 | unknown alone | O1 and the learning curve (errors in values, not bb/100); in bb/100 only as the sum (G1, G2, O5) | yes (unknown) |
| The harvested half from S's solves, not V's (Stage 1+ harvests from V) | Stage 1+, $22 to $42 | unknown alone | O1 is read on S's states; O5 and G2 reach ranges S's harvest never saw | yes (unknown) |
| Labels to 0.5% of the pot or 1,000 iterations, not 0.1% | about 2.2 times the solves (1.4 times a halving): about $13 in Stage 1 | unknown alone | the label noise (100 test PBSs solved again to 0.1%) beside F's error, in Stage 1's report (risk 3) | yes (unknown) |
| F's labels from T, not from solves | 49 turn solves for each flop-end state | unknown alone; T's error carries into F (risk 4) | O1 judges F itself against exact solves | yes (unknown) |
| F's size: the smallest within 2% of the best validation loss | about 0.5 s a flop solve at the mean (M against S, section 11, item 10) | unknown alone; a validation loss up to 2% worse | each size's validation loss, in Stage 1's report | yes (unknown) |

**Stage 2's tests** (a smaller or lighter test is a trade-off too):

| Choice | Saves | Estimated cost | How it is measured | Over the line |
| --- | --- | --- | --- | --- |
| G1 at most 40,000 deals, sized for an 8 bb/100 edge | the deals beyond 40,000 | none in play: z >= 2.5 keeps a false pass near 0.6% at any N; a smaller N can fail a better V (risk 6), not pass a worse one | G1's SE | no |
| G2's reading, below 0 on both settings, 10 runs of 1,000 hands (Kevin, 30 Nov, before the rule) | about 16 h and $23 against the strict reading (section 7) | in LBR's figure, not bb/100: a V that LBR beats by 34 bb/100 more than S (1 SE) on both settings passes 2.5% of the time, by 10 more 15%, by as much 25% | G2's z, reported | yes: to reconfirm |
| G1 meets only S, on V's own menu | O5's cost | unknown against other play | O5 (safeguard 3) | answered by O5 |
| O5 at 500 deals an opponent, without replays | about $3 for each further 6,000 deals; 6 plays a hand would cost about 4 times as much | sees a pooled loss of about 10 to 20 bb/100, and 40 to 80 at one opponent (2.5 and 3 SE at an assumed sd of 300 to 600 a deal, which the free version measures); smaller losses pass unseen | O5's SE, reported | yes |
| No held-out reading for V's promotion (`CLAUDE.md`: judge promotions on them) | about $1 | unknown | nothing in Phase 9 (nor in Phase 7) | yes: an option under safeguard 3 |

**Inherited from S, unchanged in V and C_R.** Adopted in Phase 7, before the rule, and the same
on both sides of every Phase 9 match, so no Phase 9 condition measures them. Recommended: keep
them for Phase 9; changing them is other work (the roadmap's finer blueprint and preflop
search).

| Choice | Saves | What is known | Over the line |
| --- | --- | --- | --- |
| it512M's abstraction: 200 buckets and the `rich` menu, raises before the flop read as menu sizes | the blueprint's size and training time | Phase 5: the standard menu was 13.6 to 16.6 bb/100 less exploitable to LBR than the small one; buckets from 10 to 200 showed nothing in LBR. LBR `b56_14` won +236.5 ± 30.4 against S, and the preflop search of off-menu raises was 60.8 ± 39.9 better there, short of its bar (z -1.52) | yes, against bets off the menu: known since Phase 7 |
| Solve caps and targets: flop 1% or 400 iterations, turn 2% or 300, river 0.5% or 1,000; prune 0.1% | time a decision (turn p95 13.5 s on 4 threads) | unknown in bb/100 | yes (unknown) |
| The river inside the turn's solves at `075` | the turn's time | unknown; Stage 3's O3 is the first measure of its error | yes (unknown) |

**Stage 3: C_R's choices and tests.**

| Choice | Saves | Estimated cost | How it is measured | Over the line |
| --- | --- | --- | --- | --- |
| R at the turn's leaves in place of the 48 river subtrees | the turn 2.5 to 3.5 times faster (section 3) | at most about 2 bb/100 against C, by the bar (bb/100 - 2.5 SE > -2.0); unknown against other play | the match; O6 (safeguard 3) against other play | against C, no; against other play, yes, within O6's limit |
| R's data: 1M river solves (Supremus had 50M) | about $44 for 50M | unknown alone | O3 (errors in values, not bb/100), then the match | yes (unknown) |
| R's size, chosen on validation as F's is | time at each turn iteration | unknown alone | each size's validation loss | yes (unknown) |
| Stage 3's LBR reading: fails only if LBR wins more against C_R at z >= +2.5 | the LBR hands a stricter reading needs | in LBR's figure: a C_R that LBR beats by 85 bb/100 more than C (2.5 SE) passes half the time | its z, reported | yes: Kevin's bar says LBR doesn't win more; to reconfirm the reading |
| N at most 40,000 (Kevin, 30 Nov) | about $18 against 60,000 | none in play: a smaller N makes the bar harder to pass (+0.5 bb/100 at an sd of 200) | the match's SE | no |
| O6 at 500 deals an opponent, without replays | as O5 | as O5, against the bar of -2.0 | O6's SE, reported | yes |

### Safeguard 2: the free small version

**Stage 2's**, after Stage 1 (with O1 passed) and before Stage 2's launch. It runs on Kevin's Mac
at 200 big blinds with Stage 1's F (the size Stage 1 kept), it512M and its bucket tables, which
are all on the Mac (`mac_bench.sh`'s defaults): $0, about 13 hours on 4 threads (estimated from
the Xeon times here; step 1 measures the Mac's). Never the held-out tables.

S, the current best, plays there only if its 22.2 GB leaf table file is on the Mac. Read into
memory it needs 24 GB; memory-mapped (A4, PR #92: opt-in, the same play bit for bit) it played
in about 1 GiB besides the file under an 8 GiB cap (`experiments.md`, "A4"). A4's own Mac brief
(`runs/a4/MAC.md`) downloads that file, about $3.40 of egress, asked of Kevin first. So:

- **If the file is on the Mac**, S plays too, mapped (`--map on`, `?map=1`): step 2 also plays S
  on its Phase 7 deals again (the same play, as a check of the file and the build), and steps 3
  and 4 compare V with S directly, paired (S the base at the tables; both against the same bots
  and LBR seeds), with it512M beside them. About 22 hours of the Mac instead of 13.
- **If it isn't**, the current best is met through S's own Phase 7 results on the same deals and
  seeds, as below, and V against S at other play waits for O5, in the paid run before G1.
  Downloading the file only for this is a cost, so it is Kevin's call.

1. **O2 at $0**: `mac_bench.sh` with Stage 1's F in place of the untrained one: 200 hands on
   seed 7581, 4 threads; each street's times and the peak memory against O2's bounds.
2. **Against the current best**: V against it512M on Phase 7's gate chunk 1 (seed 7601, 2,000
   deals), paired deal by deal with S's result on the same deals (`runs/phase7/results/`
   `match-01.json` and its `.deals`, on Kevin's Mac), on AIVAT and the plain figure. About 5 h.
3. **The tuning tables, heads-up at 200 big blinds**: `tools/compare.py --players 2`, V as the
   base and it512M as the other in the app's seat, on the six one-style tuning tables
   (`stations`, `nits`, `tags`, `lags`, `maniacs`, `fish247`; heads-up, `mixed` draws one of the
   same five styles a deal), 250 deals (500 hands) a table on seed 9561, without replays
   (`--resample 1`); B0 against it512M on the same hands beside it. The bots open for 3 to 4 big
   blinds or limp, re-raise to 3 times, bet 0.5 to 0.9 of the pot after the flop and raise to 3
   times the bet plus a fifth of the pot. About 3 h.
4. **Bets off the menu**: the arena's `random` (any raise from the minimum to the pot),
   `minraise`, `raise` (the pot), `mixed` (half the pot, the pot, all in) and `tag` (opens of
   2.5 big blinds, half-pot bets), 200 deals each, bot k on seed 9561 + k (9562 to 9566, in that
   order), V and it512M each against the same deals, paired; and LBR `b56_14` against V on
   seeds 7401 and 7402 (2 runs of 1,000 hands), paired with Phase 7's runs against S on them.
   About 5 h.
5. **O5's rehearsal**, in a session at 20 big blinds: O5 end to end (V and S against all twelve
   opponents, the job's stop, `gate.py`'s reading) with the dry run's blueprint, tables and
   networks (`dryrun/run.sh`), as `stage1_rehearsal.py` did for Stage 1. Its figures say nothing
   of V's strength (the dry run's F failed O1): it checks the code before money is spent.

It reports each result with its SE; the sd a deal against each kind of opponent (for O5's size);
the share of V's decisions after a bet off the menu (before the flop read as a menu size, after
it added to the solve's tree) and its fallbacks; all-ins before the flop with hands outside the
top 25% (`tools/simulate.py`'s flag); and anything systematic.

**Stop and report before Stage 2 is launched** if: V minus S on chunk 1's deals is below 0 at z
<= -2.5; V minus it512M is below 0 at z <= -2.5 pooled over the six tables or over the five bots,
or at z <= -3.0 at one of them; LBR wins more against V than against S at z >= +2.5; there is an
illegal action, a crash or a decision over O2's bounds; or a systematic pattern shows (one action
at nearly every decision of a kind, calling down after bets off the menu, all-ins before the
flop with weak hands). With so few deals it sees only large losses (about ±10 bb/100 in step 2,
±50 at a table): it looks for systematic problems, it is not a gate.

**Stage 3's**, before Stage 3's launch, $0:

1. **R_small**, in a session: 100,000 random river PBSs (seed 5331) solved with the river's
   full menu (about 1 to 2 h on 4 threads at 72 to 211 ms a solve), R in size S trained on them,
   and O3 read on 1,000 PBSs of seed 5332 (not 5302, the registered test set). It has a tenth of
   R's data, so the report gives its loss on half of it too, as a learning curve, and a near miss
   on O3 is read with that in mind.
2. **On Kevin's Mac at 200 big blinds**, with V standing in for C unless C is S and S's table
   file is on the Mac (R changes the turn's leaves alike under either flop): O4 at $0 (V_R's bench against
   V's from Stage 2's step 1); V_R against V, 500 deals on seed 9761 with shared randomness;
   V_R as the base and V as the other at the six tuning tables (seed 9763); and V_R against the
   five bots on Stage 2's seeds (9562 to 9566), paired with V's results there. About 10 h.
3. **O6's rehearsal** at 20 big blinds, as O5's.

**Stop and report** if: R_small's O3 fails (R minus 075 at z >= +2.5); V_R's turn p95 is not below
V's; V_R minus V is clearly below the bar (bb/100 + 2.5 SE < -2.0) head to head, pooled over the
tables or pooled over the bots; there is an illegal action, a crash or a decision over the
bounds; or anything systematic shows.

### Safeguard 3: coverage, and a check against other play before each match

| Condition | Opponent | Bets it meets |
| --- | --- | --- |
| O1 | none: F's error on S's harvested test states (S against it512M) | the states S reaches against the blueprint |
| O2 | it512M, 200 hands (time only) | the blueprint's menu |
| O5 (new, before the pilot) | the six one-style tuning tables heads-up; the arena's `random`, `minraise`, `raise`, `mixed` and `tag`; it512M with its raises before the flop 4 times larger | limps and opens of 3 to 4 big blinds, bets of 0.5 to 0.9 of the pot, raises from the minimum to the pot, half-pot and pot bets, raises before the flop 4 times the menu's |
| G2 (moved before the pilot), and G3's LBR | LBR `fcpa14` (fold, call, pot, all in) and `b56_14` (56 bet sizes), every street | `b56_14`'s sizes, mostly off V's menu |
| G1, and G3's match | S | the blueprint's menu: S and V share it |
| Reported: V against it512M | it512M | the blueprint's menu |
| Optional, for Kevin: a held-out reading | the four held-out tables heads-up | overbets, small bets, traps, switching styles, random styles |
| Stage 3's O6 (new, before its pilot) | as O5 | as O5 |
| Stage 3's LBR (moved before its pilot) | as G2 | as G2 |
| Stage 3's match | C | C's menu, shared with C_R |

O1, O2, G1 and Stage 3's match meet only the agent's own menu, so each stage gets checks
against other play before its match:

- **O5 (Stage 2), after O2.** V and S each play the same deals against twelve opponents, none of
  which plays the blueprint's strategy and most of whose sizes the menu lacks: the six one-style
  tuning tables heads-up (through `tools/compare.py`, S the base and V the other, at 200 big
  blinds, without replays); the arena's `random`, `minraise`, `raise`, `mixed` and `tag`; and
  it512M with its raises before the flop made 4 times larger (`search pair`'s opponent). 500
  deals an opponent, opponent k on seed 9580 + k in that order (9581 to 9592): 6,000 deals,
  about 2 h (1.5 to 3) and $3 on the machine. The figure is V minus S, paired by deal, plain
  (all-in equity: not every bot reports its chances, so no AIVAT). **It stops the run** (no
  match; back to Kevin with the figures) if the twelve, pooled with equal weights, are below 0
  at z <= -2.5; or one opponent is at z <= -3.0 (a false stop about 2% of the time in all, if V
  plays as S does); or there is an illegal action, a crash or a decision over O2's bounds.
  Reported: each opponent's figure and SE, each agent's share of decisions after a bet off the
  menu, the fallbacks and the sd a deal.
- **G2, moved before the pilot.** It meets bets off the menu (`b56_14`) and costs the same
  wherever it runs. Its reading is unchanged (below 0 on both settings to pass). It stops the
  run before the pilot only on section 8's condition for stopping the line, LBR winning more
  against V at z >= +2.5 on either setting, which today is read only after G1 is paid for. A
  G2 that fails without that still lets the match be played and reported. **Run order**: O2,
  O5, G2, pilot, G1, V against it512M, then G3 if G1 and G2 passed.
- **O6 and Stage 3's LBR, before Stage 3's pilot**: the same for C_R minus C, against the same
  twelve opponents, 500 deals each, opponent k on seed 9780 + k (9781 to 9792). O6 stops the run
  if the pooled figure is clearly below the no-worse bar (bb/100 + 2.5 SE < -2.0), or one
  opponent's is (bb/100 + 3 SE < -2.0), or there is an illegal action, a crash or a decision
  over the bounds. Stage 3's LBR runs next and stops the run on its own fail condition (LBR wins
  more against C_R at z >= +2.5 on either setting). **Run order**: data, R, O3, O4, O6, LBR,
  pilot, match, repeat.
- **Optional, for Kevin: a held-out reading.** No Phase 9 condition meets the held-out tables,
  and `CLAUDE.md` says to judge promotions on them (Phase 7's promotion didn't either). After G3
  passes: V minus S at the four held-out tables heads-up (`heldout`, `regulars`, `switchers`,
  `wildcards`), as O5 plays the tuning ones, 500 deals each, about 40 minutes and $1. Either a
  condition (not below 0 pooled at z <= -2.5) or reported; never used to change V.

**Seeds** (checked 2 Dec 2026: none is in an earlier plan or config; Phase 7's 7581, 7601, 7401
and 7402 are reused on purpose). They go into `phase9.json` and section 10 with Stage 2's job,
after `gate.py 1` has read Stage 1: `phase9.json` is the plan file Stage 1 runs on, and `gate.py
1` checks its sha256, so it stays as launched until then.

| Seeds | Use |
| --- | --- |
| 9561; 9562 to 9566 | Stage 2's free version: the tuning tables; the arena's bots |
| 9581 to 9592 | Stage 2: O5, opponent k on 9580 + k |
| 5331, 5332; 9761; 9763 | Stage 3's free version: random river PBSs (training, test); V_R against V; the tuning tables |
| 9781 to 9792 | Stage 3: O6, opponent k on 9780 + k |

**To build, at $0**, with Stage 2's and Stage 3's jobs (not built yet: section 11, item 23):

1. `tools/simulate.py` and `tools/compare.py`: a search agent in the app's seat (`search:`
   names, which the bindings already have), and heads-up stacks of 200 big blinds.
2. `engine/crates/py`: `search:` names that take the agent's settings (S's leaf choice, caps and
   prune; V's `fnet` and its F), one thread a search when `--jobs` runs many processes.
3. `search match --against BOT` for the arena's bots and the 4-times blueprint, and a paired
   reading of two such matches on the same deals (V's and S's).
4. `gate.py`: O5 and O6, and the stops before each pilot.
5. The free versions' script and report, and the rehearsals at 20 big blinds.

### Safeguard 4: an independent review before each launch

Stages 2 and 3 each lead to more than $10 of cloud spend ($20 to $49 and $22 to $51, section 6).
So each stage's launch brief, once it holds the free version's results and safeguards 1 to 3, goes to
a fresh session that is given only the plan (this README, `phase9.json` and the brief) and the
code at the commit to be launched: not this session's notes or conclusions. It looks for
quality risks: trade-offs missing from safeguard 1 or costed too low, opponents or bet sizes the
conditions don't meet, systematic risks in V or C_R, and wrong seeds, readings or stops. Each
finding is answered in the brief (changed, or why not) before the launch. The manager starts the
review and checks all four rules before approving a launch.

The order before each launch: the job built and tested; the free version (safeguard 2); the brief
with safeguards 1 to 3 and the free version's results; the review and its answers (safeguard 4); the
manager's check; Kevin's approval.

## Sources

Paraphrased; no code from these projects was read or copied.

- [DS] Moravčík et al. DeepStack: Expert-level artificial intelligence in heads-up no-limit
  poker. Science 356, 2017, and its supplement. https://arxiv.org/abs/1701.01724 (networks of
  7 layers of 500 on 1,000 buckets with a zero-sum layer; 10M turn situations solved with 1,000
  CFR+ iterations over 175 core-years on 6,144 cores; 1M flop situations with the turn network
  at the leaves on 20 GPUs for half a GPU-year; the auxiliary network averaged over all 22,100
  flops; DeepStack's recursive range procedure; Huber loss, Adam, about 350 epochs.)
- [SU] Zarick, Pellegrino, Brown, Banister. Unlocking the Potential of Deep Counterfactual Value
  Networks (Supremus). 2020. https://arxiv.org/abs/2007.10442 (networks at the start of every
  round and a preflop auxiliary one, built river first; 50M river, 20M turn, 5M flop and 10M
  preflop examples, each solved with 4,000 DCFR+ iterations a player; DCFR+; validation Huber
  loss 0.010 on the turn against DeepStack's 0.026; 176 ± 44 mbb/g against Slumbot over 150,000
  hands, where their DeepStack reimplementation lost 63 ± 40.)
- [R] Brown, Bakhtin, Lerer, Gong. Combining Deep Reinforcement Learning and Search for
  Imperfect-Information Games (ReBeL). NeurIPS 2020. https://arxiv.org/abs/2007.13544 (per-combo
  beliefs as input, 6 layers of 1,536 with GeLU and LayerNorm; a random iteration of each solve;
  a value net trained on random beliefs failing in turn endgame hold'em; 90 DGX-1 machines for
  data; 45 ± 5 mbb/g against Slumbot.)
- [M] Brown, Sandholm, Amos. Depth-Limited Solving for Imperfect-Information Games (Modicum).
  NeurIPS 2018. https://arxiv.org/abs/1805.08195
- [SS] Brown, Sandholm. Safe and Nested Subgame Solving for Imperfect-Information Games. NeurIPS
  2017. https://arxiv.org/abs/1705.02955 (the opponent's counterfactual best-response values of
  each hand as what a re-solve must give it.)
- [C] Google Cloud, Spot VM pricing, read 30 Nov 2026 (the page's table lists c4a-highcpu-64 at
  $1.445888 an hour, as `BENCHMARKS.md` has it, and g2-standard-8 with one L4 at $0.510832).
  https://cloud.google.com/spot-vms/pricing
- Our own: `experiments.md` ("Phase 7: the gate run", "the leaf tables' layout and f16", "the
  bundled checks run"), `STATE_OF_THE_ART.md`, `BENCHMARKS.md`, `engine/crates/search/README.md`,
  `engine/crates/subgame/README.md`, `runs/phase7/results/`, `measure/timing.md` here.
