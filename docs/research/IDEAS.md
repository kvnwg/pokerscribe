# Ideas not yet planned: faster, stronger, cheaper

1 Dec 2026. A research scan for Manager Fred, for Kevin's question: what else could make the
bot faster, stronger or cheaper? Docs only: nothing built, launched or spent. B0, the rules,
the gates and every plan are unchanged. Items that touch a gate or a rule are marked **Kevin**.

**What counts as planned** (left out here, or only noted): the Phase 8 gate; Phase 8b (PR 84);
Phase 9 (value networks, Stages 1 to 3); Phase 10 (F0 to F6); Mark 7 (more bet sizes, longer
six-max training, the value network retrained to match; held by Kevin); the variance work on
the `variance-reduction` branch (AIVAT validation, shared randomness, control variates); the
Slumbot match and the GTO Wizard Benchmark; the 28 Nov decisions (a finer blueprint, safe
exploitation); and the open items in `MANAGER.md` (a safe re-solving comparison). Some ideas
below are in the techniques table of `STATE_OF_THE_ART.md` with no phase owning them; they are
marked "listed, not scheduled".

Every idea was checked against the repository at 44c949e (main, 1 Dec 2026) and the open PRs
(82 to 85). Gains are estimates unless a source or a measurement is named; "sure?" says how
much to trust them. 1 mbb/g is 0.1 bb/100.

## In short

**Where the money goes.** Training is cheap here: the heads-up blueprint cost $4.67 (Phase 6)
and six-max reached 4,096M iterations inside the $6.75 calibration. Nearly all the spending
ahead is evaluation, most of it matches with search agents: Phase 9 Stages 1 to 3 about $100,
Phase 8b about $59, Phase 10 about $240 central, Slumbot $35 (cap), GTO Wizard $20. A search
match's cost is mostly turn solves (p95 13.5 s on 4 threads). So the levers on cost are
**faster solves** and **fewer deals per gate**; the cheapest strength tests are on blueprints,
which play 245,000 hands a second.

**Top 5 by gain per dollar** (details in section 1):

| # | Idea | Expected gain | Sure? | Dollars | Work | Claim | Where |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A1 | A release build profile: link-time optimization, one codegen unit, code for the machine's CPU | 0 to 15% faster everywhere | low to medium; measure | $0 | 1 day | none if play is the same bit for bit (golden tests); else speed | every Mark |
| A2 | Group-sequential gates: up to 4 pre-registered looks | 14% fewer deals at the edge a gate is sized for, 46 to 74% when the edge is 2 to 5 times that, 34% with no edge (computed, `runs/ideas/`) | high (standard statistics) | $0 | 2 to 3 days | testing method; **Kevin** (the 2.5 SE wording) | every gate from 8b on |
| A3 | Faster search solves: f32 and SIMD in `subgame`, a DCFR+ or PCFR+ family update, warm starts | turn solves 1.5 to 3 times faster; every search match as much cheaper | medium | $0 build, $5 to $10 check | 1 to 2 weeks, xhigh | speed (no-worse bar) | Marks 2, 4, 5 |
| A4 | Memory-map the strategy file and the leaf tables | Mark 2 and Mark 3 fit Kevin's 8 GB Mac now (today 24 to 40 GB and 5.9 GB) | high for memory; Mac speed unmeasured | $0 | 3 to 5 days | none: same play | Marks 1 to 3 in the app |
| A5 | Purify or threshold Mark 3 (and Mark 2's preflop) | +0 to +3 bb/100 (Libratus's blueprint: +26 mbb/g) | low | under $3 | 2 to 3 days | strength (2.5 SE) | Marks 3 and 2 |

**For Mark 7 (held, not re-proposed):** the 2,048M and 4,096M six-max files already exist (the
calibration trained to 4,096M). So Mark 7's "longer training" needs no training run, only a
gate, which costs under $5. If Mark 3 is to become the 4,096M file, it is cheaper to know before
Phase 8b's first cloud step builds 21.8 GB of leaf tables on the 1,024M file. Section 2.

**For the variance work:** sequential gates (A2), variance reduction for LBR (A6), common random
numbers in 8b's solver seeds (A7), and AIVAT values from the solves (B3). Section 3.

## 1. Ranked ideas

Tier A: cheap and likely to pay. Tier B: medium cost or less sure. Tier C: speculative, or only
if something planned fails. Each gives what it is, its sources, the expected gain, the cost, the
risk, its Mark or Phase, and whether it is a strength claim (rule 1's 2.5 SE bar) or a speed or
memory claim (Kevin's no-worse bar of 29 Nov 2026).

### A1. A release build profile

- **What.** `engine/Cargo.toml` has no `[profile.release]`, so every release build, on the
  cloud machines too (`tools/cloud/vm/startup.sh` runs `cargo build --release`), uses Cargo's
  defaults: no link-time optimization and 16 codegen units. Add `lto = "fat"` and
  `codegen-units = 1`, and build on the machine with `RUSTFLAGS="-C target-cpu=native"` (the
  cloud machine builds the engine itself; the Mac can do the same). Profile-guided
  optimization is a later step.
- **Gain.** Commonly 0 to 15% for CPU-bound Rust. The hot loops here (tree walks, regret
  matching, bucket lookups, hand evaluation) cross crates (`cfr`, `nlhe`, `eval`,
  `abstraction` called from `blueprint` and `search`), which is where whole-program
  optimization helps most. Not measured: `blueprint bench` and `search bench` in ABBA order
  decide. Sure: low to medium.
- **Same play.** Rust never fuses or reorders floating-point operations on its own, so
  training and play should stay bit for bit; `cfr/tests/golden.rs`, the search fingerprints
  and Phase 9's fingerprint tests check it. If anything differs, it becomes a speed claim.
- **Cost.** $0; a bench pair inside the next cloud job (minutes). Builds take longer (a few
  minutes of a $1.54 an hour machine at start; thin LTO is enough for CI).
- **Risk.** Low.
- **Where.** Every Mark; every cloud job.

### A2. Group-sequential gates (**Kevin**)

**Adopted by Kevin on 3 Dec 2026** for case-A gates pre-registered from that day (rule 1 in
`README.md`; the design as built is `runs/sequential/README.md`, which differs from the sketch
below: its optional futility stop, which Kevin also chose on 3 Dec, is at z < 0, not 0.5).

- **What.** A gate today sizes N from a pilot and reads z once, at the end. A group-sequential
  design reads it at 25%, 50%, 75% and 100% of N and stops as soon as z crosses a boundary set
  in advance so that the overall chance of a false pass stays what "z ≥ 2.5 once" gives
  (0.62%). With O'Brien-Fleming boundaries the bars are 5.08, 3.59, 2.93 and 2.54; the largest
  N rises 4% to keep 80% power. An optional futility stop (z below 0.5 at the second or third
  look) ends hopeless runs. Wald 1945; O'Brien and Fleming 1979; Lan and DeMets 1983 (spending
  rules for unequal looks); Jennison and Turnbull 2000.
- **Gain, computed** (`runs/ideas/sequential.py`, output in `sequential.txt`; 400,000
  simulated gates), as a share of the fixed design's deals:

  | True edge, as a multiple of the design edge | Passes | Deals, no futility stop | Deals, futility stop at z < 0.5 |
  | ---: | ---: | ---: | ---: |
  | 0 (no edge) | 0.6% | 104% | 66% |
  | 0.5 | 21% | 102% | 88% |
  | 1 (the design) | 81% | 88% | 86% |
  | 2 | 100% | 54% | 54% |
  | 3 | 100% | 39% | 39% |
  | 5 | 100% | 26% | 26% |

  Phase 8's G1 read z +18.88, about 5.6 times the 3.34 a gate sized for 80% power expects;
  it would have stopped at the first look. Over the gates ahead (8b, Phase 9 Stage 2 and 3, Phase 10's 13 steps, each with a
  repeat), a 20 to 40% saving on judged matches is a fair central guess: roughly $60 to $150
  of the planned spending. Sure: high for the arithmetic, medium for the dollars (it depends
  on the true edges).
- **Cost.** $0; 2 to 3 days: interim reports in the match jobs (deals are already played in
  seed order, so a look is a prefix), the boundary table in each pre-registration, a stop
  rule in the job, and `tools/compare.py` reading the same prefixes.
- **Risk.** Looking without a spending rule inflates false passes; with one it doesn't. The
  final bar becomes 2.54, not 2.5, and the gate's words change, so Kevin decides. Results
  stopped early slightly overstate the edge (report the bias-adjusted estimate beside it).
- **Claim.** A testing method, not strength or speed.
- **Where.** Every gate from Phase 8b on; Phase 9 Stage 2; Phase 10.

### A3. Faster search solves

Three changes to the solver behind every search decision, each measured alone first.

- **(a) f32 and SIMD.** `subgame` keeps regrets, strategy sums, reaches and values in f64
  (`subgame/README.md`: "Single precision and SIMD: everything is `f64`"; `src/cfr.rs`), and
  the search's turn and river solves run on it. f32 halves the memory traffic and doubles the
  SIMD lanes (NEON on the C4A and the M3: 4 f32 against 2 f64); the `[node][combo][action]`
  layout puts 1,326 combos in the inner loops. Guess: 1.3 to 2 times faster on turn solves.
- **(b) The update rule.** Ours is DCFR (1.5, 0, 2). DCFR+ (found by AutoCFR, 2022; used by
  Supremus for its data) converged fastest on large poker games in the PDCFR+ paper (2024).
  PCFR+ (2021), its one-line asymmetric fix SAPCFR+ (2025, tested on heads-up no-limit
  subgames), and the learned or scheduled discounts DDCFR (2024) and HS-PCFR+ (2024) report
  faster convergence than the earlier rules on their benchmarks, poker subgames among them. The papers' gains are largest at tight
  targets; ours are loose (0.5 to 2% of the pot), where DCFR is already good. Guess: 1.2 to 2
  times fewer iterations to our targets.
- **(c) Warm starts.** After an off-tree action the round is solved again from nothing.
  Starting from the earlier solve's regrets, scaled down, or from the blueprint's strategy
  (Brown and Sandholm 2016) saves iterations. Size unknown. No warm start exists in the repo.
- **Gain.** Together, turn solves 1.5 to 3 times faster (turn p95 13.5 s to roughly 5 to 9 s
  on 4 threads). Every search match costs about that much less: Phase 9 Stages 2 and 3, 8b's
  three steps and Phase 10's heads-up matches, roughly $100 to $200 if done before them.
  Phase 9's label solves cost proportionally less too ($0.26 per 1,000 now). Decisions on the
  Mac get faster (section 5). Sure: medium.
- **How to judge cheaply.** Iterations to target on the 40 answer-key spots and Phase 9's
  timing spots, here, at $0. Then the no-worse bar: one paired match with shared randomness
  (the f16 check's design; the two agents play alike nearly everywhere, so the SE is small),
  LBR paired, and a repeat.
- **Cost.** $0 to build, 1 to 2 weeks of engine work at xhigh; about $5 to $10 for the check.
- **Risk.** f32 rounding over 1,000 river iterations (measure exploitability against the f64
  solve; keep f64 for the exploitability check itself). A faster rule can be less stable
  (Farina et al. 2023 on RM+); the exploitability stop stays the judge. Don't change Phase 9
  Stage 1's data solves mid-stage: its labels are registered.
- **Claim.** Speed (no-worse bar).
- **Where.** Mark 2 (heads-up search), Mark 4 (8b uses `subgame` for turn and river), Mark 5
  (Phase 9's data and the networks' searches). Listed, not scheduled: `STATE_OF_THE_ART.md`
  ("Faster solvers"); Phase 9 noted DCFR+ "for later".

### A4. Memory-map the strategy file and the leaf tables

- **What.** Both files are laid out so a decision needs a small slice:
  - the strategy file is one block per decision point with no keys (`blueprint/README.md`,
    "The strategy file"), so a lookup is an offset;
  - a turn start's leaf table is 2.56 MB (200 by 200 buckets, 16 lanes, f32; 1.28 MB in f16),
    and a flop solve reads 13 to 20 of them (Phase 9 plan), about 35 to 50 MB.
  Today both are read whole into memory (Mark 2: 24.2 GB in the bench, 40.3 GB in a match;
  Mark 3's file 5.9 GB). Memory-mapped, the operating system loads only the pages touched and
  drops them under pressure. Two changes: write the leaf file once in the memory layout
  (`[node][bb][sb][lane]`; the file is lane by lane today), optionally in f16; and check a
  file's checksum once when it is installed, not on every load.
- **Gain.** Mark 2, today's strongest heads-up agent (+20.9 bb/100 over Mark 1, which beat B0
  by +16.3), runs on Kevin's 8 GB Mac in about 2 to 3 GB plus a page cache, without waiting for
  Phase 9's V. Mark 3 runs in the app with tens of MB resident, so Phase 10's "P needs a
  smaller file" (section 4.4) may not be needed. In the cloud, processes on one machine share
  one copy (Phase 8's B2 remainder). Play is the same bit for bit. Sure: high for memory.
- **Speed on the Mac.** Not measured. A cold leaf read is 35 to 50 MB from the SSD, tens of
  milliseconds; the solves are the limit. Guess: turn p95 6 to 12 s on the M3's four fast
  cores (13.5 s on 4 Xeon threads here), less with A3. Fine for reviewing hands; slow for live
  play.
- **Cost.** $0; 3 to 5 days. A `search bench` on the Mac (Phase 9's Stage 0 already plans one
  for V) measures it.
- **Risk.** Low. macOS's page cache under memory pressure is the unknown.
- **Claim.** None (same play).
- **Where.** Marks 1 to 3 in the app (Phase 10, 4.4). Rule 4: the app plays offline, or only
  where a platform explicitly authorizes it.

### A5. Purify or threshold the blueprint

- **What.** At play time, drop actions under a threshold (5, 10 or 15%) and renormalize, or
  play only the most likely action (purification). Ganzfried and Sandholm 2012; Libratus's
  post-processing took its blueprint from -8 ± 15 to +18 ± 21 mbb/g against Baby Tartanian8
  ([L], [T] in `STATE_OF_THE_ART.md`). Low-probability actions in rarely reached information
  sets are often sampling noise, and six-max's multiway lines are reached rarely.
- **Where it matters.** Mark 3 plays every six-max decision until Mark 4, and every preflop
  decision after it. Mark 2's preflop is the blueprint's (preflop search is off).
- **Gain.** +0 to +3 bb/100 against other agents and bots. Sure: low. It may lose against
  copies of the unthresholded file, and it raises exploitability by design.
- **Cost.** Under $3: six-max blueprint matches run at 245,000 hands a second, so a million
  deals take under a minute; BR6 on the variants about an hour of a 64-core machine. Heads-up
  with search costs more (after A3).
- **Risk.** The exploiter condition: thresholding usually lets BR6 or LBR win more, which
  rule 1 forbids. Read the held-out tables and B0's tables beside it, as Phase 8's G4 does.
- **Claim.** Strength (2.5 SE, the exploiter condition, fresh seeds).
- **Where.** Marks 3 and 2. Mark 3's check approved by Kevin (1 Dec 2026, under $3) and
  pre-registered, not launched: `runs/phase8/CHECKS.md`, Check 2 (thresholds 5, 10 and 15%
  and purification, one chosen on a selection match, judged on the arena, the held-out
  tables and BR6). Mark 2's preflop is not in it.

### A6. Variance reduction for LBR

- **What.** `lbr/README.md`, item 8: "Not built: the paper's second variance reduction
  (counting the expected result over all the hands the opponent could hold, about 20%
  narrower intervals together with duplicate)" (Lisý and Bowling 2017). AIVAT's corrections
  apply too: the agent under test reports its probabilities and LBR's own play is known.
- **Gain.** 20 to 50% fewer LBR hands for the same SE (1.25 to 2 times cheaper). LBR is a large
  share of every search gate: Phase 7 ran 1.3 hours for 20 runs; Phase 9's strict G2 reading
  needed 4 times the LBR hands (+$23). It also bears on B2. Sure: medium (20% is the paper's).
- **Cost.** $0; days. An identical-agents and agreement check, as the variance work does.
- **Risk.** Low: unbiased by construction.
- **Claim.** Testing method.
- **Where.** Every heads-up search gate; LBR6 in 8b. For the variance work.

### A7. Common random numbers in 8b's multiway solver

- **What.** PR 84 seeds each multiway solve from "its public state, its settings". In a paired
  comparison of two settings (8b's V2, budgets, menus) the two solves then draw independent
  samples, and the paired difference carries both sets of noise. Seeded from the public state
  and the deal only, the two variants share their sampling noise wherever their trees agree.
- **Gain.** A smaller paired SE for every 8b variant comparison; for close variants the
  solver's noise can be most of it. Size unknown. Sure: high that it helps, low on how much.
- **Cost.** $0; an hour in 8b's build. **Risk.** None for judged matches: each agent's play
  still repeats exactly. **Claim.** Testing method. **Where.** Mark 4 (8b).

### B1. A floor on the opponent's range

- **What.** Ranges follow the blueprint's (or the last solve's) probabilities. An opponent off
  that model (B0, Slumbot, LBR, the simulator's bots, limps in six-max) can reach a line where
  its real hand has weight 0; the search then answers a range that can't hold it. Mix 0.5%,
  2% or 5% of the street-start range back in.
- **Gain.** About 0 against our own agents; against off-model opponents unknown, possibly a
  few bb/100. Measure first: 8b will count zero-weight hands in every match; the heads-up
  search can count them on the Slumbot match's hands ($0).
- **Cost.** $0 to build (days); about $10 to $20 to judge against Mark 2 with shared
  randomness, plus LBR.
- **Risk.** Slightly worse against on-model play; LBR checks it. Overlaps Phase 10's opponent
  model (F2), which reshapes ranges from evidence; build the floor as a setting F2 overrides.
- **Claim.** Strength. **Where.** Marks 2 and 4. Listed, not scheduled (`STATE_OF_THE_ART.md`,
  item 7; PR 84, risk 7, "a later option").

### B2. Judge preflop search again, with a check that has the power

- **What.** Phase 7's preflop search (built, off) failed its LBR check at -60.8 ± 39.9 (z
  -1.52) against a bar of z ≤ -2.5: the estimate says LBR wins less, but the check had too
  few hands to show it. A new pre-registration (fresh seeds, N from the measured SE, with A6)
  would decide it. `STATE_OF_THE_ART.md` rates preflop search high against Slumbot and the
  GTO Wizard Benchmark, which bet any size.
- **Gain.** Unknown in bb/100; it matters against opponents with off-menu preflop sizes.
- **Cost.** About $10 to $30 of LBR (less with A6). **Risk.** It fails again; the rules allow
  a new test only as a new pre-registration, never the old seeds again.
- **Claim.** Strength. **Where.** Mark 2; Mark 4's preflop rule (PR 84, item 6) the same way.

### B3. AIVAT values from the solves

- **What.** The arena's AIVAT values a hand with check-down values and minimum-defense
  (`variance-reduction` branch, README). A search agent computes every hand's counterfactual
  value at each root it solves; the leaf tables and the blueprint give values too. The better
  the values, the bigger the cut (Burch et al. 2018).
- **Gain.** Unknown; perhaps 10 to 30% lower SE on search matches beyond today's AIVAT. Sure:
  low. **Cost.** $0; needs its own unbiasedness checks in the variance work's shape.
- **Claim.** Testing method. **Where.** Marks 2, 4, 5. For the variance work.

### B4. Price per unit of work across machines

- **What.** `BENCHMARKS.md` (26 to 27 Nov) lists AWS c8g.16xlarge (Graviton4) Spot at $0.992
  an hour against GCP c4a-highcpu-64 at $1.446, about 31% less, but `tools/cloud` runs only
  GCP. Before any second provider, measure work per dollar: `blueprint bench`, `search bench`
  and a match chunk on c4a and c4d (x86, where a vCPU is a thread, not a core) and any other
  Spot shape GCP prices lower that month, about $2. Spot prices move; read the console at
  each launch.
- **Gain.** 0 to 30% of cloud spending. Most of it ahead is matches, which split across
  machines freely, so the cheapest work per dollar wins. Sure: low.
- **Cost.** The bench $2. A second provider is 1 to 2 weeks of `tools/cloud` work and a new
  account, with keys on Kevin's Mac only. Recommended: the bench now; a provider only if it is
  over 25% cheaper per unit of work after measuring.
- **Risk.** Operations, not results. Hetzner is no help here: monthly dedicated servers, no
  Spot, cloud prices raised in 2026.
- **Claim.** None. **Where.** Every cloud step.

### B5. A small policy network distilled from Mark 2, for the Mac

- **What.** Train a network to copy Mark 2's action probabilities on the states it reaches
  (labels from our own agent, which rule 3 allows) and play it with no search. AlphaHoldem
  (2022) played heads-up at 2.9 ms a decision from a network trained end to end and reported
  beating Slumbot by 111.56 mbb/h (self-reported); distillation is the cheaper route to a
  network.
- **Gain.** A Mac agent at milliseconds a decision, somewhere between Mark 1 and Mark 2 in
  strength. Sure: low.
- **Cost.** Training on CPU, about $5 to $20; 1 to 2 weeks.
- **Risk.** It may not beat Mark 1, which already fits the Mac. Do it only if A4 shows Mark 2
  too slow there.
- **Claim.** Strength (against Mark 1). **Where.** The app (Phase 10).

### C1. Per-flop buckets for 8b's later rounds

Pluribus's search used 500 buckets a round, built per flop; Phase 7 and PR 84 use the
blueprint's global 200. Offline clustering for 1,755 flops: about $10 to $30 and two weeks.
Gain unknown. Mark 4, later; listed in `STATE_OF_THE_ART.md` and PR 84 as "a later step".

### C2. Smaller subgames for multiway search

Knowledge-limited subgame solving (KLUSS, 2021), opponent-limited search (OLSS, 2023: orders
of magnitude faster than common-knowledge subgame solving in medium poker games) and Obscuro
(2025, Fog of War chess). In poker the common-knowledge closure is only the public state, so
the saving would come from limiting the opponents' options (OLSS's idea), the costly part of
8b's three- to six-player rounds. Fit unknown; high work. Only if 8b's multiway budgets fail
its time bound (PR 84, risk 1).

### C3. Search menus chosen by reinforcement learning

RL-CFR (ICML 2024) picks each search's bet sizes with a learned policy: +64 ± 11 mbb/hand over a
fixed-menu ReBeL replication and +84 ± 17 against Slumbot, at the same solve time. Possibly
several bb/100 heads-up, but its baseline isn't ours. Weeks of work and tens of dollars; high
risk. After Phase 9.

### C4. Sampling river cards in turn solves

Pluribus's smaller searches "sample one board per thread"; public chance sampling (Johanson
et al. 2012) is the same idea. Cheaper iterations, more of them. It overlaps Phase 9 Stage 3,
whose river network replaces the river subtrees; only if that fails.

### C5. Suit isomorphism in turn solves

Not done (`subgame/README.md`). Saves work only on boards with fewer than four suits: 0 to 25%
of a solve. Small.

### C6. Bias factor 10 and weakened continuations

Modicum used 10 and weakened continuations that beat the blueprint; we use Pluribus's 5
(`STATE_OF_THE_ART.md`, item 6). Each setting needs new leaf tables (about $3 each, 1.76 hours
on 64 threads). Gain small and unknown.

### C7. Screening close variants by importance sampling

Bowling et al. 2008: one match of agent A scores agent B from the probabilities both report.
Cheap screening of thresholds or factors (A5, C6) before a judged match. Never for a gate:
the variance can blow up when B plays what A rarely does.

### C8. Baselines in blueprint training

VR-MCCFR (Schmid et al. 2019) and its successors (Davis et al. 2020) report an order of
magnitude faster convergence, mostly for outcome sampling. With external sampling and
pruning, as we train, the gain is unclear, and training is already cheap here. Low priority.

## 2. Notes for Mark 7's design (held by Kevin; not re-proposed)

1. **The longer training exists already.** The calibration trained `six-lean-1` to 4,096M
   (`experiments.md`, "The calibration, the result"), and "the 2,048M and 4,096M files stay in
   the bucket". So Mark 7's "train past 1,024M" is a gate, not a run. G2's gains fell about 2.4
   times per 4 times the iterations (+19.88, +8.07, +3.45), so 4,096M among five 1,024M should
   show about +1.4 bb/100; at the plain figure's sd of 360 a deal that needs about 740,000
   deals (N = (3.34 x 360 / 1.4)²), under a minute of matches. With BR6 and the repeat, under
   $5. Training on from the checkpoint to 16,384M is about 8 to 9 hours at 400,000 iterations a
   second, about $13. **Timing:** Phase 8b's first cloud step builds 21.8 GB of leaf tables on
   the 1,024M file; swapping later redoes them (about $3) and 8b's gate (about $30 to $60).
   Which file 8b sits on is Kevin's call; this only says when it is cheapest to know.
   **Status (1 Dec 2026):** Kevin approved this gate as a check (under $5); pre-registered,
   not launched: `runs/phase8/CHECKS.md`, Check 1 (4,096M and 2,048M against 1,024M; 3,000,000
   arena deals for power at +1.4 bb/100, the held-out tables and BR6).
2. **Put new sizes where search doesn't reach.** Heads-up, the search re-solves every postflop
   decision on its own trees; the blueprint's postflop sizes matter only through the ranges
   that reach the flop and the leaf values. Preflop has no search (it is off), so new heads-up
   sizes pay most preflop. Six-max: preflop for every hand (limps by any seat but the small
   blind are off the tree, the known weakness), and the multiway menu (one size a street)
   until Mark 4 searches it.
3. **Keep search menus separate from the blueprint's.** Phase 9's labels are turn solves on
   "exactly the tree `search` builds for a turn today", built from the blueprint's menu. A
   blueprint with new sizes then changes the networks' targets and needs new data ($16 to $48
   of solves at today's speed). With search menus set on their own, a blueprint upgrade leaves
   the value networks alone unless the search menus change too, and "the value network
   retrained to match" may shrink to a check.
4. **Memory for bigger six-max menus.** `six-rich` and `six-wide` need B10 (regrets only after
   the flop, snapshot averages; 72 and 178 GB). On top of it, 16-bit regrets with a scale per
   information set would halve that: about 36 and 89 GB, so even `six-wide` fits the 128 GB
   c4a-highcpu-64 ($1.45 an hour) instead of a 256 GB machine. Not published at this scale
   that we found (Pluribus used 4 bytes); judge it on the no-worse bar on the heads-up game
   first.
5. **Sampling with many sizes.** External sampling explores every action of the traverser, so
   its cost grows with the menu. Pruning already skips most low-regret actions in 95% of
   iterations; average-strategy sampling (Gibson et al. 2012) was built for games with many
   bet sizes. Measure both with `blueprint bench` on `six-rich` before training. Gain unknown.
6. **Pick the sizes from evidence**: Libratus's gap scoring and Pluribus's loop of train, look,
   prune, add (`STATE_OF_THE_ART.md`, item 5 and "Picking the menu"); RL-CFR (C3) for search
   menus.
7. **The value-network retrain gets cheaper** with A3's solver (labels cost what solves cost),
   and at scale Supremus's route (each network's labels from depth-limited solves with the
   network below at the leaves) is far cheaper than exact turn solves.
8. **Judge Mark 7 under search** (Marks 2 and 4), not as a blueprint alone; search already
   covers the postflop at full detail. The same holds for the 28 Nov "finer blueprint" (500 to
   1,000 buckets): under search, buckets matter mainly through the leaf tables, which Phase 9's
   V replaces, so it is worth more if V fails and less if V passes. Order it after Phase 9
   Stage 2.

## 3. Notes for the variance work (Phase 1 - 2)

The branch covers AIVAT's validation, shared randomness and cross-fitted control variates, and
already found that Phase 8's AIVAT failure was chance. What it may miss:

- **Sequential gates** (A2): the biggest saving on deals that doesn't come from per-hand
  variance. Needs Kevin.
- **LBR** (A6): `lbr` has duplicate deals but not the paper's all-hands averaging or AIVAT.
  LBR is often the most expensive condition of a search gate.
- **Common random numbers in 8b's solver** (A7): the solver's own sampling noise is a new
  source of variance in Mark 4's paired comparisons, beyond the deal's and the agents'.
- **Values from the solves** (B3) for AIVAT on search agents, which the branch says need their
  own checks anyway.
- **Screening by importance sampling** (C7), for choosing what to judge, never for judging.

## 4. Cloud cost

- **Spot.** Already used (c4a-highcpu-64 at about $1.45 an hour, $1.48 to $1.54 with disk and
  address). Google changes Spot prices up to monthly; the console at launch is the figure.
- **Arm or x86.** On C4A a vCPU is a whole core; on C4D it is a thread. `BENCHMARKS.md` has AWS
  Graviton4 Spot cheapest per hour. Price per unit of work is what matters (B4).
- **Huge pages.** Measured on the C4A in the calibration: 1.000 and 1.002 times as fast, not
  kept. The open item "huge pages for six-max" in `MANAGER.md` can close unless runs move to
  x86 (4 to 14.5% there).
- **Memory layout.** `six-lean` peaked at 32.6 GB in training against the model's 70, so the
  128 GB machine has room. Layout matters again only for Mark 7's menus (section 2, note 4).
- **f16 and smaller tables.** f16 leaf tables are built and off, their cloud check registered
  and not run; they halve Mark 2's 22 GB (and A4's file on the Mac). Strategy files are 16-bit
  already; Phase 10 plans 8-bit for the Mac. Regrets: section 2, note 4.
- **Sampling.** External sampling with pruning, as Pluribus. C8 and section 2, note 5.
- **The real lever** is evaluation: A2, A3, A6, A7.

## 5. Kevin's 8 GB M3 Mac

| Agent | Memory today | With A4 (memory-mapped) | Decision time |
| --- | --- | --- | --- |
| B0 | fits | fits | fast |
| Mark 1, heads-up blueprint | 0.5 GB, fits | fits | fast |
| Mark 2, heads-up search | 24 to 40 GB, no | about 2 to 3 GB plus page cache | unmeasured; guess turn p95 6 to 12 s, about half with A3 |
| Mark 3, six-max blueprint | 5.9 GB, no (beside the app) | tens of MB resident | fast |
| Mark 4, six-max search | about 29 GB and many cores, no (PR 84, 2.5) | the tables map; multiway solves too slow for live play | review only |
| Mark 5, value networks (Phase 9) | about 2 to 3 GB, planned to fit | | Phase 9's Mac bench |

- Use the four fast cores; the four efficiency cores add little to a solve.
- The order that gets the most strength onto the Mac soonest: A4 (Mark 2 and 3 fit), A3
  (faster decisions), then Phase 9's V, then B5 only if decisions are still too slow.
- Rule 4 holds: the app plays offline, or only where a platform explicitly authorizes it.

## 6. The literature, and what we take from it

| Work | Year | What | Here |
| --- | --- | --- | --- |
| DeepStack | 2017 | Continual re-solving, value networks | Phase 9 |
| Libratus | 2017 | Nested safe solving, self-improvement, post-processing | Safe re-solving open; self-improvement in Mark 7; post-processing A5 |
| Modicum | 2018 | Depth-limited search, continuation strategies | Mark 2; C6 |
| Pluribus | 2019 | Six-max blueprint and search | Marks 3 and 4; C1, C4 |
| Supremus | 2020 | DeepStack's method fixed, DCFR+, value networks every round | Phase 9; A3(b) |
| ReBeL | 2020 | Self-play over public belief states | Shelved (Slumbot +45 mbb/g, below Supremus) |
| Student of Games (first as Player of Games, PoG) | 2021, 2023 | Growing-tree CFR with learned values | Shelved (Slumbot +7) |
| Deep CFR, DREAM, ESCHER | 2019, 2020, 2023 | Networks in place of tables, model-free | Shelved: no top heads-up result |
| Deep (Predictive) Discounted CFR | 2026 (AAAI) | DCFR+ and PDCFR+ in model-free neural CFR | Not recommended, same reason |
| CFR+, Linear and Discounted CFR | 2014, 2019 | Faster full-width solving | Built |
| AutoCFR (DCFR+), PCFR+, DDCFR, HS-PCFR+, PDCFR+, SAPCFR+ | 2021 to 2025 | Faster update rules and schedules | A3(b) |
| RM+ (in)stability | 2023 | When predictive rules oscillate | A3's risk |
| Warm starting | 2016 | Start a solve from a strategy | A3(c) |
| Average-strategy sampling; public chance sampling | 2012 | MCCFR sampling for many actions; vectors over hands | Mark 7 note 5; C4 |
| VR-MCCFR, low-variance baselines | 2019, 2020 | Baselines in sampled CFR | C8 |
| Potential-aware buckets with EMD; imperfect recall; pseudo-harmonic translation | 2013, 2014 | Abstraction and action mapping | Built (`abstraction`, `abstract_game`) |
| Purification and thresholding | 2012 | Drop rare actions | A5 |
| KLUSS, OLSS, Obscuro | 2021, 2023, 2025 | Smaller subgames without common knowledge | C2 |
| RL-CFR | 2024 | Learned search menus | C3 |
| AlphaHoldem | 2022 | End-to-end RL, 2.9 ms a decision | B5 (distillation instead) |
| GPU-accelerated CFR | 2024 | CFR as matrix operations on a GPU, 100x and more over OpenSpiel on big games | Not now: our solves are small and fast on CPUs; GPUs belong to Phase 9's Stage 4 |
| Real-time parallel CFR | 2026 | CPU and GPU pipeline, 3.3 to 3.4 times one thread | Not now: our search already uses threads |
| AIVAT; LBR; off-policy evaluation | 2018, 2017, 2008 | Luck adjustment; exploiter; importance sampling | Built (AIVAT, LBR); A6, B3, C7 |
| Group-sequential designs | 1945 to 2000 | Stopping early with the error rate kept | A2 |

**Cheaper six-max, 2024 to 2026.** We found no peer-reviewed work. One self-reported project
(NexusGTO, 2026; not peer reviewed; its code not read, as our rule on outside solvers says)
trained an 8.05B-iteration six-max blueprint in about 26,500 core-hours and reports its search
at +5.73 bb/100 over five copies of its blueprint (95% interval 2.74 to 8.72, 14,250 deals).
That fits PR 84's guess of +3 to +10 and its gate's 5 bb/100 design edge. Our six-max blueprint
reached 1,024M in under an hour on 64 cores (about 64 core-hours; 4,096M in 3.2 hours, about 205),
against Pluribus's 12,400 core-hours: the blueprint is already cheap, so six-max's remaining
cost is in search and evaluation.

**Abstraction.** Imperfect recall (buckets per street, not remembered), potential-aware
buckets with earth mover's distance (OCHS on the river) and randomized pseudo-harmonic
translation are all built. What is left is per-flop search buckets (C1), a finer blueprint
(decided 28 Nov; see section 2, note 8) and preflop search for off-tree raises (B2).

## Sources

- Brown, Sandholm. Superhuman AI for heads-up no-limit poker: Libratus. Science 2018; and
  Brown's thesis, CMU-CS-20-132, 2020. Cited as [L] and [T] in `STATE_OF_THE_ART.md`.
- Brown, Sandholm. Superhuman AI for multiplayer poker (Pluribus). Science 2019, and its
  supplement.
- Brown, Sandholm, Amos. Depth-Limited Solving for Imperfect-Information Games (Modicum).
  NeurIPS 2018. https://arxiv.org/abs/1805.08195
- Brown, Sandholm. Strategy-Based Warm Starting for Regret Minimization in Games. AAAI 2016.
- Ganzfried, Sandholm. Strategy Purification and Thresholding. AAMAS 2012.
- Zarick et al. Unlocking the Potential of Deep Counterfactual Value Networks (Supremus). 2020.
  https://arxiv.org/abs/2007.10442
- Xu et al. AutoCFR: Learning to Design Counterfactual Regret Minimization Algorithms (DCFR+).
  AAAI 2022.
- Farina, Kroer, Sandholm. Faster Game Solving via Predictive Blackwell Approachability
  (PCFR+). AAAI 2021. https://arxiv.org/abs/2007.14358
- Farina, Grand-Clément, Kroer, Lee, Luo. Regret Matching+: (In)Stability and Fast Convergence
  in Games. NeurIPS 2023.
- Xu et al. Dynamic Discounted Counterfactual Regret Minimization. ICLR 2024.
- Zhang, McAleer, Sandholm. Faster Game Solving via Hyperparameter Schedules. 2024.
  https://arxiv.org/abs/2404.09097
- Xu et al. Minimizing Weighted Counterfactual Regret with Optimistic Online Mirror Descent
  (PDCFR+). IJCAI 2024. https://arxiv.org/abs/2404.13891
- Meng, Yang, Zhang, Ge, Gao. Asynchronous Predictive Counterfactual Regret Minimization+
  (APCFR+, SAPCFR+). 2025. https://arxiv.org/abs/2503.12770
- Xu et al. Deep (Predictive) Discounted Counterfactual Regret Minimization. AAAI 2026.
  https://arxiv.org/abs/2511.08174
- Gibson, Burch, Lanctot, Szafron. Efficient Monte Carlo Counterfactual Regret Minimization in
  Games with Many Player Actions. NeurIPS 2012.
- Johanson, Bard, Lanctot, Gibson, Bowling. Efficient Nash Equilibrium Approximation through
  Monte Carlo Counterfactual Regret Minimization. AAMAS 2012.
- Schmid et al. Variance Reduction in Monte Carlo CFR Using Baselines (VR-MCCFR). AAAI 2019.
  https://arxiv.org/abs/1809.03057
- Davis, Schmid, Bowling. Low-Variance and Zero-Variance Baselines for Extensive-Form Games.
  ICML 2020. https://arxiv.org/abs/1907.09633
- Zhang, Sandholm. Subgame Solving without Common Knowledge (KLUSS). NeurIPS 2021.
- Liu, Fu, Fu, Wei. Opponent-Limited Online Search for Imperfect Information Games. ICML 2023.
  https://proceedings.mlr.press/v202/liu23k.html
- Zhang, Sandholm. Obscuro: search without common knowledge, Fog of War chess. 2025.
- Li, Fang, Huang. RL-CFR: Improving Action Abstraction for Imperfect Information Extensive-Form
  Games with Reinforcement Learning. ICML 2024. https://arxiv.org/abs/2403.04344
- Zhao et al. AlphaHoldem. AAAI 2022.
  https://ojs.aaai.org/index.php/AAAI/article/view/20394
- Kim. GPU-Accelerated Counterfactual Regret Minimization. 2024.
  https://arxiv.org/abs/2408.14778
- Li, Huang. Real-Time Parallel Counterfactual Regret Minimization. 2026.
  https://arxiv.org/abs/2605.19928
- Burch, Schmid, Moravčík, Morrill, Bowling. AIVAT. AAAI 2018. https://arxiv.org/abs/1612.06915
- Lisý, Bowling. Equilibrium Approximation Quality of Current No-Limit Poker Bots (LBR). 2017.
  https://arxiv.org/abs/1612.07547
- Bowling, Johanson, Burch, Szafron. Strategy Evaluation in Extensive Games with Importance
  Sampling. ICML 2008.
- Wald. Sequential Tests of Statistical Hypotheses. 1945. O'Brien, Fleming. A Multiple Testing
  Procedure for Clinical Trials. Biometrics 1979. Lan, DeMets. Discrete Sequential Boundaries
  for Clinical Trials. Biometrika 1983. Jennison, Turnbull. Group Sequential Methods with
  Applications to Clinical Trials. 2000.
- NexusGTO (self-reported, 2026). https://nexusgto.com/
- Hetzner's price adjustment (2026). https://docs.hetzner.com/general/infrastructure-and-availability/price-adjustment/
- This repository: `STATE_OF_THE_ART.md`, `BENCHMARKS.md`, `experiments.md`, the Phase 8, 9 and
  10 plans, PR 84 (`runs/phase8b/README.md` on its branch), the `variance-reduction` branch,
  and the crate READMEs named above.
