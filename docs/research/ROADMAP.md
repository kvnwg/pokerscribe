# Roadmap from 2 Dec 2026: the strongest six-max engine per dollar (approved by Kevin, 2 Dec 2026)

> **Since 23 Dec 2026 the plan in force is the engineering audit's**: `runs/audit_2026_12_23/REPORT.md`,
> section E, step by step in its `APPENDIX.md`, section 13, as changed by its `OUTSIDE_REVIEW.md`
> (approved by Kevin, 23 Dec 2026). The new exam replaces S1b's gate once it has passed its own trial.
> This file stays the record of the definitions, conditions and decisions it uses.

Written by a worker session (Roadmap - 1) for Manager Fred from Kevin's decisions and addendum of
2 Dec 2026. Docs only: nothing was built, launched or spent. **Every threshold, sample size, seed,
tolerance, cap and stopping rule below is a proposal, for Kevin's approval**, unless it is marked
as Kevin's decision. No strategy experiment starts until Kevin approves the gates (his
clarification 3). B0, rule 3 and rule 4 are unchanged. `README.md`, `CLAUDE.md`, `KNOWLEDGE.md`
and `MANAGER.md` are not edited here: Fred updates them after approval (section 11 lists what
would change). Section 15 answers the independent review (safeguard 4, PR #120), finding by
finding.

**Priority (Kevin, 3 Dec 2026).** PokerScribe's primary development focus is the poker strategy
engine: six-max strength, MCCFR training, blueprint optimization, depth-limited search,
exploitability reduction, decision latency, memory efficiency, opponent benchmarking and
game-state validation, toward and beyond Pluribus-level under our benchmark methodology (this
roadmap). Camera, OCR and image-recognition development is **suspended**; the existing
OCR/recognition code is preserved as a legacy reference and kept decoupled from the engine (the
capture track and its paused milestones live in `CAPTURE_REQUIREMENTS.md`, which retains all code,
test results, findings and operating safeguards; nothing is deleted). The engine is independently
functional and testable on structured game-state fixtures and controlled simulations, with no
dependency on the capture/recognition layer (confirmed 3 Dec 2026: `app/poker`, `app/solver` and
`engine/` import nothing from vision/OCR/capture/recognition; enforced by the import-direction
test, `app/tests/test_camera.py`).

Labels used throughout:

- **Established**: a published result or a measurement in this repository, with its source.
- **Hypothesis**: our expectation, to be tested. Never quoted as a result.
- **Opinion**: a probability or judgment someone gave in discussion. Not evidence.
- **Proposed**: a number or rule waiting for Kevin.

## 0. The plan on one page

**What we want.** The strongest six-player No-Limit Hold'em engine we can build for offline
simulation and authorized benchmarks, measured as strength per dollar. Reaching the level of a
Pluribus-method agent built at the same scale is the minimum; going past it is the stretch goal.
Strength against people stays unverified unless Kevin names an authorized environment for a
human test (rule 4).

**Where we are (established, this repository).**

- Heads-up is strong: the 200bb blueprint (Mark 1) beat B0 by +16.3 ± 4.1 bb/100, and search on
  it (Mark 2) beat the blueprint by +20.9 ± 3.9 (AIVAT), repeated. The Slumbot match is running.
- Six-max is not: the `six-lean` blueprint (1,024M iterations, Mark 3) is slightly ahead of B0
  head to head (+2.5 ± 3.2 and +8.4 ± 3.2 bb/100, among five B0), but at the four held-out bot
  tables it wins 38 to 40 bb/100 less than B0 (z about -16). No bug was found. On a 6M-iteration
  stand-in file, about a quarter of the loss came from reading the bots' raises as all in (the
  menu has one open size); the rest came from the strategy against bots that B0's rules exploit.
  The share for Mark 3 itself is not measured (approximate, Kevin's addendum).
- Six-max multiway search (Phase 8b) is partly built: the multiway solver is merged; the depth
  rule, continuations, re-solving and two-player leaf tables are open PRs; the agent and its seats
  are not built (the build list, 4.2). A three-way turn searched to the end of the hand does not
  converge in seconds (36% of the pot from equilibrium after 16.8M iterations);
  rivers do (2% of the pot in about 6M iterations). Cut at the river's card (depth-limited, as
  Pluribus did), a three-way turn gets to about 2% to 4% of the pot in 30 s on 28 cores, though
  only within the cut-down game and with a small stand-in blueprint (Fred's report of a new $0
  measurement; section 4.5 has the caveats).

**What we do next, in order** (the order adopted from a second outside review, 2 Dec).

1. **S0-min: only the measurement the first paid run needs. $0, about 3 weeks.** In order:
   hidden-card and legal-action tests on every agent path; the fixed baseline, held-out opponents,
   duplicate deals and standard errors (mostly built already); a basic six-max LBR; a small bank
   of known mistakes run as regression tests; a minimal EV-loss analysis of where the bet menu
   loses; a strength-versus-cost leaderboard as a CSV; and G4's loss split checked on Mark 3's own
   file before any training money is placed. Also: the sealed final opponent set defined now and
   left unused, and a miniature training smoke test before the first paid run. Kevin's guidance:
   measurement should enable progress, not become the project itself.
2. **S1a: repair the lean blueprint, the baseline. $0.** Better handling of raises off the menu,
   an off-tree rule and purification, played on Mark 3 without retraining (R0, the baseline);
   limps in the tree and Pluribus's memory layout built and checked at lab scale. R0 is measured
   on every board, with early stack-depth and rake checks (report only).
3. **S1b.0: cheap controlled comparisons. About $0.** Four candidates against R0, each measured
   as cheaply as it honestly can be: (a) repaired lean retrained with limps, (b) repaired lean
   plus search (the multiway solver exists; the agent around it is a build step), (c) repaired plus more bet sizes, (d) repaired plus better
   card abstraction.
4. **S1b: the first paid run, on the winner**: the candidate with the best expected gain per
   dollar, gated against B0, the held-out tables and a six-max exploiter. Its cap goes to Kevin.
5. **Statistical efficiency (S0-later)**: the six-max AIVAT repair, a learned exploiter, the full
   EV-loss tools, the six leaderboards in full, out-of-distribution sets.
6. **Scaling the winners**: search on the best blueprint (Phase 8b's multiway solver carries
   over; a keep-or-revert check is tried first on small games), then the other candidates and
   further doublings, each while its gain per dollar clears the bar.
7. **Neural research in parallel at about $0 throughout**, on a ladder of games from Kuhn poker to
   a simplified six-max. No money goes to neural work until an approach clears the simplified
   six-max rung (N3) and Kevin approves.
8. **Later**, each only if the step before it gains: search with learned parts, expert
   iteration, opponent adaptation, final validation on sealed opponents, then deployment (8 GB
   Mac, short time limits) as its own track.

**How a new version is promoted (Kevin's standard, numbers proposed).** Its gain is
statistically credible (2.5 SE in paired simulation, repeated on fresh seeds) and its robustness
is not materially worse: for every exploiter in a diverse set, the paired rise in what the
exploiter wins against it, compared with the incumbent, has its upper 97.5% bound under a
tolerance fixed in advance, after a pilot has measured what each tolerance costs (Kevin's example
was +20 bb/100; not adopted until the pilot). Efficiency-only changes keep the no-worse bar. Of six leaderboards, two are gated: equilibrium strength (the 2.5
SE gain) and robustness (the exploiter condition). Exploitative strength, generalization,
efficiency and consistency are reported, and a win on one board never hides a loss on a gated
one. Every component must earn its place: the full combination has to beat each version with one
component left out. A paid run also needs an expected gain per dollar above a bar fixed in
advance (proposed: 1 bb/100 per $40); statistical significance alone never pays for another run.

**Money.** Kevin raised the approved limit to $2,000 on 10 Dec 2026 (each paid run's cap still
goes to him, with the four safeguards); below, "the $100" is the first limit as written on 2 Dec.
$100 was approved as the first limit; about $1,000 is the planning envelope (up to
$3,000 if evidence justifies it; not an authorization). The $100 counts new spending from 2 Dec
(Fred's decision under Kevin's guidance): Phase 9 Stage 1 and the Slumbot match, approved
earlier, don't count; the variance run ($3) does. S0-min costs $0. The variance run, S1a, the
cheap comparisons, the first paid run and S0-later's paid parts come to about $120 central ($50
to $270, section 12, with a running total), planning the first paid run at the wider-menu figure:
**over the $100 at the central estimate**, since the review corrected S1b's training cost
(section 15, finding 10). The calibration measures the real cost before the full run; the full
run's cap is set to keep the total inside the $100 (a smaller widening, or candidate (a)), or the
overrun goes to Kevin first. If search (b) wins the comparisons, its gate fits the $100 only if it
is sized for 10 bb/100 (4.3). Search at scale (about $180 central, about $120 if AIVAT passes) and
everything after it fall in the envelope.

**What Kevin is asked to approve** (full list in section 13): the gates table (section 3), the
PIR-1 spec (section 6), the trade-offs over the line (section 7), the S0-later and S1 caps, the
cheap comparisons and how they pick the first paid run, the gain-per-dollar bar, the
leave-one-out rule, the exploiter tolerance once its pilot has run, whether the held-out tables
stay gated after S1b and how the development tables rotate, and the open questions in section 11.

## 1. Ground rules this plan works under

Kevin's decisions of 2 Dec 2026 (relayed by Fred) are the frame. In short:

1. **Objective**: strategic strength per dollar; Pluribus is a strength benchmark, not an
   architecture to copy.
2. **Success needs evidence, not resemblance**: beat a Pluribus-method agent built from our own
   engine at matched scale (PIR, section 6); hold up against independently built opponents and
   several diverse exploiters; stay consistent on unseen strategies and table mixes; and do well
   on the heads-up benchmarks (Slumbot, GTO Wizard) with the parts shared with six-max.
   Exploiter results are evidence, never proof of unexploitability.
3. **Main path**: the improved tabular blueprint plus search. Neural work earns money only
   through evidence.
4. **Money**: $100 first limit; every paid run needs Kevin's cap and the four quality safeguards.
5. **Compute for research**: the 10 s per decision limit no longer constrains strategy research.
   Standard benchmark: 30 s on 28 cores (Pluribus's search machine), not an absolute limit.
   Strength against compute at 1, 5, 10, 30, 60 and 120 s where practical. Deployment limits
   come later, as their own track. Decision speed is reported for every major engine version,
   never a gate (Kevin, 3 Dec 2026; 2.12).
6. **Iterative framework, permanent** (section 2.8).
7. **Existing work**: Phase 9 Stage 1 and the Slumbot match finish; heads-up benchmarking goes on
   where it validates shared parts; heads-up-only features pause (section 10).
8. **PART 3 additions** (Kevin, 2 Dec, $0): six leaderboards, two of them gated (2.7);
   integration testing by leave-one-out (2.9); a minimum gain per dollar for paid runs, and
   spending stops where a scaling curve falls below it (2.10); a neural architecture comparison
   at N1 and N3, a training-data quality gate, and checkpoint and resume for neural jobs (5.0);
   each promotion candidate reported once under rake K1; uneven stacks later; effort between
   tracks shifts with evidence, and cash moves to neural work only after an arm clears N3.
9. **S0's scope** (Kevin's guidance from an outside review, 2 Dec): S0-min before the first paid
   run, each part in its simplest useful form; S0-later after it or beside it at $0 (4.0).
10. **Fred's decisions** (2 Dec, under Kevin's guidance): the $100 limit counts new spending from
    2 Dec (Phase 9 Stage 1 and the Slumbot match don't count; the variance run does); the
    variance run goes ahead after Phase 9 Stage 1; the Phase 8 checks are held until this
    roadmap places them (section 10).

Kevin's clarifications that bind every section:

- **Gates before experiments.** The numerical gates and PIR's spec are approved before any
  strategy experiment. Allowed before that: strategy-neutral measurement infrastructure
  (logging, EV-loss tools, exploiters, the AIVAT repair, the leaderboard, opponent sets, leak
  tests, rule checks) and engineering fixes that are bit for bit, exactly testable, or pass the
  existing no-worse bar. Limps, off-tree handling and range floors change strategy, so they wait.
- **Li and Huang's theorem is not a guarantee for our search** (S0.4, in section 4.0). We never
  call our search "safe".
- **Neural stopping rules**: small-game inefficiency never eliminates an algorithm; a stop is an
  implementation failure by default (section 5.0).
- **Recorded human or Pluribus actions are observations, never labels** (rule 3). Behavior
  cloning of humans as training is ruled out.
- **Outside solvers and code** (AGPL solvers, any paper's code) run only as black boxes, never
  copied. Rule 4 stands unchanged: everything here runs offline, against our own agents and
  bots, or on the Slumbot API and the GTO Wizard Benchmark under their terms.

## 2. Measurement standards shared by every gate (proposed)

### 2.1 Units and statistics

- **bb/100**: big blinds won per 100 hands. 1 mbb/g = 0.1 bb/100.
- **Paired**: both agents meet the same deals and, where possible, the same random draws
  (duplicate deals with seat rotation; shared randomness), and the figure is the difference deal
  by deal.
- **Pass**: z = estimate / SE at least 2.5 (one-sided false-pass chance 0.62%), read once; or,
  with sequential looks (below), the bar of the look where it stops.
- **Smallest detectable effect (MDE)**, reported with every result: the edge a test of that size
  passes with 80% chance, 3.34 x SE (2.5 + 0.84). Also reported: 2.5 x SE, the edge it passes half
  the time.
- **Sizing**: N = (3.34 x sd / d)^2 for an edge d, sd from a pilot never pooled into the result.
- **Deciding figure**: AIVAT, within the configurations its validation covered (Kevin, 2 Dec
  2026, section S0.1, "AIVAT approved"); the plain duplicate figure everywhere else. The plain
  figure is always reported beside AIVAT. Large effects (the 38 to 40 bb/100 loss to B0) are
  judged on the plain figure (Kevin).
- **Repeat**: every judged condition again on fresh seeds, read alone by the same rule. In a
  comparison of training configurations (case B, 2.11, proposed) the repeat is the training
  replication itself, plus a re-read of every run on fresh deals.
- **No second tries**: a result that misses is not run again with more hands or other seeds; a
  new test is a new pre-registration in `experiments.md`.
- **Sequential looks** (A2, adopted by Kevin 3 Dec 2026; rule 1, `runs/sequential/README.md`):
  a case-A gate pre-registered on or after 3 Dec 2026 may read each condition judged at
  z ≥ 2.5 (the no-worse bar's (x + 2.0) / SE too) at up to four looks fixed in advance. Its
  largest N is 1.02 times the N of the sizing rule above, in whole chunks, and the bars come
  from `tools/sequential.py` (5.35, 3.70, 2.96, 2.53 at equal looks); its pre-registration
  carries the look table, and an early stop reports the bias-adjusted edge beside the edge
  read. It may take the futility stop (Kevin, 3 Dec 2026): fail if z < 0 at looks 2 and 3,
  non-binding, about 0.1 point of chance at the sized edge, and 0.74 of the fixed N in
  expectation with no edge instead of 1.02. The exploiter condition (2.2), conditions that pass by not losing, and BR6 are read
  once. Gates pre-registered before 3 Dec 2026 and every completed result stand as read. In
  case B (2.11) each run is read on a fixed number of deals and only the looks over runs stop
  early (`EVALUATION.md`, section 6); the two are never combined unless a simulation calibrates
  their joint error rate first.
- **Several gated conditions**: a candidate must pass every gated condition and every repeat.
  Each MDE is what one condition sees 80% of the time; a candidate whose true edge equals every
  MDE would pass four independent conditions and their repeats only about 17% of the time
  (0.8^8). Real edges larger than the MDEs pass far more often. The exploiter conditions share
  one family-wise false-fail rate instead (2.2).
- **Tables pooled**: each table is dealt its own decks (the table joins the hand seed in
  `tools/compare.py`; `--shared-cards` replays past runs). **Correction, 23 Dec 2026:** until that
  day this was not done: every table of a run on one seed played the same cards. Where decks are shared, the pooled SE takes
  the deck across tables as the unit: G4's tables shared their decks, so its pooled SE was about
  31% too small (its verdict stands, section 15, finding 1).

### 2.2 The exploiter condition (Kevin's promotion standard, numbers proposed)

For each exploiter e in the diverse set D (S0.2, section 4.0), with the incumbent I and the
candidate C on the same seeds:

- Δe = (what e wins against C) - (what e wins against I), in bb/100, paired hand by hand where the
  exploiter's play allows, else unpaired.
- **Passes when Δe + 1.96 x SE(Δe) < Te** for every e in D (the upper 97.5% bound under the
  tolerance).
- **Te is not adopted until a pilot has run** (the second outside review, adopted 2 Dec). Kevin's
  example of +20 bb/100 is a starting point, not a decision.
- **The pilot** (S0-min, item 3, $0 on lab files and on Mark 3 memory-mapped): each exploiter
  plays the incumbent twice on separate pilot seeds (an A/A test), giving the per-hand sd of
  Δe, paired and unpaired, SE(Δe) at the planned hand count, the exploiter's hands a second, and
  its cost (LBR6-wide-T stands in for LBR6-wide-H, which is never run before a gate, 2.6). A
  candidate exactly as robust as I fails one condition with chance about P(Z > Te / SE(Δe) -
  1.96). **One family-wise false-fail rate** (proposed 20%) covers every exploiter condition and
  its repeat together, and each Te is derived from it: with k conditions, each may fail an
  equally robust candidate with chance 1 - 0.8^(1/k), so with four (LBR6 and LBR6-wide-H, each
  repeated) Te ≥ 3.6 x SE(Δe), and with six (ABR6 added) about 3.8 x SE(Δe). Results by players
  in the pot are reported, not judged one by one.
- **What goes to Kevin**: the pilot's numbers for each exploiter (sd, SE(Δe) at two or three hand
  counts, the hours and dollars of each) and a proposed Te with its false-fail rate. He fixes Te
  before any judged hand, and chooses the anchor: R0 (the repaired baseline, which shares the
  candidate's play-time fixes) or a fixed ceiling on what LBR6-wide-H may win (question 32). Mark
  3 would be a weak anchor: it calls every bet off its tree (G4), so LBR6-wide likely wins a lot
  against it with a large sd, and a Te built on that passes almost anything.
- **Hands needed** (an illustration from heads-up, where the SE of LBR's paired difference
  between two agents was about 34 bb/100 per 10,000 hands, `runs/phase9/README.md`): SE(Δe) of
  7.1 bb/100 needs about 230,000 hands a side, paired; unpaired needs more, by a factor not
  measured. Six-max LBR6's sd and speed are not measured; the pilot measures both, and every
  exploiter cost line in this plan is a placeholder until then.
- **BR6** (a best response inside one abstract game) is reported, never judged across agents
  with different menus: its values live in each agent's own abstract game.
- Exploitability need not fall with every improvement (Kevin).
- **Sizes from 22 Dec 2026 (Kevin)**, for every formal promotion test launched from then on: fcpa6
  100,000 deals (was 20,000), wide-T 22,000 (was 6,000), strength 150,000 hands a table (was
  120,000). Every Te and every other bar is unchanged, and no earlier reading is read again.
  `CLAUDE.md`, ground rules; `runs/s1b/limp_review/lbr6_power/`.

### 2.3 Screening many ideas, and false discoveries

- **Screens** are cheap, small tests that decide which ideas get a full gate. They never promote.
- **False-discovery control** (proposed): each batch of screens is read with the
  Benjamini-Hochberg rule at q = 0.10 on one-sided p values; only survivors go to a gate. Every
  screened idea is logged, failures included, in `experiments.md`.
- **No winner's curse in reports**: a promoted gain is quoted from its gate run, never from the
  screen that picked it.
- **Importance-sampling screens** (C7 of `IDEAS.md`) may rank close variants from one match;
  never used in a gate.

### 2.4 Seeds

Proposed: every seed of this roadmap from **1,300,001 to 1,399,999**, a block of 1,000 per
milestone (S0 1,300,001 on, S1a 1,301,001, S1b 1,302,001, search 1,303,001, N0 to N3 1,304,001
to 1,307,999, later steps 1,310,001 on). Checked 2 Dec 2026: numbers in this block appear in the
repository only as data values in two result files (`runs/phase10/f2/m2a.json`,
`runs/benchmarks_2026-11-26/gtowizard_leaderboard.json`), never as a seed. Each
pre-registration lists its seeds and checks them again. Training seed 1, as before. Chunked
runs take one seed a chunk: blueprint arenas in chunks of 50,000 deals, B0 arenas of 10,000 (as
G4) and searcher arenas of 2,000 (as 8b), so a run and its repeat fit a sub-block of 100 seeds.

### 2.5 How costs are estimated

- **Machine**: c4a-highcpu-64 Spot (64 cores, 128 GB), about $1.45 an hour, $1.48 to $1.54 all
  in: **about $0.024 per core-hour**. c4a-highmem-64 Spot (512 GB) $2.25 an hour: about $0.035
  per core-hour (`BENCHMARKS.md`, read 26 to 27 Nov 2026; Spot prices move).
- **Quota**: 72 vCPUs across all regions, so one 64-core machine at a time beside an 8-core one.
- **Local**: this 4-core container and Kevin's Mac cost $0; their hours are listed when large.
- **Measured bases** (this repository): `six-lean` training reached the 1,024M stage in about an
  hour on 64 cores (about 64 core-hours) and 4,096M in 3.2 hours; blueprint matches run 245,000
  hands a second on one machine; BR6 618 s a seat; held-out table runs of 20,004 hands 61 to 94 s
  each on 64 workers (1.1 to 1.7 core-hours); heads-up search matches 18.6 thread-seconds a hand; multiway river solves 97,000 to
  126,000 iterations a second a thread (R1), turns 24,000 (T1) to 47,500 (T3).
- **Ranges** are low / central / high; "central" is the planning figure.

### 2.6 Opponent sets (Kevin's three sets; rules proposed)

| Set | Members | Allowed use |
| --- | --- | --- |
| **Training** | The seven tuning tables (`TUNING_TABLES`), B0, our own agents and their checkpoints (Mark 3 included; its field is also the equilibrium board's reference, a stated exception: a strong balanced field, not a style to tune against), the arena's simple bots (`random`, `minraise`, `raise`, `mixed`, `tag`), LBR6-wide-T (LBR6's pot and all in plus a training grid: 0.2, 0.5, 1.1 and 2 pots, min-raises, limps, opens of 2x, 3.5x and 5x), retired development opponents and exploiter grids | Tuning, choosing settings and sizes, screens, leave-one-out, free checks |
| **Development** | The four held-out tables (`HELD_OUT_TABLES`, as today: never tuned on, judge promotions), plus new opponents each cycle (Phase 10 F1's frozen bots with fresh parameters, PIR), refreshed each cycle; LBR6 (pot, all in) and LBR6-wide-H (pot and all in plus a held-out grid fixed now and never run before a gate: 0.35, 0.8, 1.4 and 3 pots, opens of 2.2x, 4x and 6x); ABR6 once built, on LBR6-wide-H's sizes; retired ones move to training | Promotion gates and reports only; never tuning, never choosing settings or bet sizes |
| **Sealed final** | Built now by a fresh session that never tunes anything: new bot families (adaptive bots, size-varying bots, bots that limp and min-raise), unseen table mixes. The sha256 of its spec and its bots' code is committed; both are kept in a private repository of Kevin's (as his reads are) until final validation | Final validation only (L4) |
| **Out of distribution** | Bet sizes no menu and neither LBR6-wide grid has (0.15, 0.9 and 2.5 pots; opens of 2.75x and 7x), depths (50bb, 150bb, uneven stacks), table mixes (three stations and two maniacs, and others) | Reported every cycle, never tuned on |

- **Rotation** (the second outside review, adopted 2 Dec; numbers proposed): repeated promotion
  tests on the same tables slowly turn them into development tables, since every decision about
  what to try next is shaped by them. So each cycle's development set is drawn fresh: at least
  half its tables new each cycle (Phase 10 F1's frozen bots with fresh parameters, new mixes), and
  a table that has judged three promotion decisions retires to the training set. The four
  held-out tables stay for S1b, for continuity with G4, then begin to retire (question 30). Since
  G4's diagnosis worked through those four table by table, fresh development tables (F1's bots
  with new parameters, never looked at) are reported beside them at S1b (question 33). An
  exploiter grid that has judged a promotion retires to training like a table; the next cycle
  fixes a new held-out grid.
- **The sealed set is protected**: every use is logged in `docs/research/SEALED_LOG.md` (date,
  session, purpose, who approved); it is never used before final validation, except a smoke test
  run by a session Kevin starts with its repository attached, which reports pass or fail only. Any earlier use is
  a breach: the set retires to development and a new sealed set is built by a fresh session.

### 2.7 Six leaderboards, two of them gated (Kevin, PART 3; reference sets proposed)

Every agent version gets a row on each board, against fixed reference sets, with SE and MDE and
its status (promoted, rejected, reported). When a reference set changes, the new one keeps at
least two members of the old so rows stay comparable. S0-min starts with one CSV
(`docs/research/leaderboard.csv`, a column group per board); the full boards come in S0-later.

| Board | Measures | Reference set (proposed, REF-1) | Gated? |
| --- | --- | --- | --- |
| Equilibrium strength | Play against strong balanced opponents | A field of five of the strongest six-max blueprint (Mark 3 now; S1b's blueprint and PIR-1 once they exist); heads-up, Slumbot and the GTO Wizard Benchmark for shared parts | **Gated**: the 2.5 SE gain (2.1) |
| Exploitative strength | Play against imperfect opponents | B0 head to head (one seat among five B0); the development tables; the training tables, reported | Reported, except at S1b (below) |
| Robustness | The diverse exploiters | LBR6, LBR6-wide-H, ABR6 once built; BR6 reported | **Gated**: the exploiter condition (2.2) |
| Generalization | Unseen opponents | The out-of-distribution sets; the sealed set at final validation only | Reported |
| Efficiency | Strength per unit of compute and per dollar | Training core-hours and dollars, decision compute (seconds and cores), decision speed (2.12: p50, p95, p99, worst case, fallbacks, deadline violations), memory | Reported, never gated |
| Consistency | Where the strength comes from | Every result split by position, stack depth, table mix and players in the pot | Reported |

- A win on one board never hides a loss on a gated one (Kevin).
- Proposed: a loss on a reported board at z ≤ -2.5 is sent to Kevin before any promotion; it
  doesn't block by itself.
- **Rake**: each promotion candidate is also reported once under rake K1 (5%, capped at 3 big
  blinds, no flop no drop; the Rust arena plays raked hands, `engine/crates/format`, but the
  bindings' `run_match` and `tools/b0_arena.py` take no rake yet: a small build, 4.2). Raked
  training stays later (Kevin).
- **Uneven stacks**: stack behind is an input to every network, and uneven stacks are in the
  out-of-distribution sets; training on them waits (Kevin).
- **S1b and the held-out tables**: Kevin's addendum gates S1b against B0, the held-out tables and
  a six-max exploiter, and `CLAUDE.md` says promotions are judged on the held-out opponents;
  PART 3 makes the exploitative board reported. Proposed: S1b keeps the addendum's gate and adds
  the equilibrium board; from search on the S1b blueprint on, the development tables are reported. A question
  for Kevin (section 11, question 20).

### 2.8 The permanent loop, and "undertrained" versus "unsuitable"

For each engine version (Kevin's decision 6): find its biggest weaknesses (S0's tools), estimate
their EV cost, try several fixes cheapest first, screen cheaply (2.3), run full gates only for
promotion candidates, keep the best checkpoints, evaluate every meaningful improvement
independently, and revise this roadmap from measured results.

Before each experiment (proposed numbers):

- **At least 3 checkpoints**, each with twice the compute of the one before.
- **Undertrained** if the main measure (exploitability, NashConv, EV loss on the bank, or the
  head-to-head figure) improved by at least 10% between the last two checkpoints: it may continue
  if its cap allows.
- **Stalled** if it improved by under 5% over each of the last two doublings while still short
  of its target. A stalled experiment gets a diagnosis before anything is dropped: capacity
  (a larger model or finer abstraction on the same data), data (more or different samples),
  algorithm (a different method on the same budget), or compute (one more doubling, if the cap
  allows). The diagnosis and its result go in `experiments.md`.
- **A fixed dollar and time cap** per experimental architecture, set in its pre-registration.
- **Transfer between game sizes**: small games show correctness and feasibility, not six-max
  scalability. Each gain found on a smaller game is checked on the next larger one before it is
  relied on.

### 2.9 Integration testing: every component earns its place (Kevin, PART 3; rule proposed)

- Switching one part off at a time from the incumbent (ablation) misses a combination that is
  worse than its parts (Kevin's example: a value network +4 and search +2 separately, +1
  together). So every promotion candidate made of several components is compared with the best
  of its subsets, by **leave-one-out on the full combination** (Kevin: enough, no full matrix).
- **Proposed rule**: for each component, the full combination plays against the same
  combination without it, paired by deal, on the training-side conditions where that component
  acts: the training tables, LBR6-wide-T and the arena (an off-menu fix acts only where opponents
  bet off the menu: LBR6-wide-T and the tables, not an arena of blueprints). On the development
  tables leave-one-out is reported, never decides (`CLAUDE.md`: never tune on held-out
  opponents). The component stays only if the full combination's figure is above the
  leave-one-out version's (point estimate above 0; z reported). Otherwise it is removed, and the
  smaller combination becomes the candidate, judged by the full gate on fresh seeds. If Kevin
  wants the held-out tables able to remove a component, each removal goes to him and the re-gate
  runs on fresh development tables that took no part in the choice.
- **Sizes**: from a pilot of the paired difference's sd. Two versions that differ only where one
  component acts play the same on most hands, so the pairing should need far fewer deals than
  the gate (hypothesis; the pilot measures it). Caps per milestone in sections 4.3 and 4.5.
- **Training-time components** (limps in the tree, the wider menu) can be left out only by
  training another blueprint. At full scale that is a second paid run, so they are left out at
  lab scale in the free check (trade-off T23, to Kevin).
- Leave-one-out decides which components stay; it never replaces the gate.

### 2.10 Minimum meaningful improvement and diminishing returns (Kevin, PART 3; numbers proposed)

- A paid run that trains or certifies an agent is approved only if its **expected gain per
  dollar** clears a bar set in advance. **Proposed bar: 0.025 bb/100 per dollar on a gated board
  (1 bb/100 per $40), and at least +2 bb/100 in all** (the safeguards' line). At that rate the
  $1,000 envelope would buy at least +25 bb/100 if all of it were spent. Measurement runs
  (S0, Mark 3's measurement) are judged by what they decide, not by the bar (proposed).
- The expected gain is written in each paid run's pre-registration with its basis: the free
  check's small-scale result, the last measured point of a scaling curve, or, for a
  first-of-its-kind run, a stated estimate labelled hypothesis or opinion.
- **Scaling curves**: every paid series records strength against cost at each doubling (training
  iterations, search seconds, network size or data) and the cost at which the next doubling's
  expected gain falls below the bar; spending on that series stops there. For S1b: each
  doubling's file against the one before, a small paired arena match plus the seven training
  tables and LBR6-wide-T (about $1.50 each; an arena of blueprints can't see the table and
  off-menu gains S1b is for), beside the stop rule's 0.08 reading; training stops at whichever
  comes first.
- **Significance alone never justifies another run.** A gain at z ≥ 2.5 that is below the bar
  still promotes the version whose run is already paid, but doesn't buy the next run.
- **Free changes** ($0 runs) may still be promoted on smaller credible gains (2.5 SE and the
  gated boards; no gain-per-dollar bar).
- **For scale** (hypothesis): search on the S1b blueprint at about $85 for an expected +5
  bb/100 (8b guessed +3 to +10, an opinion) is about 0.059 bb/100 per dollar, above the
  proposed bar (with Mark 3's census, 4 Dec 2026; $180 and 0.028 before it). At the full 30 s
  for every gate match and its repeat (about $75 a match, 4.5) it would cost about $200, just
  under the bar.

### 2.11 Training noise: two questions, the bank and three outcomes (proposed 3 Dec 2026, for Kevin)

`EVALUATION.md` has the measurements, the method, its calibration and the costs. In short:

- **Two questions.** (A) *Is this file better?* is agent promotion: every gate in section 3
  answers it as written, and training noise doesn't enter. (B) *Is this training configuration
  better?* (an algorithm, abstraction, menu, averaging, budget, or a layout not proved identical)
  needs several trainings per arm: one run per arm confounds the configuration with the run's
  luck.
- **Measured** (the lab bank, E1: nine trainings of one configuration on LBR6-wide-T and BR6,
  eight on LBR6 fcpa6, five contrasts on the arena and the tables): LBR6-wide-T's training sd is
  7.0 bb/100 a run (95% interval 0 to 18) against 7.4 of evaluation error at 3,000 deals; BR6 0
  (0 to 1.65), LBR6 fcpa6 1.0 (0 to 3.0), the arena 0 (0 to 0.69), the mean of the seven
  training tables 0 (0 to 5.0). Read one run against one, LBR6-wide-T's z ≥ 2.5 passes a
  no-better configuration about 3% of the time (17% at the interval's upper end). Three
  trainings alone had suggested 13 (2.5 to 94). E2, the same runs' 16M and 32M files: the
  training sd reads 0 at both on the two LBR6 metrics, so no budget law; LBR6-wide-T's level
  rises with training (+14.6 ± 4.9 bb/100 from 16M to 64M, post hoc), so it compares files at
  equal budgets only and is no measure of training progress.
- **The bank.** n trainings of the reference configuration on distinct seeds, every metric read
  on one fixed set of deals. Candidate runs are read against it with a pooled two-sample t on
  run scores (degrees of freedom m + n - 2), with a guard when the candidate's runs are noisier
  than the bank's. Lab scale only: about 1.5 container-hours a run, $0. At S1b's scale a bank
  would cost about $300 central, so case-B questions are answered at lab scale with a stated
  transfer factor (2.10), and paid runs are judged as files.
- **Three outcomes**, with margins and non-inferiority margins fixed in the pre-registration:
  PASS, FAIL (a gain worth paying for is ruled out, or a safety metric is credibly worse than
  its margin) or INCONCLUSIVE. Looks at 1, 3 and 5 candidate runs, the per-look level calibrated
  for an overall one-sided 2.5%. Run counts per metric come from the bank's measured training sd
  (`EVALUATION.md`, section 7).
- **Paired seeds** are not used: same-seed runs don't stay paired when the algorithm changes
  (Leduc, `EVALUATION.md`, section 5.4).
- **Looks over runs, not deals.** A2's looks (2.1) are over evaluation deals in a case-A gate;
  case B's are over training runs. In a case-B comparison each run is read on a fixed number of
  deals, with no early stop over deals, and early stopping happens only across runs at
  `EVALUATION.md`'s calibrated levels, which assume exactly that. A2's z bars apply to case-A
  gates only; using both at once needs the combined error rate calibrated by simulation first
  (`runs/sequential/README.md`, section 7).
- **Applies to**: S1b.0's selection (4.2), leave-one-out of training-time components (2.9),
  Kevin's storage rule for changes not proved identical (section 13, item 3), and every
  projection of a lab gain to a paid run (2.10). Fixed-file promotions keep section 3's rules.

### 2.12 Decision speed: reported, never a gate (Kevin, 3 Dec 2026)

Kevin: "the 10-second limit should not be a promotion requirement during the current research
phase. Our immediate priority is maximizing strategic strength per dollar. Reintroduce
deployment-specific latency requirements when the roadmap reaches that stage."

- **Priorities**, in order (Kevin, 3 Dec 2026): (1) strategic strength; (2) strength per dollar;
  (3) statistical reliability; (4) resistance to exploitation; (5) computational efficiency;
  (6) implementation simplicity.
- **No time limit is a promotion requirement** for research agents. A promising approach is not
  dropped or constrained because today's implementation takes more than 10 s. Search budgets
  stay as item 5 of section 1 and section 4.5 set them (the 30 s benchmark, the proposed 5 s gate
  budget as a fixed iteration count, question 35); this section adds none.
- **Reported for every major engine version** (every leaderboard row and every promotion
  candidate): sample size; p50, p95, p99 and worst-case decision time, overall and by street and
  pot type; fallbacks by cause and deadline violations, against the guard time the measurement
  used; the machine and threads; initialization time and memory apart. The guard time is a
  setting of the measurement, not a limit the agent must meet. In `leaderboard.csv`,
  `decision_seconds` holds the p95 and the row's `source` links the full report.
- **Where**: at $0, on a cloud session's container or Kevin's Mac, the machine named in the
  report. Runs on the reference cloud machine (c4a-highcpu-64) need Kevin's cap first.
- **The tools**: the latency harness, built at $0 on 2 Dec 2026 (`arena::latency`: `Guarded` and
  its fallback, `DecisionSet`, `run_set`, `summarize`; the `latency` and `search latency`
  commands; `tools/latency/condition.sh` for the load conditions Kevin approved on 2 Dec, now
  optional diagnostics). `engine/crates/arena/README.md`, "Latency";
  `docs/research/README.md`, "Decision speed".
- **Deployment**: time limits for the app come back with L5 (5.10), as that track's own
  requirements.

## 3. The gates table (proposed, for Kevin's approval)

One row per judged condition. "Repeat" means the same rule on fresh seeds. Sizes come from the
sds assumed here; the pilot may raise or lower them before the pre-registration. Conditions whose
full run costs a few dollars are sized for 2 bb/100 (blueprint arenas for 1); only search
conditions keep 5 bb/100 (section 15, finding 5). Section 4 and 5 give each milestone's details.
Every row judges fixed files (case A, 2.11), except S1b.0's comparisons and the leave-one-out of
training-time components, which compare training configurations and follow 2.11 (proposed 3 Dec
2026): trainings replicated against the lab bank, three outcomes.

From 3 Dec 2026 (A2, adopted; 2.1 and rule 1), a case-A row judged at z ≥ 2.5, or on the
no-worse bar, may be read at sequential looks if its pre-registration fixes them. Its "Size"
column is then the fixed N of the sizing rule; the largest N is 1.02 times it in whole chunks,
and the expected deals fall below the fixed N once the true edge reaches the one the row is
sized for (0.96 of it there, 0.51 at three times it; with the futility stop 0.94 there and
0.74 with no edge; `runs/sequential/README.md`, section 2).
Exploiter conditions, no-loss conditions and BR6 keep one reading at their size. The case-B rows
read each run on a fixed number of deals; their early stops are over runs.

| Milestone | Condition | Board (2.7) | Rule | Size, seeds | MDE (80%) |
| --- | --- | --- | --- | --- | --- |
| S0.1 AIVAT (S0-later) | Identical agents, then agreement with plain | n/a | each match within 3 SE of 0; pooled bias bound at most 0.3 bb/100; batch z mean squares in 0.45 to 1.84 (the variance work's pre-registered rules, commit 3fe7626); value function's sha256 fixed before any hand | the variance work's registered sizes (lab blueprints 0.5M to 1M deals a match; the real files 4 checks of 10 matches and their repeats, 42M deals); 1,300,401 on* | a bias of about 0.3 bb/100 |
| S0.2 Exploiters (LBR6, LBR6-wide: S0-min; ABR6: S0-later) | Correctness | n/a | LBR6 and LBR6-wide: exact values against always-fold and always-call agents within 3 SE; ABR6 on 3-player Leduc reaches at least 80% of the exact best response's value against 5 fixed strategies; all three rank Mark 3's 16M and 1,024M files as BR6 does | 1,300,501 on* | n/a |
| S0.3 EV-loss tool (S0-min) | Correctness | n/a | On the 30 river answer-key spots, TexasSolver's answer has EV loss under the reference's own error plus 0.2% of the pot; on 20 planted mistakes, the measured loss matches the exact loss within 10% | 1,300,601 on* | n/a |
| S0.3 Spot bank (S0-min) | Regression | n/a | For every agent version: no spot's EV loss over its tolerance (the larger of 0.5% of the pot and twice the teacher error) | about 50 spots in S0-min, about 2,000 later | n/a |
| S0.5 Leak and legality test (S0-min) | Zero dependence; legal actions | n/a | Every agent path, replaying the same public history with its own random seed held, plays the same, bit for bit, when only the opponents' hidden cards are replaced by other legal cards (a replay, not a new match: there the opponents' play would change with their cards), and every action it takes is legal | 1,000 hands a path, 1,300,701* | n/a |
| S1a, memory layout | No-worse bar (unchanged) | equilibrium, robustness | `six-lean` trained in the new layout to Mark 3's iterations against Mark 3: x - 2.5 SE > -2.0 bb/100 in the arena; LBR6 doesn't win more (paired); the seven training tables, paired, on the same bar; repeat | 1M deals; 1,301,001 on | n/a (bar) |
| S1a, play-time fixes (off-menu reading, the off-tree rule, purification) | Screen on Mark 3 (2.3), never a promotion | exploitative (training tables only), robustness | Training tables pooled (each on its own decks) and LBR6-wide-T, read by Benjamini-Hochberg at q = 0.10; arena among five Mark 3 on the no-worse bar. Survivors go into S1b's combination and are judged there (gate and leave-one-out), so the development tables never choose them | 40,000 hands a table; 1,301,101 on | about 4 bb/100 pooled |
| S1b.0 comparisons | Screens, never a promotion (4.2) | per candidate | One yardstick (4.2): a lab-scale paired match against a lab R0 at matched core-hours on the training tables and LBR6-wide-T, its p value read with Benjamini-Hochberg at q = 0.10, the bank's weighted EV loss beside it; the survivor with the highest expected gain per dollar (pre-registered transfer factor and cost) that clears the bar (2.10) is funded, after its projection against B0 (4.2) | lab runs, the bank; 1,301,501 on | stated in each candidate's pre-registration |
| S1b (the winner) | Strength against the incumbent, B0 | exploitative (gated for S1b, Kevin's addendum) | Arena among five B0 z ≥ 2.5 (sized for 2 bb/100 at G4's sd of 310: about 268,000 deals); held-out tables pooled z ≥ 2.5 against B0 in the app's seat, each table on its own decks (about 1,230,000 hands); repeat. A searcher in the seat ((b) won) keeps 5 bb/100 (42,900 deals; 197,000 hands) | 1,302,001 on | 2 bb/100 (5 with a searcher) |
| S1b (the winner) | Equilibrium strength (Kevin, PART 3) | equilibrium | S1b at one seat among five Mark 3, z ≥ 2.5 (Mark 3 stands in for the incumbent here: B0 is a rule engine); repeat. Question 21 | sized for 1 bb/100 (G4's sd: about 1,072,000 deals, minutes); a searcher keeps 5 bb/100 (58,000 deals); 1,302,101 on | 1 bb/100 (5 with a searcher) |
| S1b (the winner) | Robustness | robustness | Exploiter condition (2.2) with D = {LBR6, LBR6-wide-H}, ABR6 added if it has passed its check, one family-wise false-fail rate across them and their repeats; read against the anchor Kevin chooses (R0 or a fixed ceiling, question 32; B0 is a rule bot); repeat | 1,302,201 on | Te from the pilot |
| S1b (the winner) | Leave-one-out (2.9) | where each acts | Off-menu reading, the off-tree rule and purification (if they survived the screens), each left out of S1b once, on the training tables, LBR6-wide-T and the arena (reported on the held-out tables, never decided there); limps and the wider menu left out at lab scale in the free check | pilot-sized | reported |
| S1b (the winner), reported | Fresh development tables; the other boards | reported | Fresh development tables (F1's bots, new parameters) beside the four (a loss at z ≤ -2.5 goes to Kevin; question 33); one match among five B0 under rake K1; generalization, efficiency and consistency rows. PIR-1 is compared at the search step | 1,302,501 on | |
| Search on the S1b blueprint | Strength against the S1b blueprint | equilibrium | Searcher among five S1b blueprints z ≥ 2.5, sized for 5 bb/100 (N about 58,000 on the plain figure, about 29,000 on AIVAT if it passes), at the gate budget (section 4.5); repeat | 1,303,001 on | 5 bb/100 |
| Search on the S1b blueprint | Robustness | robustness | Exploiter condition over the whole match, D = {LBR6, LBR6-wide-H, ABR6 (its transfer test)}, one family-wise false-fail rate; by players in the pot reported; repeat | 1,303,201 on | Te from the pilot |
| Search on the S1b blueprint | Leave-one-out (2.9) | where each acts | Two-player search, multiway search, range floors, preflop search (and the keep-or-revert check, if used), each left out once, on the arena's gate deals, the training tables and LBR6-wide-T | pilot-sized | reported |
| Search on the S1b blueprint, reported | Development tables; against PIR-1 at the same blueprint and budget; the keep-or-revert check; rake K1 | reported (the development tables: question 20) | Development tables pooled against the S1b blueprint (a loss at z ≤ -2.5 goes to Kevin); PIR-1 and the searcher against a common field of S1b blueprints, paired by deal, 8,000 deals; one match under rake K1 | 1,303,501 on | about 10 to 19 bb/100 for PIR (the pairing's gain is not measured yet) |
| N0 | Correctness | n/a | exploitability targets in section 5.1, median of 3 seeds | 1,304,001 on | n/a |
| N1, N1b, N2 | Correctness; at N1 the architecture comparison (a screen) | n/a | section 5.2 to 5.4 | 1,305,001 on | |
| N3 | Clears the rung | equilibrium, robustness | beats a tabular blueprint of the same game at equal core-hours by 2.5 SE; exploiter condition; repeat; the architecture comparison before either is committed to | 1,307,001 on | 5 bb/100 |
| Final validation | The success criteria | all six | section 5.9 | 1,310,001 on | |

**S1b's rows, amended 3 Dec 2026** for Kevin's conditions on purification (Option A, N plus P
into S1b's combination): `runs/s1b/AMENDMENT.md`. In short: D becomes {LBR6, LBR6-wide-H,
LBR6-wide-T} (ABR6 if it has passed its check), six conditions under the one 20% rate (Te ≥ 3.75
SE(Δe)); leave-one-out runs before the gate, on two seed sets, with P on its own beside it; every
table reported separately, with C against R0 at every table; a table whose 95% lower bound is
under -2 bb/100 opens a written investigation; P's permanent place follows a rule fixed before
any data (KEEP, DROP or REFER to Kevin). The rows above are unchanged; nothing is loosened.

\* Moved 2 Dec 2026, the earlier blocks were the battery's (#126): S0.1, S0.2, S0.3 and S0.5 had
1,300,001, 1,300,101, 1,300,201 and 1,300,301. Every seed block the table names is registered in
`seeds.json`.

The no-worse bar for efficiency-only changes (rule 1, Kevin 29 Nov 2026) is unchanged.

### 3.1 Sample sizes and evaluation cost of every gate (the second review's point 2)

Every gate's size and cost is computed before it is approved: cheap screening first, then full
confirmation. **The unit**: 310 is the sd **per deal** in bb/100 (a deal is six hands, the
candidate once in each seat; G4: 10,000 deals gave an SE of 3.20 bb/100). Treated as a per-hand
sd in big blinds it gives sizes about 10,000 times too large (Fred's correction of the review's
table). N = (z x sd / effect)^2, with z = 2.5 (passes half the time at that effect) and z = 3.34
(passes 80% of the time, the MDE of 2.1).

**Per-deal sds, six-max** (established unless marked):

| Figure | sd per deal, bb/100 | Basis |
| --- | ---: | --- |
| Plain play, no duplicate | about 470 | derived: 310 / sqrt(0.67 x 0.66), the variance work's ratios |
| Duplicate deals, real chips | about 380 | derived: 310 / sqrt(0.66) |
| Duplicate deals, all-in equity (the "plain figure" of this roadmap) | 310 (307 to 359) | G4; Phase 8 part 1 |
| AIVAT, once its checks pass | about 215 (203 to 230) | 0.48 (0.43 to 0.55) of the variance, the variance work |
| Held-out or training tables, per hand ("replayed 6 times" figure) | about 665 a hand, each table on its own decks; about 870 with decks shared (the deck as the unit) | G4: SE 2.35 pooled over 4 x 20,000 hands as `compare.py` pools it; 3.05 to 3.08 with the deck as the unit (the review's `table_correlation.py`, run again here) |
| Exploiters (LBR6, LBR6-wide) | not measured | the pilot (2.2); heads-up LBR's paired difference was about 3,400 a hand |

**Deals needed** (hands for the tables), z = 2.5 / z = 3.34:

| Figure | 10 bb/100 | 5 bb/100 | 2 bb/100 |
| --- | ---: | ---: | ---: |
| Plain play (470) | 13,800 / 24,600 | 55,200 / 98,600 | 345,000 / 616,000 |
| Duplicate, real chips (380) | 9,000 / 16,100 | 36,100 / 64,400 | 226,000 / 403,000 |
| Duplicate, all-in equity (310) | 6,000 / 10,700 | 24,000 / 42,900 | 150,000 / 268,000 |
| AIVAT (215) | 2,900 / 5,200 | 11,600 / 20,600 | 72,200 / 129,000 |
| Tables, hands (665 a hand, own decks; 1.7 times with shared decks) | 27,600 / 49,300 | 111,000 / 197,000 | 691,000 / 1,230,000 |

**Cost of each condition, one run at z = 3.34** (double it for the repeat; machine-hours on the
64-core machine, $0.024 a core-hour; the boot, about $0.60, comes once per job):

| Condition | Speed (measured) | Screen at 10 bb/100 | Confirm at the gate's size |
| --- | --- | --- | --- |
| Blueprint arena (equilibrium board, S1a's no-worse reading) | 245,000 hands a second on one machine | seconds | 1,072,000 deals at 1 bb/100: about half a minute (more with a large file mapped) |
| B0 arena | G4: 10,000 deals in 138 to 343 s on 16 processes, each with its own copy of the file (larger files must be mapped; that speed is not measured) | 10,700 deals: about $1 with the boot | 268,000 deals at 2 bb/100: 1 to 2.6 machine-hours, $2 to $4 |
| Tables, blueprint seat | 20,004 hands in 61 to 94 s on 64 workers (1.1 to 1.7 core-hours) | 49,300 hands: 2.7 to 4.2 core-hours ($0 here, or about $1) | 1,230,000 hands at 2 bb/100: 68 to 105 core-hours, 1.1 to 1.6 machine-hours, $2 to $3 |
| Searcher, arena, 5 s budget | 15 to 79, central about 40 core-seconds a deal (estimate, 4.5's cost model with Mark 3's census) | 10,700 deals: 45 to 235, central 120 core-hours; $1 to $6, central $3 | 42,900 deals at 5 bb/100: 175 to 940, central 480 core-hours; $4 to $23, central $12 |
| Searcher, tables | 4 to 22, central about 11 core-seconds a hand (estimate, 4.5) | 49,300 hands: 55 to 305, central 155 core-hours; $1 to $7, central $4 | 197,000 hands at 5 bb/100: 225 to 1,225, central 630 core-hours; $5 to $30, central $15 |
| Exploiters | not measured for six-max | from the pilot | from the pilot |

So blueprint gates are cheap even at 2 bb/100 (about $4 to $7 a run with the boot), and search
gates are where the money goes: the size of the effect a search gate is built to see is a
decision worth Kevin's attention (section 11, question 29; section 13, item 5).

## 4. The main path: milestones

Each milestone gives the change, the research behind it, sub-steps, cost, memory, gates,
retraining, risks, alternatives, abandon conditions, and what is established versus hypothesis.

### 4.0 S0: measurement first, split into S0-min and S0-later

**The change.** No agent changes. New tools: six-max AIVAT repaired (S0.1); exploiters in the
real game (S0.2); a decision log, EV-loss estimates and a spot bank (S0.3); abstraction errors
measured one by one (S0.3); a robustness check of search (S0.4); opponent sets and a leak test
(S0.5); the leaderboard (S0.6).

**Scope** (Kevin's guidance, 2 Dec, from an outside review: "Measurement should enable progress,
not become the project itself"). S0-min is what the first paid run needs, each part in its
simplest useful form. S0-later runs after S1b, or beside it at $0, never blocking it. The losses
S1b is meant to fix (38 to 40 bb/100 at the held-out tables) are large enough for plain
duplicate results, so nothing in S0-later is needed to judge S1b.

**S0-min, in this order.** Days are session working days (estimates); S1a's builds run beside
it.

| # | Item, in its simplest useful form | What exists | What is missing | Days | Cloud |
| --- | --- | --- | --- | --- | --- |
| 1 | Hidden-information and action-legality tests through every agent path (S0.5) | The arena replaces and counts an illegal action (`engine/crates/arena/tests/matches.rs`); the search agents' legality tests (`search/tests/agent.rs`, `phase9.rs`); the arena seat never prints hidden cards | One test over every path (the Rust arena, the Python bindings, the simulator's app seat, `search serve`, LBR6) that swaps the opponents' hidden cards for other legal cards and checks the decisions are bit for bit the same and every action legal; Phase 8's 13 decisions the engine couldn't replay | 1 to 2 | $0 |
| 2 | Fixed baseline, held-out opponents, duplicate deals and standard errors | B0 frozen (`baseline_tuning.json`); `HELD_OUT_TABLES` and `tools/compare.py` (the "replayed 6 times" figure); duplicate deals with seat rotation (`blueprint table-match`) and B0 in the arena (`tools/b0_arena.py`); luck adjustment (`tools/luck.py`) | The seed block of 2.4 as a registry file; each table dealt its own decks in `tools/compare.py` (the table joins the hand seed, a setting so past runs replay), with a test that, where decks are shared, the pooled SE equals the deck-clustered SE; one command that runs the standard battery (B0 arena, held-out tables, LBR6) on any agent and writes its leaderboard row; section 2.6's set rules, exploiters included, written where the tables are defined | 1 to 2 | $0 |
| 3 | A basic six-max LBR: LBR6, with the wide size grid as a setting (LBR6-wide) (S0.2) | Phase 8b's design (step S6, `runs/phase8b/README.md`, 3.2, not built); heads-up LBR (`lbr`) | The code and its correctness tests (section 3, S0.2). LBR6-wide is the same tool with more sizes, in two disjoint grids (2.6: LBR6-wide-T for training, LBR6-wide-H held back for gates), kept in S0-min because G4's gap was off-menu bets. Then the exploiter-tolerance pilot (2.2): sd paired and unpaired, hands a second | 4 to 6 | $0 |
| 4 | Regression tests for known strategic bugs: a small spot bank (S0.3) | The 40 heads-up answer-key spots; G4's diagnosis files | About 50 spots: G4's raises read as all in, its calls off the tree and the other mistakes found so far, each with a reference solve (two-player spots exact by `subgame`, multiway rivers by R1) and an EV-loss tolerance, run as tests | 2 to 3 | $0 |
| 5 | A minimal targeted EV-loss analysis: just enough to place the wider menu's sizes (S0.3) | `subgame`, the multiway river solver, Phase 8's off-tree shares | Menu error only, on about 300 spots from Mark 3's play against the training set (never the development set: choosing sizes is tuning). Turns and rivers by reference solves with a rich menu (about 35 core-hours, about 9 hours of this container); preflop and flop sizes by the share of training-set actions off the menu, their mapping error, and LBR6-wide-T's gain at each size | 3 to 5 | $0 |
| 6 | A basic strength-versus-cost leaderboard: a CSV (2.7) | Results spread through `experiments.md` | `docs/research/leaderboard.csv`, one row per agent version, filled with B0, Marks 1 to 3 and the Slumbot result | half a day | $0 |
| 7 | G4's loss split checked on Mark 3's own file, before any training money is placed (the second review's point 5) | G4's diagnosis and counterfactual (`runs/phase8/g4_diagnosis/`), run on the 6M stand-in | The same diagnosis on the 1,024M file: the share of the loss from raises read as all in and from calls off the tree, and the counterfactual with correct reading; on the training tables (for decisions) and the held-out tables (reported beside G4's 6M figure, never a choice). The decision point for L3: if over half of the 1,024M file's loss is strategy against exploitable bots rather than reading (proposed), opponent adaptation (L3) goes to Kevin as a candidate before S1b.0 ranks | 1 to 2 | $0 (memory-mapped, here or on Kevin's Mac; the file's egress from the bucket, a few dollars at most, asked first) |
| | Also: the sealed final opponent set defined now, never used (2.6) | | A fresh session writes its spec and its bots' code into a private repository of Kevin's; only the sha256 of both is committed here | 1, beside the rest | $0 |
| | Also: a miniature training smoke test before the first paid run (safeguard 2's free check for S1b, section 8) | Phase 8b's dry-run shape (S10: a blueprint trained in minutes, stopped and resumed) | On S1b's repaired tree with lab buckets: convergence (the stop rule's readings), peak memory against the memory model, checkpoint recovery (stopped and resumed, bit for bit), and the full run's cost projected from the measured speed | 1 to 2, after S1a's limps and layout are built | $0 |

**S0-min in all: about 15 to 24 session days, about 2.5 to 3.5 weeks with two sessions in
parallel, $0 in cloud.** No S0-min item needs cloud money. Mark 3's own readings (LBR6 and the bank on the
1,024M file) are S1a's measurement: $0 on Kevin's Mac (memory-mapped; the file's egress, a few
dollars at most, asked first), or about $8 on the cloud (4.1). The earliest S1b launch (estimate, not a promise): S0-min and S1a's builds in about 3 to
4 weeks of session time, then the smoke test, Kevin's approval of the gates and S1b's cap, and
the calibration.

**S0-later** (after S1b's launch, or beside it at $0, never blocking it): the six-max AIVAT repair
(S0.1; the variance run, $3, goes ahead after Phase 9 Stage 1 as its first step, Fred's
decision); the learned exploiter ABR6 (S0.2); the full decision log and EV-loss tool, the bank
grown to about 2,000 spots, the three abstraction errors one by one, and strength against compute
(S0.3); the keep-or-revert check on small games (S0.4, needed before search on the S1b blueprint relies on it);
the out-of-distribution sets (S0.5); the six leaderboards in full (2.7). ABR6 joins the exploiter
set once it passes its check; S1b's gate doesn't wait for it (trade-off T22).

**S0.1 Six-max AIVAT, repaired and frozen (S0-later).**

- Today: Phase 8's agreement check failed (AIVAT minus plain -2.33 ± 1.10). The variance work
  found that to be chance (three matches pooled -0.17 ± 0.50; at 20 times the size on lab
  blueprints +0.13 ± 0.15) and its local validation passed; the $3 cloud part goes ahead after
  Phase 9 Stage 1 (Fred's decision, 2 Dec, section 10).
- The repair adds a better value function (the agents' own blueprint or solve values in place of
  check-down values, `IDEAS.md` B3), the lever the variance work found left (size unknown; B3
  guesses 10% to 30% lower SE on search matches).
- **Frozen before any evaluation hand**: Kim and Sandholm (arXiv 2605.14261, 2026) show that a
  heuristic value function fitted to the data can give implausibly small variance and
  contradictory tests, and say the value function "should be fixed prior to observing the
  evaluation data". So: the value function is trained only on training-set hands, its file's
  sha256 is written in the pre-registration, and the checks above run on fresh seeds.
- Their second idea, inverse-variance weighting of several estimates, cuts SE by about 24.5% but
  gives up AIVAT's unbiasedness unless the weights are independent of the data. Not adopted.
- Until S0.1 passes, AIVAT is reported, never deciding.

**AIVAT approved (Kevin, 2 Dec 2026)** as a measurement improvement, after the variance
validation passed both parts (local, and the cloud part on the Phase 8 files: bias -0.041 ±
0.039 bb/100 over 36M deals, batch z mean square 1.001, 0.41 to 0.45 of the deals needed;
$0.61 of the $3 cap; `runs/variance/`). The approval is for the estimator as validated, not
for the S0.1 repair above, which changes the value function and needs the validation again.

- **Scope.** Promotion gates may decide on AIVAT for blueprint agents of our trainer (strategy
  files played by `blueprint table-match`), duplicate play, shared randomness off or on, in the
  configurations validated: six-max six-lean at 100bb (the Phase 8 files) and the lab
  blueprints, six-max and heads-up. Agent first in the lineup, as validated.
- **Frozen.** The estimator is the arena's AIVAT as of commit b3ac14b (check-down values,
  minimum-defense, the agents' own answers, 2,000 boards before the flop):
  `engine/crates/arena/src/aivat.rs` and `luck.rs`, their sha256s in `runs/variance/README.md`,
  section 4. Every
  pre-registration that decides on AIVAT writes both hashes before any hand; if either changed,
  AIVAT is reported only, never deciding, until validated again.
- **The plain figure beside it.** Every AIVAT-decided result reports the plain duplicate figure
  (all-in equity) and its SE next to it, in the same table.
- **Validation kept.** `runs/variance/validation/` (local) and `runs/variance/cloud/` (cloud)
  stay in the repo unchanged; they are the evidence this approval rests on.
- **Separate validation before extending it** (identical agents, then agreement with the plain
  figure, the same pre-registered rules, fresh seeds) to: search agents (Phase 7 and 8b), B0,
  Phase 9's value networks, a new value function (the S0.1 repair), another stack depth, table
  format (rake, antes), a menu with limps or other bet sizes, or a change to how
  `table-match` plays. Small checks on lab files at $0 where they show the point.
- **Savings measured, not assumed.** Each AIVAT-decided run reports its measured wall-clock and
  cloud cost, its hands a second with AIVAT on against off (AIVAT's own compute), and what the
  plain figure would have needed for the same SE (its deals times the measured cost a deal).
  `runs/variance/SAVINGS.md` keeps the running tally; the 2.3 times fewer deals is the
  expectation it checks.
- **Budget.** No new spend: it runs inside the caps already approved.
- **Addendum (18 Dec 2026): the faster `aivat.rs`.** Kevin approved replacing the frozen
  `aivat.rs` with a version that computes the showdown tables faster and gives every figure the
  same to the bit (`runs/speed/README.md`, section 5; applied in PR #296). New sha256 of
  `engine/crates/arena/src/aivat.rs`:
  `bb41ce68744361ec365f6aef8dad690c0c51482a1aae1635b5112805aff46d72`; `luck.rs` unchanged
  (`3f2d9f63...f715`). The evidence that outputs are identical to the bit (every engine test,
  the pinned AIVAT-on hashes, the 100,000-deal lab reports in every figure and every hand's
  AIVAT score, 43,639 shares from three-way or larger ties) is in `runs/speed/applied/` and
  `runs/variance/README.md`, section 4, "Addendum". The variance validation therefore carries
  over to the new file with no new validation. Pre-registrations written after this cite the
  new hash; completed and running experiments keep the old one, which their commits pin. An
  AIVAT match on the lab blueprints is 1.75 (S) and 1.61 (M) times faster.

**S0.2 Exploiters, several kinds** (promotion needs several diverse exploiters, Kevin; LBR6 and
LBR6-wide in S0-min, ABR6 in S0-later):

| Exploiter | What it is | Finds | Works against |
| --- | --- | --- | --- |
| BR6 (built) | A best response trained inside the agent's abstract game | Weaknesses on the agent's own menu | Blueprints only; reported, not compared across menus |
| LBR6 `fcpa6` (Phase 8b's S6 design) | Local best response: at each decision, fold, call, pot or all in by local value, opponents answering by their strategy for every hand in range | Over-folding and over-calling against pot and all-in bets | Any agent, search included (re-solving for new sizes) |
| LBR6-wide (new), two disjoint grids | LBR6 with sizes off every menu. LBR6-wide-T (training): 0.2, 0.5, 1.1 and 2 pots, min-raises, limps, opens of 2x, 3.5x and 5x. LBR6-wide-H (held back for gates, never run before one): 0.35, 0.8, 1.4 and 3 pots, opens of 2.2x, 4x and 6x | Weak reading of off-menu bets, the gap G4 found | Any agent |
| ABR6 (new) | A learned best response (Timbers et al., IJCAI 2022): a policy trained by reinforcement learning against the frozen target, in the real game, on LBR6-wide-H's sizes | Multi-street exploits LBR's one-step look-ahead misses | Blueprint-speed agents; against search agents, trained on the blueprint and replayed against the searcher (reported as a transfer test) |
| Havoc (later, optional) | An outside agent, run offline as a black box (section 5.9) | Behavior unlike ours | Any agent |

- LBR (Lisy and Bowling, arXiv 1612.07547) is a lower bound on exploitability; in multiway pots
  LBR6 treats the opponents' answers as independent, an approximation. A6 of `IDEAS.md`
  (all-hands averaging) cuts LBR's SE by about 20% (the paper's figure) and is built here.
- Training a learned best response against a search agent is not affordable: about 10^7 hands at
  about 20 core-seconds a hand would be over 50,000 core-hours (hypothesis, from Phase 7's match
  speed). So ABR6 targets blueprints, and its play is replayed against the search agent.

**S0.3 Decision log, EV loss, spot bank, abstraction errors** (S0-min: the EV-loss tool, a
bank of about 50 spots and the menu error only; S0-later: the rest).

- **Decision log**: every decision of a judged agent can be saved (public state, its hand, the
  ranges it used, its action probabilities, solve statistics, whether it was off the tree).
- **EV loss of a decision**: a long reference solve of the spot (the real state, exact hands in
  the current round, a rich menu) gives each action's value against the reference opponents;
  EV loss = best action value - the agent's expected action value, in big blinds and as a share
  of the pot.
- **Teacher error and student error, measured apart**: the teacher error is the reference's own
  distance from equilibrium (exact NashConv where it can be computed, else the disagreement of
  two independent reference solves); the student error is the agent's EV loss against the
  reference. A student error below the teacher error is reported as "not resolved".
- **Where references are good** (established, `runs/phase8b/turn_rate.md`): two-player rivers and
  turns (exact, `subgame`, to 0.1% of the pot); multiway rivers (R1, 200 hands, 0.5% of the pot in
  about 30M iterations, about 4 core-minutes); multiway turns to the end of the hand only on narrow
  menus (T3: about 6% of the pot at 67M iterations, about 25 core-minutes). Multiway flops and wide
  turns get references with large stated teacher error.
- **Abstraction errors, each as EV loss on the bank**, holding everything else fixed:
  - card buckets: the same spot solved with the k200 buckets in the current round, scored in the
    exact game;
  - bet menu: the spot solved with the blueprint's menu, against the rich reference menu;
  - off-tree translation: spots where an opponent bet off the menu, the agent's mapped answer
    against a solve with the real size.
- **Strength against compute**: EV loss on the bank at budgets of 1, 5, 10, 30, 60 and 120 s on
  28 cores, as fixed iteration counts measured once on the cloud machine.
- **The spot bank**: about 2,000 spots, stratified by street, players in the pot, pot type and
  off-tree status, drawn from matches against the training set (spots from development-set
  matches only for reports, never to choose settings or sizes; never the sealed set), plus
  every mistake found by an exploiter or a diagnosis (G4's preflop raises
  where B0 folds, its calls off the tree). Each spot keeps its reference and an EV-loss
  tolerance (proposed: the larger of 0.5% of the pot and twice the teacher error). A version
  passes the bank's regression tests when no fixed mistake comes back over its tolerance:
  tolerance on EV loss, never exact actions.
- Rule 3: the bank's references are our own solves; a recorded action only says which spot to
  look at.

**S0.4 Does search worsen robustness?** (S0-later, before search on the S1b blueprint relies on it)

- **Small games, exact**: on 3-player Kuhn and 3-player Leduc (`toygames`), the exact NashConv
  of a blueprint and of the same blueprint with each public subgame re-solved, as our search
  does (unsafe; and depth-limited, as ours is).
- **The keep-or-revert check** (Li and Huang, "Safe Subgame Resolving in Multiplayer Games",
  arXiv 2611.25981, 2026). What it establishes: for uncorrelated multiplayer resolving of
  full-depth public subgames, a certificate computed after resolving bounds how much the
  resolved profile's best-response gap can rise over the blueprint's, by the value the
  blueprint promised, the solve error, the opponents' best-response gains inside the subgame,
  and a structural term that is 0 in constant-sum games and positive under rake. Their
  experiments are on multiplayer Kuhn and 3-player Leduc, where the certificate flagged every
  harmful update and falling back to the blueprint avoided them. They call depth-limited
  resolving "the main open problem". So no guarantee holds for our depth-limited search.
- **Use** (Kevin's clarification 1): implement the certificate from the paper (never its code),
  run it as keep-or-revert on Kuhn and 3-player Leduc, and count false accepts (kept although
  exact NashConv rose) and false rejects, for full-depth and for our depth-limited resolving.
  It goes onto real hands only if it can be shown valid for our search.
- **Six-max**: every exploiter against the search agent and against its own blueprint, reported
  by the number of players in the pot at the decision.

**S0.5 Opponent sets, out-of-distribution sets, leak test** (S0-min: the leak and legality
test, the sets' rules, the sealed set's definition; S0-later: the out-of-distribution sets).
Section 2.6's sets built; the sealed set by a fresh session. The leak test runs every agent path (the Rust arena, the Python
bindings, the simulator's app seat, `search serve`, LBR6, ABR6) with the opponents' hidden cards
swapped for other legal cards and checks the decisions are bit for bit the same. It replays the
same public history with only the hidden cards swapped and the agent's random seed held: a new
match would not do, since the opponents' play changes with their cards and the arena derives
every seed from the match seed and the deal. Phase 8's open
item (13 of 11,646 decisions the engine couldn't replay) is chased here.

**S0.6 Leaderboards** (section 2.7): a CSV in S0-min, filled first with B0, Marks 1 to 3 and the
Slumbot result; the six boards in full in S0-later.

**Research behind it.** AIVAT (Burch et al., arXiv 1612.06915) and its caveats (Kim and Sandholm,
arXiv 2605.14261); LBR (Lisy and Bowling, arXiv 1612.07547); learned best responses (Timbers et
al., IJCAI 2022, arXiv 2004.09677); Pluribus's own AIVAT-based evaluation (Brown and Sandholm,
Science 2019); keep-or-revert resolving (Li and Huang, arXiv 2611.25981); false discovery
(Benjamini and Hochberg 1995).

**Sub-steps.** S0-min in the order of its table; S0-later's parts in any order beside S1a and
S1b, the AIVAT repair and ABR6 first among them.

**Cost.**

| Part | When | Paid? | Estimate | Core-hours | How estimated |
| --- | --- | --- | --- | --- | --- |
| Builds, toy-game checks, lab-blueprint checks, the small bank, the minimal EV-loss analysis, the smoke test | S0-min | no | $0 | local | 4-core container; about 35 core-hours of reference solves for the menu error |
| The variance run (the agreement check on the real files; already approved, $3) | S0-later, after Phase 9 Stage 1 | yes | $3 | about 125 | its launch brief: 50 minutes on 64 cores |
| AIVAT with the new value function, agreement on the real files | S0-later | yes | $2 to $4, central $3 | about 125 | the same run again |
| Spot-bank references, grown to about 2,000 spots | S0-later | either | $0 locally (about 3 days of 4 cores) or about $6 | about 250 | 500 two-player rivers x 1 core-s, 500 two-player turns x 80, 500 multiway rivers x 240, 300 multiway turns on narrow menus x 1,900 (turn_rate.md speeds) |
| ABR6 against Mark 3 | S0-later | yes | $2 to $10, central $5 | 80 to 400 | hypothesis: 10^7 to 10^8 training hands at blueprint speed; measured first on lab files at $0 |
| **S0-min** | | | **$0** | | |
| **S0-later, without the variance run** | | | **$4 to $20, central $8** | | |

Proposed cap for S0-later's paid parts: **$12**, each run with its own `BUDGET_USD`; the variance
run keeps its own $3 approval.

**Memory.** BR6 25 GB (cloud); Mark 3's file 5.9 GB read, under 2 GB memory-mapped (A4);
reference solves under 2 GB each; ABR6 networks a few MB, buffers a few GB. All but BR6 fit the
15 GB container.

**Gates.** Section 3, rows S0.1 to S0.5: correctness of each tool, not strength.

**Retraining.** None.

**Risks.** References too weak on multiway flops and turns to separate small errors (the teacher
error is reported, and such spots are marked "not resolved"); LBR6's independence approximation
understates multiway exploits; ABR6 may need far more hands than estimated; the sealed set leaks
into decisions by accident (only its hash is in the repository).

**Alternatives.** BR6 alone (cheaper, blind to search and to off-menu bets); human review of
hands instead of an EV-loss log (no numbers); OpenSpiel's exploitability tools for the toy games
(we already match OpenSpiel's Leduc to 1e-12).

**Abandon if.** S0 is infrastructure and isn't abandoned as a whole. A single tool is dropped
(and reported) if its correctness check fails twice after diagnosis; for AIVAT the plain figure
then stays the decider.

**Established versus hypothesis.** Established: AIVAT's unbiasedness with a fixed value function
(Burch et al.); LBR as a lower bound; the measured convergence rates above. Hypothesis: that the
minimal EV-loss analysis finds the menu's biggest losses well enough to place S1b's sizes; that
ABR6 finds exploits LBR6 misses.

### 4.1 S1a: repair the lean blueprint, the baseline

**Why first** (a second outside review Kevin collected, adopted 2 Dec): a repaired lean baseline,
measured, comes before any paid run, so that every later change is compared with it and we know
which change helped. Two levels:

- **R0, the repaired lean baseline**: Mark 3 (the 1,024M `six-lean` file) with the play-time
  fixes below that survive their screens. No retraining, $0. **Frozen and named before any
  improvement** (the review): its file's sha256 and every setting written to
  `runs/roadmap/r0.json` and never changed. The contributions of search, extra bet sizes and
  better card abstraction are each measured against R0, and leave-one-out runs on the final
  combination (2.9).
- **R1, repaired lean retrained**: `six-lean` trained again with limps in the tree and the memory
  layout, with R0's play-time fixes. At lab scale it is candidate (a)'s cheap version in 4.2; at
  full scale it is candidate (a)'s paid run (4.3).

**The change**, each a setting, off by default:

1. **Limps in the tree**: every seat may limp (today only the small blind completes; other limps
   are read as the smallest open, in 27% to 71% of the 6M file's hands at the tables). The tree
   grows 7 to 8 times (`runs/phase8/README.md`, measured), so it needs the memory layout (item 4)
   and retraining (R1, 4.2 and 4.3). Built and checked here on lab blueprints.
2. **Off-menu raises**: (a) a raise between the open and all in is never read as all in where the
   menu has another size (G4's counterfactual: +19.0 ± 4.3 bb/100 pooled on the held-out tables
   for the 6M file, but -11.8 ± 5.4 at `stations`); (b) off the tree, play the last decision
   point's strategy for the hand instead of calling everything (G4: 2,353 of 2,353 bets called
   off the tree); (c) preflop search for raises and limps more than one big blind off every menu
   size with four or fewer players left (Pluribus's rule; Phase 8b's S11; heads-up, Phase 7's
   preflop search was inconclusive, LBR -60.8 ± 39.9).
3. **Range floors in search**: mix 0.5%, 2% or 5% of the street-start range back in, so an
   opponent off its modelled strategy can't reach a line where its real hand has weight 0
   (`IDEAS.md` B1). Range floors and preflop search (2c) are search settings: screened with 8b's
   search on a lab blueprint, judged inside search on the S1b blueprint (4.5).
4. **Pluribus's memory layout**: average strategy kept for the preflop only; after the flop,
   snapshots of the current strategy; regrets allocated only where play reaches. `six-lean`
   drops from about 70 GB (Phase 8's model; the calibration measured a 32.6 GB peak) to about
   12 GB (the model). An efficiency change and an enabler for
   wider menus, judged on the no-worse bar, never a strength claim (Kevin's addendum).
5. **Mark 3 measured again with S0's tools**: EV-loss by source on the bank, every exploiter,
   the development tables (a reading, never a choice); then R0 the same way, as the baseline's
   leaderboard row, with R0 against B0 on the seven training tables ($0): the start of S1b.0's
   projection against B0 (4.2). Mark 3's own loss split is S0-min's item 7. **Early sensitivity tests**
   (report only; the review's point 6): Mark 3 and R0 at 50bb and 200bb stacks and under rake
   K1, played as they are (their 100bb strategy, all-ins capped by the real stacks). Whether the
   six-max arena and the table player take other depths is to be checked (Phase 10's depth work
   was heads-up); if not, a small build. Training at other depths and under rake stays later.
6. **Thresholding or purification of the blueprint's play** (`IDEAS.md` A5; Phase 8's Check 2,
   built: `blueprint post-process`): a play-time setting, screened with items 2a and 2b on Mark
   3 under the new standard (the exploiter condition replaces Check 2's BR6 rule), at $0 on
   Kevin's Mac or this container. Check 2's cloud run as registered is not needed (section 10).

**How the play-time fixes are judged.** Items 2a, 2b and 6 are screened on Mark 3 against the
training tables and LBR6-wide-T (section 3), never chosen on the development tables. The survivors
go into S1b's combination, where the gate and leave-one-out (2.9) judge them; Mark 3 itself is
never promoted with them.

**Research behind it.** Pluribus's supplement (limping, preflop search for off-tree raises, the
memory layout, the pseudo-harmonic mapping); Ganzfried and Sandholm on action translation
(IJCAI 2013, pseudo-harmonic mapping, unverified page numbers); G4's diagnosis here
(`runs/phase8/g4_diagnosis/`).

**Sub-steps.** Builds and lab checks first ($0, allowed now only where bit for bit or no-worse);
the strategy-changing settings wait for Kevin's gate approval; then Mark 3's measurement; then the
play-time fixes screened on Mark 3 (section 3); the memory layout's no-worse run.

**Cost.**

| Part | Paid? | Estimate | Core-hours | How estimated |
| --- | --- | --- | --- | --- |
| Builds and lab checks | no | $0 | local | |
| Mark 3 measured with S0's tools | either | $0 on Kevin's Mac (memory-mapped, hours of his machine) or $6 to $10 on the cloud | 250 to 420 | BR6 1 h, LBR6 and LBR6-wide-T 2 to 4 h (a placeholder until the pilot measures LBR6's speed), development tables and R0 against B0 on the training tables minutes, bank replay 1 h, boot 0.4 h. Off the cloud: the file's egress, a few dollars at most, asked first |
| Play-time fixes screened on Mark 3 | either | $0 on the Mac or $2 to $4 | 80 to 170 | 40,000 hands x 7 training tables a fix, table speed above; arena minutes; LBR6-wide-T 1 to 2 h (placeholder) |
| Memory layout, no-worse run | yes | $5 to $8 | 200 to 330 | 1,024M iterations about 1 h, arena minutes, the seven training tables paired (about 30 core-hours), LBR6 paired 1 to 2 h (placeholder), repeat |
| **S1a in all** | | **$5 to $22, central $12** | | |

Proposed caps: Mark 3's measurement $12; the memory layout's check $10 (it may run as step 0 of
S1b's job to save a boot).

**Memory.** Mark 3 5.9 GB (or mapped); the new layout on `six-lean` about 12 GB in training;
with limps (R1) about 83 to 95 GB in training (estimate: 11.9 GB x 7 to 8), and its strategy
file about 41 to 47 GB (2 bytes a slot), so with the export R1 may not fit 128 GB: planned on the
512 GB machine unless its calibration shows it fits.

**Gates.** Section 3: the memory layout on the no-worse bar; the play-time fixes as screens on
Mark 3, judged later inside S1b.

**Retraining.** Limps and the memory layout: yes (R1, any training winner of S1b, and the
no-worse run). Off-menu reading,
the off-tree rule, purification, range floors and preflop search: no (play-time).

**Risks.** Off-menu reading that helps against odd sizes can hurt where rare raises are strong
(G4: `stations`); range floors may lose a little against on-model play (the arena's no-worse
reading checks); preflop search may again lack power to show its effect; the layout's postflop
snapshots may differ from the full average enough to fail the no-worse bar.

**Alternatives.** Leave limps off the tree and rely on preflop search (Pluribus searched preflop
only with four or fewer players, so six-way limped pots stay mapped); 16-bit regrets instead of
the layout (`IDEAS.md`, Mark 7 note 4; unpublished at this scale); keep the full average and
rent the 512 GB machine.

**Abandon if.** A fix fails its screen, or leave-one-out removes it at S1b, and a diagnosis
shows no route (recorded, the setting stays off). The memory layout: if it fails the no-worse bar twice after diagnosis, S1b
runs on the 512 GB machine in today's layout (with a smaller widening).

**Established versus hypothesis.** Established: the measured losses and off-tree shares (6M file),
the tree sizes, Pluribus's design choices. Hypothesis: that these fixes recover a large part of
the held-out loss for the 1,024M file.

### 4.2 S1b.0: cheap controlled comparisons choose the first paid run

**Why** (the second outside review, adopted 2 Dec): the first paid run is not committed in
advance to a wider menu. Four candidates compete, each measured cheaply against the repaired
baseline R0 under the same rules, and the one with the best expected gain per dollar (2.10) gets
the money. This replaces the addendum's "the first paid strength run is a modestly wider bet
menu" (section 11, item 26).

| Candidate | What "cheap" means for it | Cost | How well it transfers to the full run |
| --- | --- | --- | --- |
| **(a) Repaired lean** (R1) | R0 is measured directly on the real file ($0). Limps and the memory layout: a lab-scale `six-lean` tree (9 to 20 buckets, so it fits this container) trained with and without limps at matched core-hours, then arena, the training tables and LBR6-wide-T | $0 | R0's play-time fixes: well (measured on Mark 3 itself). Limps: moderate (the lab tree has the same actions but coarse buckets) |
| **(b) Repaired lean plus search** | The multiway solver exists (Phase 8b); the agent around it and its seats are builds (the build list below). The census at $0 (Mark 3 against itself at blueprint speed: the share of hands reaching the flop, the share multiway, multiway decisions a hand by street) fixes (b)'s cost before ranking (4.5). EV loss of the searcher's decisions against the blueprint's on the spot bank ($0 here); a small arena match here at a low budget (1,000 to 2,000 deals at 1 s: only effects over about 20 bb/100 show); optionally a small cloud bench (8b's C1 shape, cut down) | $0, or $5 to $10 with the bench | The bank's EV loss: moderate (it covers the spots, not their frequency; weighted by how often each stratum occurs). The small arena: direct but low power. Possibly the cheapest big gain, but its evaluation is the costliest: every hand of every gate match runs the solver (4.3) |
| **(c) Repaired plus more bet sizes** | Three options, cheapest first: (i) the menu error on the spot bank (S0-min, item 5): what the extra sizes are worth at those spots if training reached them; (ii) short runs at equal compute on lab-bucket `six-lean`-sized trees with and without the extra sizes (here, or $2 to $5 on the cloud if the tree outgrows 15 GB); (iii) smaller games (3 players, 50bb) | $0 to $5 | (i) an upper bound, not what training delivers. (ii) at a small equal budget the bigger tree is further from converged, so the result leans against it; the stop rule's readings are reported for both. (iii) the weakest: sizes that matter change with stacks and player count |
| **(d) Repaired plus better card abstraction** | (i) the card-bucket error on the spot bank (S0.3's measure, pulled forward from S0-later): spots solved with the k200 buckets against exact hands in the current round, multiway spots apart (trade-off T1); (ii) short runs at lab scale with multiway-aware buckets | $0 to $5 | (i) moderate, as (c)(i). (ii) weak: a lab bucket change is not k200 to finer at full scale. Phase 5 found more buckets didn't show in LBR heads-up at 20bb (one training per arm, so can't tell as a configuration claim: `EVALUATION.md`, section 4), which lowers (d)'s prior |

**Equal compute** (the review): training candidates are compared at equal core-hours or dollars,
never at equal iterations, since a richer tree costs more per iteration.

**The reviewer's guess at the cheapest gains**, in order (opinion, not evidence): strategic bug
fixes, then the existing multiway search, then wider menus, then card abstraction, then neural
work. The comparisons test it.

**The selection rule** (decided, Kevin, 7 Dec 2026: as written here, with a transfer factor of
0.5 for lab-scale results; `runs/s1b/b_lab/pf/NEXT.md`). Every candidate is put on one yardstick,
and each part below is pre-registered before any comparison runs:

- **The statistic**: a lab-scale paired match of the candidate against a lab R0 at matched
  core-hours (a `six-lean`-shaped tree on lab buckets, with R0's play-time fixes), on the seven
  training tables and LBR6-wide-T, pooled; null: no gain; a one-sided p value. For (b), the
  searcher on the lab R0 against the lab R0 at a lab budget. Read with Benjamini-Hochberg at
  q = 0.10 (2.3).
- **Beside it, never deciding alone**: the bank's EV loss, weighted by how often each stratum
  occurs, on the same strata for every candidate.
- **A transfer factor**, a number: proposed 0.5 for every lab-scale result (the full-scale gain
  expected to be half the lab gain; an opinion until S1b measures one), 1.0 for what is measured
  on Mark 3 itself (R0's own fixes).
- **The cost**: the full run with its gate (4.3), by the cost models of 4.3 and 4.5.

For each survivor, expected gain = lab gain x transfer factor; the candidate with the highest
expected gain per dollar that clears the bar (2.10) is funded. If none clears it, the comparison
goes to Kevin with its numbers. Every candidate's result is reported, losers included.

**Before any paid S1b step**: S1b.0 writes down the winner's projected reading against B0, R0's
figure on the training tables (4.1, item 5) plus the winner's expected gain. If the projection is
under the edge S1b's table condition needs to pass half the time (about +1.5 bb/100 at its size),
it goes back to Kevin before any money is spent. The training tables are B0's own tuning tables,
so the projection leans pessimistic (hypothesis).

**The build list** (days are session days, estimates). (b)'s comparison and any searcher seat
need Phase 8b's S3c and S3d merged (#100, #105, with the limit, #122), S2's leaf tables (#91) or
rollouts, S4 (the `search6` agent, begun on branches) and S5 (its seat in `blueprint
table-match`, the bindings and `compare.py`): about 5 to 10 days, before S1b.0 ranks (b). Rake K1
in the bindings' `run_match` and `tools/b0_arena.py`: about 1 day, before S1b's K1 report. A
depth option for the six-max arena and table player, if they lack one (4.1, item 5): 1 to 2
days. PIR-1's parts (preflop search, 8b's S11; rollouts at two-player leaves; the re-solve
rules): about 5 to 8 days, before the search step, where PIR-1 is compared. LBR6 is S0-min's
item 3.

**Days and cost.** About 2 to 3 weeks of session time after S1a's builds, plus the build list
for (b); $0 to $20 in cloud, central $8 (counted against the $100).

### 4.3 S1b: the first paid run, on the winner

**Gate.** Whatever wins is judged by the S1b rows of section 3: against B0 in the arena and at the
held-out tables (the addendum's gate), on the equilibrium board, and by the exploiter condition,
then leave-one-out on the training side (2.9). Amended 3 Dec 2026 for Kevin's conditions on P
(`runs/s1b/AMENDMENT.md`): leave-one-out first, then the gate on the combination it leaves. If (b) wins, the searcher takes the seat in each
condition (after the build list, 4.2), and those conditions keep 5 bb/100.

**Full-run cost by winner** (section 3.1 has the sizes):

| Winner | Training | Gate and repeat | In all |
| --- | --- | --- | --- |
| (a) R1, repaired lean retrained | $16 to $72, central $34 (limps make the tree 7 to 8 times larger: 7 to 32 times `six-lean`'s 64 core-hours, the low end the size ratio, the high end Pluribus's rate; on the 512 GB machine unless the export fits 128 GB) | $13 to $27; doubling curve, leave-one-out and reports $5 to $15; calibration $4 to $10 | $38 to $124, central $67 |
| (b) Search on R0 | none; leaf tables $3 to $8, bench $7 to $15 | at 5 bb/100 (searcher among five R0 58,000 deals, among five B0 42,900, the held-out tables 197,000 hands, each with its repeat): about $31 to $166, central $85, by 4.5's cost model with Mark 3's census; at 10 bb/100, a quarter of that | about $40 to $190, central $100, at 5 bb/100 (over the $100 with the items before it, unless Kevin approves more); about $20 to $65, central $40, at 10 bb/100. AIVAT alone doesn't bring it inside: the tables aren't AIVAT figures |
| (c) More bet sizes | the plan below | | $44 to $197, central $89 |
| (d) Better card abstraction | $15 to $100, central $45 (finer or multiway buckets multiply the postflop information sets; clustering $2 to $5; a rough range, redone from its own calibration) | $13 to $27; curve and reports $5 to $15; calibration $4 to $10 | $37 to $152, central $78 |

#### If (c), more bet sizes, wins: the plan

**The change.** A new six-max blueprint on the repaired tree (limps, the memory layout) with a
modestly wider menu: sizes added where S0-min's EV-loss analysis says the menu loses most, at
most doubling `six-lean`'s tree before limps (examples measured here: a second open size
multiplies the tree by 1.9; one more two-player postflop size adds 2% to 9%). The play-time
fixes that survived S1a's screens are on. The menu is fixed in S1b's pre-registration after
S0-min and S1a report, never during the run.

**Research behind it.** Phase 5 here: more sizes lowered LBR (established, at 20bb: three
independent pairs of runs agree); more buckets didn't show (one training per arm: can't tell,
`EVALUATION.md`, section 4). Pluribus used 1 to 14 sizes, the most preflop (its 665M action sequences against
`six-lean`'s 14.7M). Libratus's self-improvement added sizes where opponents found holes (Brown
and Sandholm, Science 2018).

**Sub-steps.** (1) The free check (section 8): the miniature training smoke test, the lab-scale
comparison with the current best, and limps and the wider menu each left out at lab scale
(2.9). (2) The pre-registration states the expected gain per dollar and its basis (2.10). (3) A
calibration run: train to the first stop-rule reading, measure speed and memory, write the full
run's cost. (4) The full run to the stop rule (change of the average strategy between doublings
at most 0.08, Phase 8's rule), or to the doubling where the next one's expected gain per dollar
falls below the bar (2.10), whichever comes first; each doubling's file is played against the one
before in a small paired match, plus the training tables and LBR6-wide-T, to draw the curve. (5)
The gate and its repeat (section 3), then leave-one-out of the play-time fixes on the training
side (2.9). (6) Reported: fresh development tables, one match under rake K1, the other boards, the
leaderboard row (PIR-1 at the search step).

**Cost.**

| Part | Estimate | Core-hours | How estimated |
| --- | --- | --- | --- |
| Calibration | $4 to $10 | 64 to 160, plus boot, export and checks | 1 to 2.5 h of training on the 512 GB machine ($2.25 an hour) to the first stop-rule reading |
| Training to the stop rule | $22 to $145, central $56 | 640 to 4,150, central 1,600 | `six-lean` took about 64 core-hours to its stop stage; the repaired tree has 10 to 15 times the information sets (limps 7 to 8, the widening 1.3 to 2). Low: the size ratio, 10 times the work. Central: 25 times (the ratio's middle, times about 2 for the states an iteration visits). High: Pluribus's rate (12,400 core-hours for about 45 times `six-lean`'s action sequences, about 4.3 times our work per unit of size) on 15 times the size, 65 times. Pluribus's rate overpredicts `six-lean` itself (276 core-hours by action sequences, 441 by Phase 8's W2, against 64 measured), so it is the high end, not the centre. On the 512 GB machine, $0.035 a core-hour |
| Gate and repeat | $13 to $27, central $18 | 520 to 1,060 | B0 arena 2 x 268,000 deals at 2 bb/100 (G4's 10,000-deal matches took 138 to 343 s on 16 processes; the file mapped in every process, at a speed still to be measured), held-out tables 2 x 1,230,000 hands (68 to 105 core-hours each), exploiters 4 to 8 machine-hours (a placeholder until the pilot); the arena among five Mark 3 at 1 bb/100 takes minutes |
| Doubling curve, leave-one-out, fresh development tables, the K1 report | $5 to $15, central $8 | 200 to 600 | at each doubling a small paired arena match plus the training tables and LBR6-wide-T (about $1.50 each); up to three play-time fixes left out on the training tables, LBR6-wide-T and the arena, pilot-sized; fresh development tables (about $2); one B0 arena match under K1 |
| **S1b in all** | **$44 to $197, central $89** (the calibration's training is kept and counts toward the full run) | | |

Proposed: calibration cap **$10**; the full run's cap set from the calibration's measured speed
and sent to Kevin before it launches (as Phase 8 did), central about $56, after the running total
is recomputed from the calibration (section 12): at the central estimate the counted items now
pass the $100.

**Memory.** About 83 to 190 GB in training in the new layout (estimate), so the c4a-highmem-64
(512 GB) unless the calibration shows it fits 128 GB. The strategy file about 59 to 88 GB (2
bytes a slot, 10 to 15 times Mark 3's slots; Phase 8's sizing table), memory-mapped in play and
in every gate process (G4's arena gave each of its 16 processes its own copy).

**Gates.** Section 3, S1b rows. Coverage: section 9.

**Retraining.** This is the retraining. Phase 8b's two-player leaf tables (21.8 GB for
`six-lean`) must be rebuilt for S1b's two-player turn starts (about 1.5 to 3 times as many), or
replaced by rollouts.

**Risks.** The widening is placed by a minimal EV-loss analysis whose multiway references are
rough (T25); the tree is bigger than estimated (the calibration catches it before the full run); the blueprint
still loses to B0 at the tables (S0-min's item 7 and S1b.0's projection check this before money,
4.2), if most of the loss is strategy against exploitable bots rather than reading (G4's diagnosis points that way for three quarters of the 6M file's loss), which a
better equilibrium approximation may not fix. Opinion, not evidence: Kevin's discussion
considered that possible.

**Alternatives.** `six-rich` as planned on 29 Nov (72 GB in the new layout, without limps);
training `six-lean` longer (the 2,048M and 4,096M files exist, Phase 8 Check 1); opponent
adaptation earlier (L3) if S0-min's item 7 shows most of the loss is strategy against
exploitable bots (the trigger, 4.0).

**Abandon if.** The free check loses clearly (pooled z below -2 on the tuning tables, or below
-2.5 on any one) or shows a systematic problem: stop before paying, report. The calibration's
projected full cost is over twice the central estimate: back to Kevin. The gate fails: no
promotion; the diagnosis decides between a different menu (a new pre-registration) and moving
effort to search (4.5) or adaptation (L3).

**Established versus hypothesis.** Established: tree sizes, training speeds, Phase 5's sizes
result at 20bb. Hypothesis: that the repaired, wider tree turns the held-out loss into a win
against B0.

#### If (a), (b) or (d) wins

- **(a)**: R1 is trained by the (c) plan's steps (free check with the smoke test, calibration,
  full run to the stop rule or the gain-per-dollar stop, gate, leave-one-out) on the lean menu
  with limps. Its memory in training (83 to 95 GB in the new layout, estimate) fits 128 GB, but
  exporting its 41 to 47 GB file beside it may not: planned on the 512 GB machine unless the
  calibration shows the export fits.
- **(b)**: the search plan of 4.5 on R0's blueprint, with the first paid run's gate (above). The
  gate's size (5 or 10 bb/100) and whether to wait for AIVAT go to Kevin (question 29).
- **(d)**: the (c) plan's steps with new buckets in place of new sizes; the buckets are built
  first (clustering on the cloud, $2 to $5) and checked on the bank before training.

**Abandon if** (any winner): the free check loses clearly or shows a systematic problem; the
calibration projects a cost over twice the estimate; or the gate fails. Then the next candidate
by gain per dollar is considered, with Kevin.

### 4.4 Statistical efficiency (S0-later, after the first paid run)

The review's order: once the first paid run is judged, make evaluation cheaper and sharper
before scaling. This is S0-later (4.0): the six-max AIVAT repair (about halves every arena's
deals once it passes), the learned exploiter ABR6, the full EV-loss tools, the six boards in
full, the out-of-distribution sets, and the keep-or-revert check on small games. Mostly $0;
paid parts about $8 central (4.0). Beside it at $0: the development set's first rotation (2.6).

### 4.5 Scaling the winners: search on the S1b blueprint

**Which winners scale, in what order.** After the first paid run, each candidate that cleared the
bar in 4.2 but wasn't funded, and each next doubling of the winner, competes again on gain per
dollar (2.10), with the cheap comparisons rerun against the new baseline. Search on the S1b
blueprint is expected to be the main one (hypothesis; Pluribus's and Phase 7's experience), and
is planned below. If (b) won S1b.0, this section is the first paid run itself, on R0's blueprint.

**The change.** Phase 8b's search on the S1b blueprint, with these settled by S0's measurements
and approved before the gate: every postflop decision searched; two-player pots by Phase 7's
search (leaf tables or rollouts); multiway pots by 8b's batched Linear MCCFR (the solver merged:
#95, #98, #112; the depth rule, continuations, re-solving and the limit open: #100, #105, #122;
the agent and its seats in the build list, 4.2); multiway turns depth-limited (a leaf at the river's card:
a three-way turn to the end of the hand doesn't converge in time, established in `turn_rate.md`,
and the depth-limited turn does far better, below);
range floors and preflop search if their lab screens passed (S1a); the keep-or-revert check
only if S0.4 shows it valid for this search.

**What 30 s on 28 cores buys** (from `turn_rate.md`'s single-thread speeds and 4-thread
efficiencies held at 28 threads, so optimistic): a three-way river on R1 about 81M iterations,
about 0.35% of the pot from equilibrium; a three-way turn to the end of the hand on T1 about 15M
to 19M iterations, still about 35% of the pot; on T3 about 36M, about 10%.

**The depth-limited turn** (Phase 8b, $0; Fred's report of 2 Dec, write-up in PR #121,
`runs/phase8b/turn_limited.md`, not yet merged; its figures match those below). A three-way turn cut at the river's
card, with leaf values from rollouts of four continuation strategies through a stand-in
blueprint. At 30 s on 28 cores (assuming the 89% to 92% 4-thread efficiency holds): T3 about 1.7%
of the pot from equilibrium, T1 about 4.2% (6.3% if efficiency falls to 50%). At 8 s on 16
threads: T3 5.1%, T1 16%. A limited iteration costs 3.7 to 4.7 times one played to the end (the
rollouts). Caveats: this is the distance from equilibrium of the cut-down game, not of the full
game, so it says nothing about how good the leaf values are (that is the bank's EV loss, S0);
four-way turns are not measured; the stand-in blueprint is small, so the rollout cost on Mark 3 or
S1b's file is unknown.

**The budget and its cost (a question for Kevin, question 35).** Proposed: the gate's budget is
a fixed iteration count for each kind of decision (street and players in the pot), set by the
budgets study so that the slowest kind takes 5 s on 28 cores (140 core-seconds of work): counts,
not time, so matches repeat exactly (D12). Multiway flops and turns are expected to spend their
whole count, since they don't converge in 5 s (above); rivers stop at a smaller count. One cost
model is used throughout, Phase 8b's (its README, 2.4): core-seconds a deal (six hands, the
searcher in each seat once) = 6 x f x ((1 - m) x c2 + m x cm), with f the share of the
searcher's hands that reach the flop, m the share of those that are multiway, c2 and cm the cost
of a two-player and a multiway postflop hand (c2 from Phase 7: 9 to 19).

**f and m are measured** (Mark 3's census, 4 Dec 2026, on Kevin's Mac at $0;
`runs/s1b/b_lab/CENSUS_MAC.md`). Mark 3 with `read=never-all-in` in all six seats, 200,000
deals on seed 1,301,521, gave f 0.187 and m 0.128, with 0.273 multiway postflop decisions a
hand. They replace the guesses (f 0.20 to
0.30, m 0.2 to 0.4), which they sit under. That is about 1.9 multiway decisions for each
multiway postflop hand a seat plays, inside the central row's "one to two". c2 and cm are still
estimates, and the rows below differ only in them.
- The census plays Mark 3 with R0's read rule but not its purification (P). Purifying can
  change how often hands reach the flop.
- The searcher among five B0 and at the tables meets other players, and f and m there are
  unmeasured. The tables keep 8b's ratio below.

| At the 5 s budget | f | m | c2 | cm | Core-seconds a deal |
| --- | ---: | ---: | ---: | ---: | ---: |
| Low (8b's central: multiway decisions stop well under the cap) | 0.187 | 0.128 | 9 | 40 | about 15 |
| Central (one to two multiway decisions a hand at the full count) | 0.187 | 0.128 | 12 | 200 | about 40 |
| High (three at the full count) | 0.187 | 0.128 | 19 | 420 | about 79 |

With the guessed f and m the three rows were about 18, 100 and 320 core-seconds a deal. Every
cost below uses the measured f and m.

At the tables, a hand costs about 1.7 times a sixth of a deal (8b's ratio, looser bots): about 11
core-seconds (4 to 22). At 30 s on every multiway decision (cm about 1,260 at the central) a deal
costs about 190 core-seconds, so a gate match of 58,000 deals would cost about 3,100 core-hours,
about $75, and its repeat as much. The census's split by street is on Kevin's Mac, for the
budgets study.
Proposed: the gate match at the 5 s budget, PIR at the same budget; the 30 s point measured by EV
loss on the bank at every budget in Kevin's list, plus one reported match at 30 s of 4,000 deals
(MDE about 19 bb/100 plain).

**Research behind it.** Pluribus's search (Brown and Sandholm, Science 2019, and its supplement):
depth-limited search with four continuation strategies at leaves, unsafe, final iteration played;
Modicum (Brown, Sandholm and Amos, arXiv 1805.08195): depth-limited solving; Phase 7 here (+20.9
bb/100 heads-up over the blueprint). Li and Huang (arXiv 2611.25981) for the keep-or-revert
check's limits.

**Sub-steps.** The free check; the pre-registration with its expected gain per dollar (2.10:
from the free check and the bench; at the proposed bar, search's central estimate sits on the
line, so the number goes to Kevin); a build and bench step (8b's C1 shape: census, budgets study,
bench, pilot) on the cloud; the gate; the repeat; leave-one-out of the search components (2.9);
reported comparisons (the development tables, PIR-1 with its parts from the build list, the 30 s
match, rake K1, search against its blueprint under every exploiter, by players in the pot).

**Cost.**

| Part | Estimate | Core-hours | How estimated |
| --- | --- | --- | --- |
| Two-player leaf tables for S1b (or none, with rollouts) | $3 to $8 | 125 to 330 | 8b: 21.8 GB for 8,510 starts in 1 to 2.5 h; 1.5 to 3 times the starts |
| Build and bench (census, budgets, bench, pilot) | $7 to $15 | 290 to 625 | 8b's C1: 2.8 to 7.5 h |
| Gate at the 5 s budget, 58,000 deals plain (29,000 on AIVAT) | $6 to $31, central $16 | 230 to 1,270, central 650 | the cost model above: 15 to 79, central about 40 core-seconds a deal |
| Development tables (reported, 49,300 hands, sized for 10 bb/100) and the exploiters | $5 to $19, central $9 | 190 to 780 | the tables 55 to 305, central 155 core-hours (the model above); the exploiters from the pilot (8b guessed about 40 thread-seconds a hand for LBR6 against searchers) |
| Repeat | $6 to $31, central $16 | 230 to 1,270 | the gate's match again |
| PIR-1 on the same deals (8,000 deals, reported), the 30 s match (4,000 deals), EV-loss curves on the bank | $7 to $20, central $12 | 280 to 820 | at the central: PIR's match about 90 core-hours ($2), the 30 s match about 210 ($5), the curves about $5 |
| Leave-one-out (2.9): two-player search, multiway search, range floors, preflop search | $12 to $31, central $16 (about $8 on AIVAT) | 490 to 1,280 | hypothesis: each paired leave-one-out match needs a quarter to a half of the gate's deals, so the four together cost about one gate match; the pilot measures it |
| **Search on the S1b blueprint in all** | **$45 to $155, central $85 on the plain figure; about $60 if AIVAT passes** (before Mark 3's census: $55 to $490, central $180) | | |

**Correction (3 Dec 2026, the S4/S5 worker; the table is kept as written).** The leaf row's
"21.8 GB for 8,510 starts" counts distinct start states. The build makes one table per node of
the table tree: 45,999 on Mark 3's tree, 117.8 GB at 16 lanes in f32, and too large for the
128 GB machine in play (`runs/phase8b/README.md`, 2.1 and 2.2, their corrections). At the
row's cost a walk, its core-hours and cost are 5.4 times as large; the lab build suggests a
walk may cost less at k200, which isn't measured. The choice of tables (per node, fewer lanes,
f16, one per start state, or rollouts) goes to Kevin first.

AIVAT, once it passes, about halves the matches; A2's sequential looks (adopted by Kevin 3 Dec
2026, 2.1) cut the expected deals by 4% at the edge a gate is sized for (6% with the futility
stop) and by about half at three times it.

**Memory.** About 29 GB a hand for `six-lean` (8b), more with S1b's larger file and tables: about
40 to 70 GB (estimate) with tables, less with rollouts or memory mapping. The 128 GB machine.

**Gates.** Section 3, search rows.

**Retraining.** Leaf tables for S1b (or rollouts). The blueprint is not retrained.

**Risks.** Multiway flops and four-way turns may not converge well even depth-limited (three-way
turns do, within the cut-down game, above); leaf values from
four biased continuations may be poor in multiway pots; the gate edge of 5 bb/100 may be larger
than search's real gain at six-max (8b guessed +3 to +10, opinion; a self-reported project,
NexusGTO 2026, not peer reviewed, reported +5.73 with a 95% interval of 2.74 to 8.72); search can
make an agent more exploitable (S0.4 measures it).

**Alternatives.** Two-player search only (8b's V1, guessed +2 to +4 bb/100); search at the river
only in multiway pots; knowledge-limited or opponent-limited subgames (`IDEAS.md` C2); value
networks at multiway leaves (later, L1).

**Abandon if.** The free check loses clearly or shows a systematic problem; the bench shows
multiway solves at the gate budget no better than the blueprint on the bank's EV loss (then the
gate agent is two-player search only, as 8b's registered fallback); leave-one-out removes
multiway search (the same fallback); the expected gain per dollar after the bench is below the
bar (back to Kevin before the gate); the gate fails twice on fresh pre-registrations with a point
estimate at or below 0.

**Established versus hypothesis.** Established: heads-up search's gain here; the measured
convergence rates; Pluribus's published design and its result against professionals.
Hypothesis: that multiway search gains at six-max on our blueprint, and at a 5 s budget.

## 5. The neural ladder (parallel, about $0) and the later steps

### 5.0 Rules for the whole ladder

- **Money**: effort, not cash. Runs on the 4-core container and other local machines only. No
  neural spending until an arm clears N3 and Kevin approves (his addendum, unchanged by PART 3).
  ABR6 (S0-later, $2 to $10) is a measuring tool trained by reinforcement learning, not an arm:
  proposed as outside this rule, with Kevin's yes (question 36).
  Effort between the tracks shifts with evidence (Kevin).
- **Arms** (Kevin's decisions):
  - **(a) self-play reinforcement learning with a league**: well-tuned PPO (Schulman et al.,
    arXiv 1707.06347) or MMD, magnetic mirror descent (Sokota et al., ICLR 2023, arXiv
    2206.05825), against a pool of past checkpoints and exploiters.
  - **(b) soft-label distillation of the tabular search, then RL fine-tuning**: a network trained
    to match our own search agent's action probabilities on states it reaches (our own labels,
    which rule 3 allows), then fine-tuned with (a) so it can pass its teacher. Teacher error and
    student error are measured apart (S0.3).
  - **(c) Deep CFR** (Brown et al., arXiv 1811.00164) **or ESCHER** (McAleer et al., ICLR 2023,
    arXiv 2206.04122), low priority, small rungs only.
- **Why (a) is the main RL method.** Rudolph, Lichtle, ..., Farina, Vinitsky and Sokota
  ("Reevaluating Policy Gradient Methods for Imperfect-Information Games", ICLR 2026, arXiv
  2502.08938) tuned every method equally (50 configurations, 10M steps, 3 seeds, the best 5 again
  on 10 fresh seeds) on five games where exact exploitability can be computed, and found that
  the fictitious-play, double-oracle and CFR-based methods (NFSP, PSRO, ESCHER) did not
  outperform generic policy gradient (PPO, PPG, MMD); R-NaD sometimes came close but usually
  trailed. **Its limits**: the games are Liar's Dice, Dark Hex, Phantom Tic-Tac-Toe and two
  variants, not poker; every method was still improving at 10M steps; the authors don't claim
  proof. N0 checks whether the finding holds on poker's small games.
- **Practice** (Kevin): standard stability practice (gradient clipping, entropy and value-loss
  monitoring, checkpoints kept); 3 seeds at small scale; one independent replication (a fresh
  session implementing from the written spec, not the first session's code) of any architecture
  before a strong claim; each rung time-boxed.
- **Network architecture** (Kevin, PART 3): "small transformer" was a default, not a tested
  choice. At N1 and again at N3, a plain feed-forward network and a small transformer are
  compared at equal training cost (core-hours) before either is committed to. The comparison is a
  screen (2.3); the loser stays an option.
- **Training-data quality gate** (Kevin; the limit proposed): no network trains on labels whose
  spot-checked error against long reference solves is above a limit set in advance. Proposed: 200
  labels drawn at random from each data set before training, each checked against a long
  reference solve (S0.3's tools); the mean error at most 1% of the pot on two-player spots and at
  most 3% on multiway spots. Where the reference's own teacher error is over half the limit the
  check reads "not resolved", and the data can't pass on those spots. It applies to arm (b)'s
  distillation labels and to L1's value-network targets.
- **Checkpoints and resume** (Kevin): neural training jobs save and resume from checkpoints the
  way `tools/cloud` jobs do on Spot machines; each rung's first run is stopped and resumed once on
  purpose to test it.
- **Inputs**: stack behind is an input to every network; uneven stacks appear in the
  out-of-distribution tests, and training on them waits (Kevin).
- **What a rung decides.** N0 to N2 are correctness gates, never used to drop an arm for
  inefficiency; N3 may weigh efficiency (Kevin).
- **Stopping rules** (Kevin's clarification 4; numbers proposed). After a diagnosis (section 2.8),
  an experiment may stop only for:
  1. **failure to show correctness**: not reaching the rung's pre-set target;
  2. **instability**, by tests fixed in advance: *divergence* (the measure worse than its best
     checkpoint by over 50% at two checkpoints in a row, in 2 of 3 seeds, or any NaN);
     *collapse* (policy entropy under 5% of its starting value while the measure is above 3
     times its target); *cycling* (over the last four checkpoints the measure swings by more
     than 30% of its mean with no downward trend);
  3. **insufficient progress within its budget**: the stall rule of section 2.8 at its last
     checkpoint, with its dollar and time budget spent.
- **How a stop is recorded**: (a) implementation failure (a bug, tuning, hyperparameters; the arm
  stays eligible), the default; or (b) fundamental unsuitability, only when the diagnosis shows
  the limit persists across reasonable implementations and budgets.

### 5.1 N0: Kuhn (2 and 3 players) and Leduc (2 and 3 players)

- **Change**: the three arms on `toygames`, scored by the exact exploitability the `cfr` crate
  computes (NashConv divided by the number of players, OpenSpiel's definition).
- **Targets** (proposed; tabular figures from `engine/crates/cfr/README.md`):

  | Game | Target exploitability | Tabular ES-MCCFR for scale |
  | --- | ---: | --- |
  | Kuhn, 2 players | 0.005 | 5.4e-4 at 2M iterations |
  | Kuhn, 3 players | 0.01 | 8.6e-3 at 10^4, 5.3e-4 at 10^7 |
  | Leduc, 2 players | 0.10 | 8.2e-2 at 10^5, 2.0e-2 at 10^6 (the uniform policy: 2.37) |
  | Leduc, 3 players | 5 times tabular ES-MCCFR at 10^7 iterations | not in the repository yet; measured at $0 before approval |

- **Budget** (proposed): per arm and seed, Kuhn 4 core-hours, Leduc 2-player 40, Leduc 3-player
  100; about 430 core-hours per arm for 3 seeds, about 4.5 days of the 4-core container. Time box:
  three weeks of session time for N0 in all.
- **Gate**: the median of 3 seeds under the target at the end of the budget, no instability flag.
- **Memory**: tiny. **Retraining**: n/a. **Cost**: $0.
- **Risks**: hyperparameters found here don't carry up. **Alternatives**: OpenSpiel's own
  implementations as black-box references (Apache 2.0, used only to cross-check numbers).
- **Established**: the tabular figures; PPO and MMD as methods. **Hypothesis**: that tuned policy
  gradient also does as well as the others on poker's small games.

### 5.2 N1: heads-up short stacks

- **Change**: the arms on heads-up No-Limit at 20bb (and 10bb), a small menu (Phase 5's menus).
- **References**: a tabular blueprint of the same game and menu (Phase 5's machinery, minutes to
  train here), LBR `fcpa14` and `b56_14`; the push-or-fold equilibrium (`app/solver/pushfold.py`)
  only for the restricted push-or-fold game, since short stacks with a full menu are a
  different game strategically (Kevin).
- **Gate** (proposed): in the push-or-fold game, exact exploitability at most 5 mbb a hand; in the
  full game, head to head against the tabular blueprint (duplicate, 200,000 hands) with the lower
  97.5% bound above -10 bb/100, and the exploiter condition of 2.2 against the tabular blueprint
  (Te from the pilot).
- **Architecture comparison** (Kevin): each arm as a feed-forward network and as a small
  transformer at equal training cost; the form that reaches the target with fewer core-hours (or,
  if neither does, the lower exploitability at the budget) goes on to N1b and N2.
- **Budget**: about 300 core-hours an arm, form and seed (proposed). **Cost**: $0.

### 5.3 N1b: heads-up 100bb, small menu

- The same shape at 100bb with a small menu, against a tabular blueprint of that game (Phase 5's
  100bb check built these). Budget about 600 core-hours an arm and seed (proposed). $0.

### 5.4 N2: three players

- Three seats, 50bb, a small menu, on the table game (`TableGame` takes 3 seats). Reference: a
  tabular 3-player blueprint at equal core-hours, LBR6 and LBR6-wide at 3 players. Gate as N1
  (head to head, one arm among two tabular copies with seats rotated; exploiter condition).
  Budget about 1,000 core-hours an arm and seed (proposed). $0.

### 5.5 N3: simplified six-max

- **Change**: six seats, 100bb, a small menu for the arm's own bets, realistic multiway pots,
  and opponents that bet off the menu (the training tables' bots, LBR6-wide).
- **Reference**: a tabular six-max blueprint of the same game, with S1a's fixes, trained at the
  same core-hours (lab-sized buckets).
- **Clears the rung** (proposed): beats the tabular reference by 2.5 SE (one arm among five
  references, duplicate; and on the training tables pooled), the exploiter condition, both
  repeated on fresh seeds. Efficiency counts here: strength per core-hour is reported against
  the reference's.
- **Architecture comparison again** (Kevin): feed-forward against small transformer at equal
  training cost, with arm (a), before either is committed to for any paid work; the other arms run
  in the winning form.
- **Budget**: about 3,000 core-hours an arm (proposed), about a month of the 4-core container,
  plus about 3,000 for the comparison's second form; time box eight weeks. $0. If that is too slow to be useful, the question of a small paid N3 goes
  to Kevin (not proposed now).
- **After N3**: paid full six-max neural training only if an arm clears N3 and Kevin approves,
  with its own plan, cap and the four safeguards.
- **Risks** (whole ladder): small-scale results may not transfer; multiplayer RL has no
  convergence guarantee; CPU-only training is slow. **Alternatives**: AlphaHoldem-style
  end-to-end RL (Zhao et al., AAAI 2022; heads-up only); ReBeL-style search with learned values
  (L1, L2). **Established**: none of this at six-max in the literature we checked.
  **Hypothesis**: a neural arm can match a tabular blueprint at equal compute in six-max.

### 5.5b The rungs' fields at a glance

| Field | N0 | N1 and N1b | N2 | N3 |
| --- | --- | --- | --- | --- |
| Change | The three arms on Kuhn and Leduc, 2 and 3 players | Heads-up 20bb (10bb), then 100bb, small menus | Three players, 50bb, small menu | Six players, 100bb, multiway pots, off-menu bets |
| Research | Rudolph et al. 2026 (not poker); MMD; ESCHER; Deep CFR | as N0; Phase 5's tabular games and LBR | as N0; `TableGame` | as N0; Pluribus's tabular design as the reference |
| Sub-steps | Tabular references measured; each arm on each game, 3 seeds, 3 or more checkpoints; the stop rules | Tabular references trained; arms, each feed-forward and small transformer at equal cost; push-or-fold check; head to head; LBR | Tabular reference; arms; head to head; LBR6 | Tabular reference at equal core-hours; feed-forward against small transformer with arm (a); arms; arena and training tables; exploiters; repeat; independent replication of the arm that clears |
| Cost | $0; about 430 core-hours an arm (3 seeds), local | $0; about 1,800 (N1, both forms) and 1,800 (N1b) core-hours an arm (3 seeds), local | $0; about 3,000 an arm (3 seeds), local | $0; about 3,000 an arm, plus about 3,000 for the comparison, local |
| How estimated | Tabular speeds in `cfr/README.md` times an assumed 100 to 1,000 times slower network update | Phase 5's 20bb game (1.1M information sets) trained in minutes; networks assumed 100 times slower | proportional to the tree | a month of the 4-core container, the time box |
| Memory | under 1 GB | under 4 GB | under 8 GB | under 12 GB (fits the container) |
| Gate (correctness unless said) | Exploitability targets, 5.1 | 5.2, 5.3 | 5.4 | Clears the rung: 2.5 SE over the tabular reference, exploiter condition, repeat |
| Retraining | n/a | n/a | n/a | n/a |
| Risks | Toy-game tuning doesn't carry up | Short stacks differ strategically from deep ones | No exact exploitability: LBR6 is approximate | Too slow at $0 to be informative; small-scale results may not transfer |
| Alternatives | OpenSpiel's implementations to cross-check numbers | the push-or-fold game alone (too narrow) | skip to N3 (loses a correctness check) | a small paid N3, only if Kevin asks |
| Abandon if | Only by 5.0's stopping rules; never for inefficiency | the same | the same | 5.0's rules; efficiency may count here |
| Established or hypothesis | Established: exact exploitability; Rudolph et al.'s result on other games. Hypothesis: it holds on poker toys | Hypothesis | Hypothesis | Hypothesis; nothing published at six-max that we found |

### 5.6 L1: search with learned parts

- **Change**, each its own pre-registration, in this order: value networks at two-player leaves
  (DeepStack, Moravcik et al., arXiv 1701.01724; Supremus, Zarick et al., arXiv 2007.10442;
  Phase 9's networks retrained for six-max two-player pots at 100bb with dead chips);
  policy-network rollouts at multiway leaves; selective search (search only where the EV-loss
  log says it pays); dynamic search menus (RL-CFR, Li, Fang and Huang, ICML 2024, arXiv
  2403.04344).
- **Evidence first**: Phase 9 Stage 1's offline check (O1, network against the leaf tables on
  exact solves) is the first data point for the value-network part. Every network's training
  data passes the quality gate of 5.0 first.
- **Cost**: $100 to $400, central $200 (Phase 9's measured data cost: about $0.26 per 1,000 turn
  solves on the cloud machine; Stage 1 about $23). **Memory**: networks of MBs replace leaf
  tables of tens of GBs (good for the Mac). **Gates**: strength parts on the promotion standard;
  time savers on the no-worse bar. **Abandon if**: the offline check fails twice after diagnosis,
  or the gate fails with a point estimate at or below 0.
- **Established**: value networks behind the best published heads-up results (Supremus,
  DeepStack); Modicum found a small network worse than its rollouts (11 ± 10 mbb/g). Hypothesis:
  they help in six-max two-player pots.

### 5.7 L2: expert iteration, only if L1 gains

- Search improves the network's targets and the network improves search, in a loop (Anthony,
  Tian and Barber, arXiv 1705.08439; ReBeL, Brown et al., arXiv 2007.13544; Student of Games,
  Schmid et al., arXiv 2112.03178). Likely GPUs; $200 to $1,000, back to Kevin with a measured
  price. Abandon if two cycles bring no gain at 2.5 SE.

### 5.8 L3: opponent adaptation, gated on its own

- Phase 10's opponent model (F2, built; M1 and N1 provisional) with restricted or data-biased
  responses (Johanson et al. 2007 and 2009) and safe exploitation (Ganzfried and Sandholm, 2015),
  inside search.
- **Gate** (Kevin's shape, numbers proposed): gains against imperfect bots (development tables
  pooled, z ≥ 2.5) **and** no worse against equilibrium agents (x - 2.5 SE > -2.0 bb/100 against
  the incumbent's field and PIR), each repeated. Rule 4: our own bots only, until Kevin names an
  environment that authorizes notes on real players.
- **Cost**: $50 to $150, central $80 (Phase 10's heads-up estimates as the scale).

### 5.9 L4: final validation

- Everything at once on fresh seeds, the sealed set opened for the first time. **The success
  criteria as numbers** (proposed):
  1. **Beats PIR at matched scale**: z ≥ 2.5 paired against common fields (the incumbent's
     blueprint field, the development tables), head to head reported; repeated.
  2. **Robust against independently built opponents**: on the sealed set and the
     out-of-distribution sets, the edge over PIR has the same sign as on the development set in
     every table family, and no family is below z = -2.5.
  3. **Low measured exploitability**: every exploiter's value with its SE; the exploiter
     condition against PIR. Reported as evidence, never as proof.
  4. **Heads-up benchmarks for shared parts**: Slumbot not behind (z above -2.5, Phase 7's bar),
     GTO Wizard Benchmark reported.
- **Havoc**, optional: Shapira, Rom, Shabtai and Katz, "Team of Rivals: Hierarchical Deep
  Reinforcement Learning and Behavior Cloning for Multiplayer Poker", AAMAS 2026. Eight
  specialists behavior-cloned from individual human players in the public 10,000-hand Pluribus
  dataset, and a recurrent master policy that picks one at each decision; evaluated in average
  winnings per game against a behavior clone of Pluribus (not Pluribus) and small pools, not in
  bb/100 with AIVAT. The code (github.com/AvishagShapi/HAVOC) states no license (checked 2 Dec
  2026), which by default grants no permission to copy or run it. Use: at most an extra held-out
  opponent, run offline as a black box, never trained on, never a stand-in for Pluribus, after
  LBR6. Using a human-cloned bot only as an opponent is an observation, which rule 3 allows; it
  never labels our play. Whether to ask the authors for a license is Kevin's call.
- **Cost**: $50 to $150, central $100.

### 5.10 L5: deployment, its own track

- Kevin's 8 GB Mac and short time limits: memory-mapped files (A4, built), smaller strategy files,
  a distilled policy (`IDEAS.md` B5), Phase 8b's anytime search under a hard time limit. Judged
  on the no-worse bar against the research agent at the deployment budget, and on the
  leaderboard's cost columns. Rule 4: the app plays offline, or only where a platform explicitly
  authorizes it. Cost $0 to $20.
- **Deployment time limits live here** (Kevin, 3 Dec 2026; 2.12): Phase 8b's 10 s hard limit and
  any other per-decision deadline come back as L5's requirements when the roadmap reaches this
  stage, with their budget, machine and conditions set by Kevin then. The latency harness (the
  guard and its fallback, the decision sets, the load conditions) is the tool for it. Until
  then, decision speed is reported (2.12), never a gate.

### 5.11 The later steps' fields at a glance

| Field | L1 learned parts | L2 expert iteration | L3 adaptation | L4 final validation | L5 deployment |
| --- | --- | --- | --- | --- | --- |
| Cost, $ | $100 to $400 | $200 to $1,000 | $50 to $150 | $50 to $150 | $0 to $20 |
| Core-hours (at $0.024) | about 4,000 to 17,000 | GPU likely; priced from L1 | 2,000 to 6,000 | 2,000 to 6,000 | local |
| How estimated | Phase 9's measured data and training cost scaled to six-max two-player pots | Supremus-scale data cost (Phase 9, section 6: about $300 to $1,000 on GPUs) | Phase 10's heads-up E steps | the search gate's match cost at a smaller N, plus every exploiter | Mac benches |
| Memory | networks of MBs; leaf tables dropped | GPU memory | the model's store, at most 7.4 MB a table (Phase 10, M2) | as the search agent | 8 GB Mac |
| Retraining | networks for six-max two-player pots; blueprint unchanged | the networks, repeatedly | none to the blueprint | none | smaller files or a distilled policy |
| Risks | networks lose to simpler leaves (Modicum's experience) | cost; instability | over-fitting to our bots | the sealed set leaks earlier | speed on the Mac |
| Alternatives | finer card buckets for the leaf tables | none planned | a portfolio of restricted-response blueprints (Phase 10's X6) | none | B0 in the app |
| Abandon if | offline check fails twice after diagnosis | two cycles without a 2.5 SE gain | no gain at z 2.5, or worse than the no-worse bar against equilibrium agents | n/a | no agent passes the no-worse bar at the deployment budget |
| Established or hypothesis | Established heads-up (DeepStack, Supremus); hypothesis in six-max | Established in two-player games (ReBeL, Student of Games); hypothesis here | Established in theory (restricted and data-biased responses); hypothesis against our bots | n/a | n/a |

## 6. PIR-1: the Pluribus-inspired reference agent (proposed spec, version 1.0)

Kevin's clarification 2: our engine with Pluribus's documented methods, run at the **same tree,
buckets and compute** as the candidate it is compared with. The spec is fixed and approved with
the gates before any comparison. A change makes PIR-1.1 (and so on), logged, and the comparison
is run again. Pluribus's documented methods are taken from the paper [P] and its supplement [PS]
as quoted in `runs/phase8b/README.md`, section 0; no code was read or copied.

| Field | PIR-1.0 |
| --- | --- |
| Version | PIR-1.0, frozen on Kevin's approval; stored as `runs/roadmap/pir-1.json` with this table's text |
| Table | Six-max, 100bb equal stacks, blinds 0.5/1 (50 and 100 chips), no ante, no rake; stacks reset every hand (as Pluribus's evaluation) |
| Action menus | The candidate's own blueprint menu. PIR-1 uses S1b's menu once fixed: every size listed per street, raise level and player count, including the limp rule, copied into `pir-1.json` at S1b's pre-registration. Until then no comparison runs |
| Buckets | 169 preflop; 200 per street after, our potential-aware tables (k200: earth mover's distance, OCHS on the river), built from equity against one opponent |
| Blueprint training | Linear MCCFR (external sampling) with Pluribus's discounting and negative-regret pruning, as in `runs/phase6/trainer.json` and Phase 8's run: linear weighting every 1.75M iterations up to 70M, pruning from 35M iterations with probability 0.95 below -3M big blinds, regrets floored at -3.1M big blinds. Pluribus's memory layout (averages preflop only, regrets only where play reaches), once S1a builds it. The same iteration count or core-hours as the candidate's blueprint; the stop rule's readings reported. If the candidate's blueprint is trained exactly this way, PIR-1 reuses the file |
| Compute | Machine type, cores and core-hours for training and per decision, stated in every report |
| Search, when | Every postflop decision. Preflop only for an opponent's raise more than 1bb off every menu size with four or fewer players left; otherwise the pseudo-harmonic mapping and the blueprint |
| Search, subgame | From the start of the current betting round. Ends at the round's end, or right after the second raise on a multiway flop, whichever is first (Kevin's wording; deviation D5 below) |
| Search, leaves | Each player still in chooses one of four continuation strategies: the blueprint, or it with fold, call or raise probabilities multiplied by 5 and renormalized; the same choice at every leaf of one information set; values by rollouts of the rest of the hand. A leaf off the blueprint's tree mapped to the nearest node by the deterministic pseudo-harmonic mapping |
| Search, solver and abstraction | Linear MCCFR over the subgame; exact hands (1,326) in the current round, the blueprint's 200 buckets in later rounds; search menus from Phase 8b's ladder (at most 2,000 decision points) |
| Search, safety | Unsafe (no gadget); hands at weight 0 not drawn |
| Search, beliefs and play | Ranges updated by Bayes' rule with the blueprint before the first search, else the previous search's weighted-average strategy; **the final iteration played**; off-tree actions added and the subgame searched again from its root; **only the searcher's actual hand frozen**; folded players' cards ignored |
| Search budget | 30 s on 28 cores, as fixed iteration counts measured once on the cloud machine; and also at the candidate's budget when the two differ (the proposed 5 s gate budget) |
| Pluribus's own results | About +48 mbb/game with a standard error of 25 against professionals (five humans and one AI, 10,000 hands, AIVAT), and +32, SE 15, in the one-human format [P]. Reported separately, never compared numerically with ours |

**Every deviation from Pluribus in PIR-1.0** (as far as the paper and supplement document it):

| | Pluribus | PIR-1.0 |
| --- | --- | --- |
| D1 Menu | Its own, 1 to 14 sizes, 665M action sequences, 413M met in training | The candidate's menu (S1b) |
| D2 Card abstraction | k-means on features for the postflop rounds (Kevin's spec; the features not reproduced) | Our potential-aware k200 tables from equity against one opponent |
| D3 Compute | 12,400 core-hours, 8 days on a 64-core server, under 512 GB | Matched to the candidate |
| D4 Training schedule | Discounting and pruning set in minutes (the first 400 and after 200 minutes); 64 threads on its server | The same rules set in iterations, on our machines |
| D5 Search depth | Two-player flops, every turn and every river to the end of the game; multiway flops to the turn's card or the second raise | Every subgame ends at its round's end (Kevin's wording): two-player flops and turns are depth-limited too. To confirm with Kevin (section 13); a three-way turn to the end of the hand reaches only about 35% of the pot from equilibrium at 30 s on 28 cores (T1), so the literal Pluribus rule may not be practical; cut at the river's card it reaches about 4% (T1) within the cut-down game (4.5) |
| D6 Later rounds in search | 500 buckets per round, built per flop | The blueprint's 200 buckets (per-flop buckets not built) |
| D7 Solver form | Monte Carlo Linear CFR for large or early subgames; an optimized vector-based Linear CFR (one board sampled per thread) for smaller ones | Our batched, deterministic Linear MCCFR for all |
| D8 Continuation storage | Compressed: one sampled action per abstract information set | Probabilities kept, sampled at each rollout (the same expectation, less noise) |
| D9 Zero-probability hands | Skipped | Hands under 0.1% of a range's top weight never drawn (our prune) |
| D10 Search menus | 1 to 6 raise sizes, 100 to 2,000 action sequences, chosen per situation | Phase 8b's fixed ladder, at most 2,000 decision points |
| D11 Hardware | Two Intel Haswell E5-2695 v3 CPUs (14 cores each by Intel's spec; the paper gives no core count), under 128 GB, 1 to 33 s a search | Arm (Axion) cores; 30 s of our cores is more work than 30 s of Pluribus's |
| D12 Stopping a search | By time | By fixed iteration counts, so results repeat exactly |
| D13 Blueprint mapping preflop | Pseudo-harmonic mapping, randomized | The same mapping, its draw made from a hash of the state so a match repeats exactly |

## 7. Trade-offs under safeguard 1

Each choice below saves money, time or memory at a possible cost to play. **Anything over 2
bb/100 against any opponent group, or of unknown cost, or that no gate would detect, goes to
Kevin before it is adopted** (marked "to Kevin"). An unknown cost counts as over the line.

| # | Trade-off | Saves | Estimated cost to play | How measured | Status |
| --- | --- | --- | --- | --- | --- |
| T1 | Card buckets: k200 from equity against one opponent, used in multiway pots too | memory, training | unknown | S0.3 card-bucket EV loss on the bank, by players in the pot | to Kevin |
| T2 | A modest widening of the menu in S1b, not `six-rich` or wider | memory, money | unknown (heads-up at 20bb, more sizes lowered LBR by 14 to 18 bb/100, Phase 5) | S0.3 menu EV loss; S1b against Mark 3 | to Kevin |
| T3 | Blueprint training stopped by the stop rule (change at most 0.08 a doubling) | money | about 1 to 2 bb/100 (estimate: Phase 8's doublings gained +19.9, +8.1 and +3.5; the next quadrupling about +1.4) | Phase 8 Check 1 (approved, not run); S1b's last doubling reported | near the line; to Kevin |
| T4 | Gate matches at a 5 s budget, not the 30 s benchmark | about $60 a match (central: about $75 at 30 s against $16 at 5 s, 4.5) | unknown | EV loss at 1 to 120 s on the bank; one reported 30 s match | to Kevin |
| T5 | Multiway turns depth-limited (a leaf at the river's card) | time | unknown (the cut-down game converges, about 1.7% to 4.2% of the pot at 30 s, 4.5; the cost of the cut itself is not measured) | EV loss against full-depth references on narrow-menu turns (T3) | to Kevin |
| T6 | Multiway flops end at the turn's card or the second raise, four continuations valued by rollouts (Pluribus's design) | time | unknown | EV loss on the bank's flops (large teacher error) | to Kevin |
| T7 | Later rounds in search by 200 buckets (Pluribus 500, per flop) | time, memory | unknown | S0.3 card buckets on later-round spots | to Kevin |
| T8 | Search menus from the ladder, at most 2,000 decision points | time | unknown | S0.3 menu error on search spots | to Kevin |
| T9 | Hands under 0.1% of a range's top weight left out | time | believed under 1, unmeasured | EV loss with and without on bank spots | to Kevin (unknown) |
| T10 | Two-player search at Phase 7's caps (flop 400, turn 300, river 1,000 iterations) | time | unknown at six-max (part of Phase 7's +20.9 heads-up) | EV loss at higher caps on two-player bank spots | to Kevin |
| T11 | Two-player leaves from bucketed tables rather than rollouts | time | unknown (tables validated heads-up in Phase 7) | the bank, tables against rollouts | to Kevin |
| T12 | Preflop search only with four or fewer players (Pluribus's rule) | time | unknown | S0.3 off-tree preflop spots with 5 or 6 players | to Kevin |
| T13 | Pluribus's memory layout (postflop snapshots, not the full average) | memory | under 2 by construction against the arena and LBR6; at the bot tables, measured rather than assumed | the no-worse run, with the seven training tables paired added | the bar decides |
| T14 | Exploiters are approximate: LBR6's multiway answers independent; ABR6 trained on blueprints only | money | unknown (exploits missed) | ABR6's transfer test; S0.4 | to Kevin |
| T15 | Exploiter hands capped, tolerance Te from the pilot (Kevin's example +20 bb/100), one family-wise false-fail rate (proposed 20%) | money | a candidate up to about Te more exploitable than the anchor can pass | the pilot reports the real power, paired and unpaired | over 2; to Kevin |
| T16 | Search conditions sized for 5 bb/100 (blueprint conditions for 2, the blueprint arena for 1) | about $200 a search gate match (2 bb/100 needs 6.25 times the deals) | none to play; a real search gain of 2 to 4 may be missed | stated MDE on every result | listed |
| T17 | The spot bank's multiway flop and turn references carry large teacher error | money | EV-loss estimates there may be off by that error | teacher error reported per spot | to Kevin (unknown) |
| T18 | A bank of about 2,000 stratified spots | money | rare costly spots may be missed | coverage report by stratum; exploiters add spots | to Kevin (unknown) |
| T19 | Free checks on lab-sized blueprints, not the real files | money | a problem only visible at full scale shows in the paid run | the paid run's own checks | listed (safeguard 2 allows small versions) |
| T20 | The neural ladder at $0 and small scale | money | none to play now; a risk of calling an arm unsuitable too early | the undertrained and stall rules, default (a) | listed |
| T21 | The plain figure decides until AIVAT passes (the repair is S0-later) | time: S1b doesn't wait for the repair | none to play; about twice the deals, so more money | each gate's deals, stated | listed |
| T22 | S1b's robustness gate without ABR6 (built in S0-later) | time | unknown: multi-street exploits missed at S1b's gate | ABR6 on S1b's file once built, reported | to Kevin |
| T23 | Training-time components (limps, the wider menu) left out only at lab scale (2.9) | one more full training run, about $35 | unknown: a lab-scale result may not hold at full scale | the lab leave-one-out in the free check; S1b's equilibrium board against Mark 3 | to Kevin |
| T24 | Leave-one-out read on its point estimate at a pilot-sized N (2.9) | money | unknown: a component worth less than about one SE of its match can be kept or removed by chance | each component's z reported | to Kevin |
| T25 | S0-min's minimal EV-loss analysis places S1b's sizes (menu error only, about 300 spots; preflop and flop by off-menu shares and LBR6-wide-T), not the full log | time | unknown: the sizes may miss where the menu loses most | the full log in S0-later, on S1b's file | to Kevin |
| T26 | Spending on a series stops where the next doubling's expected gain per dollar falls below the bar (2.10) | money | the gains below the bar, by design (for example T3's 1 to 2 bb/100 of more training) | each scaling curve, recorded | listed (Kevin's rule) |
| T27 | The first paid run chosen by cheap comparisons (lab runs, the bank's EV loss, small matches) rather than by full-scale tests of each candidate (4.2) | three or four full runs, about $100 to $300 | unknown: a candidate whose gain shows only at full scale can lose the comparison (a bigger tree is further from converged at a small equal budget) | each comparison's transfer note; the winner's full gate; the losers rerun against the new baseline before scaling (4.5) | to Kevin |
| T28 | Sensitivity to stack depth and rake measured, not trained (Mark 3 and R0 at 50bb, 200bb and under K1, report only) | money, time | unknown away from 100bb and without rake; none at the table we train for | the consistency board and the K1 reports | listed (Kevin: training on them later) |
| T29 | Pruning in S1b's training run: none, plain (as Pluribus and Mark 3) or importance-weighted (cfr's option, 3 Dec 2026) | at Pluribus's -3M in a run to its stop rule, about 2% of nodes (1.5% of CPU, about $1 of S1b's $56 central); higher lines much more (20 to 60% of nodes at a lab state, -300,000 to -30,000); no memory | plain: a bias that freezes actions the equilibrium plays (Leduc, 1,000 seeds: 28 above the test's bound, none and IW 0); both: the average strategy under pruned actions gets 63 to 79% of its unpruned add; IW: more variance (Leduc: +4.6% exploitability at 4M), and at a line ten times the A/B's one lab run lost on BR6 at matched compute (+4.5 ± 1.7 bb/100, z 2.6) | the pruning audit (`runs/phase8b/cfr_pruning/AUDIT.md`, 3 Dec 2026, screening): savings from paired lab branches and Mark 3's counters; Leduc's frozen-policy test and tails; one lab run at -30,000. If a run prunes: section 7 of that report (a $0 override to switch pruning off at resume, the monitoring and the intervention criteria) | **Kevin, 3 Dec 2026: none** (route A) |

## 8. Free checks before each paid run (safeguard 2)

Before any paid run that trains or certifies an agent, a small version runs at $0 against every
kind of opponent its gate uses: the training set's tables (never the development or sealed
ones) and bets off the agent's menu. It reports the result against the current best, the share of
decisions off the abstract tree and anything systematic; for six-max the current best is B0
(G4), so it reports against B0 on the tuning tables as well. **It stops the launch** if the small
version loses clearly (pooled z below -2 on the tuning tables, or below -2.5 on any one; or, for
a no-worse check, x - 2.5 SE below -2.0 by a clear margin) or shows a systematic problem.

| Paid run | Trains or certifies? | Free small version (here, or on Kevin's Mac) |
| --- | --- | --- |
| S0-later AIVAT on the real files (the variance run, then the new value function) | certifies a tool | The variance work's local validation (passed, 1 Dec); the new value function validated the same way on lab blueprints first |
| S0-later spot-bank references, ABR6 against Mark 3 | neither (measurement) | Not required; each tool's correctness check (section 3) runs first anyway |
| S1a Mark 3 measured | neither | Not required; the same tools on a lab file first |
| S1a play-time screens on Mark 3 (if run on the cloud) | neither (screens; judged inside S1b) | Each fix on a lab six-max blueprint (`six_max_lab.rs`, 9 to 50 buckets): the seven tuning tables, 3,000 hands each; LBR6-wide-T; arena among five of the lab file and among five B0, 1,000 deals; off-tree shares by street |
| S1a memory layout, no-worse run | trains | A lab blueprint in both layouts at equal iterations: arena paired, the seven tuning tables, LBR6-wide-T; the no-worse reading at lab scale |
| S1b.0 comparisons | neither (screens) | They are themselves at $0 or a few dollars; each paid part (a cloud bench, a short cloud run) is preceded by the same thing here at lab size |
| S1b, the winner's calibration and full run (a, c or d) | trains and certifies | **The miniature training smoke test** (S0-min): S1b's menu with limps on lab buckets, trained here: convergence (the stop rule's readings), peak memory against the memory model, checkpoint recovery (stopped and resumed, bit for bit), the full run's cost projected from the measured speed. Then against the current best at lab scale (a lab `six-lean` with S1a's fixes at the same core-hours, and B0): the seven tuning tables, LBR6-wide-T, arena among five B0, an arena among five of the lab baseline (the equilibrium board's lab version), off-tree shares, limp shares; and limps and the wider menu each left out at lab scale (2.9). Its result against the current best is reported before launch |
| Search, as the winner (b) or at scale, every step | certifies | Phase 8b's free version on a lab blueprint: the seven tuning tables (1,000 hands each), the gate's arena shape (2,000 deals), LBR6-wide-T against the searcher and its blueprint, off-tree shares, the cap's and fallback's counts, the keep-or-revert statistics |
| Heads-up benchmark of a shared part (Slumbot, GTO Wizard) | certifies a part | The part on Mark 2 against Mark 2, 2,000 deals, and against LBR `b56_14`, on Kevin's Mac or here |
| Any paid neural run (after N3) | trains | N3 itself |
| L1 to L4 steps | each | Written into each plan, in this shape |

## 9. Coverage (safeguard 3)

Which opponents and bet sizes each gate condition meets. Rule: if a run's early conditions meet
only opponents that share the agent's own menu, a check against other play runs before the paid
run (the free checks above do this for every run).

| Condition | Opponents | Bets off the agent's menu | Not covered |
| --- | --- | --- | --- |
| S0.1 AIVAT checks | our own agents | none | not a strength test |
| S1a screens | the seven tuning tables' rule bots; LBR6-wide-T | yes, LBR6-wide-T's grid | the development tables' styles (by design), adaptive bots, people |
| S1a screens, arena no-worse | five Mark 3 | none | off-menu play |
| Exploiter condition (every promotion) | LBR6 (pot, all in); LBR6-wide-H (0.35, 0.8, 1.4 and 3 pots, opens of 2.2x, 4x and 6x; never run before the gate, so no menu is placed on it); ABR6 (LBR6-wide-H's sizes; from S0-later, so not at S1b's gate unless ready) | yes, by design | exploits outside the size grids; multi-street exploits of search agents beyond ABR6's transfer test |
| S1b arena against B0 | five B0 (opens of 2.5 and 3bb, bets of two thirds of the pot) | almost none (0.27% of raises read as all in, G4) | off-menu play |
| S1b.0 comparisons | the training tables, LBR6-wide-T, lab arenas, the bank's spots | yes (LBR6-wide-T, the bank's off-tree spots) | the development tables (by design), full-scale effects |
| S1b equilibrium board | five Mark 3 | none | off-menu play |
| S1b held-out tables | the four held-out tables (nine rule-bot styles; overbets of 1.1 to 1.8 pots, min-bets, limps); fresh development tables reported beside them | many (12.6% to 25.8% of a blueprint's decisions off its tree in G4's diagnosis) | adaptive bots, people |
| S1b leave-one-out | the training tables, LBR6-wide-T, the arena (the held-out tables reported only) | many | the development tables' styles (by design) |
| Search gate arena | five S1b blueprints | none from the opponents (the searcher's own sizes are off their tree) | off-menu bets against the searcher |
| Search: exploiters over the whole match (gated; by players in the pot reported), development tables (reported), leave-one-out (training side) | as above | many | as above |
| PIR comparison | a common field of S1b blueprints, the development tables | the tables' | head to head at small N only |
| N1 to N3 | tabular references of each game, LBR variants, N3's off-menu bots | N3: yes | other neural styles |
| Final validation | the sealed set, the out-of-distribution sets, Havoc (if allowed), Slumbot's and GTO Wizard's own sizes | the widest | people (unless Kevin names an authorized human test) |

**Not covered by any condition**: people; opponents that adapt to us over many hands (Phase 10's
model is ours, not an adversary's); an exploiter that searches every bet size (LBR6-wide and ABR6
try fixed grids).

**Safeguard 4, independent review.** This roadmap leads to well over $10, so Fred started a review
by a fresh session given only this plan and the code (PR #120); section 15 answers its findings. Each paid plan over $10 that follows
(S0-later's paid parts together, S1b, search on the S1b blueprint, any neural or later step) gets its own
review before launch, and its findings are answered first.

## 10. What is paused, what continues, what is replaced

Every open item in `MANAGER.md` and the phase READMEs. "Kevin" means he decided it on 2 Dec;
"Fred" means Fred decided it on 2 Dec under Kevin's guidance; "proposed" means this plan's
suggestion, waiting for Kevin; "Kevin's call" means a decision is pending with him.

| Item | Status | Where it goes |
| --- | --- | --- |
| Phase 9 Stage 1 (`p9-data`, running, cap $30) | **Continues to its end** (Kevin) | Its O1 result is the first evidence for L1 |
| Slumbot match (running, cap $35) | **Continues to its end** (Kevin) | Then Brief 2's steps 5 and 6 and a results PR; the leaderboard's first heads-up row |
| Whether those two count against the $100 | **They don't** (Fred, 2 Dec: the $100 counts new spending from 2 Dec) | Section 12 |
| Phase 8 Check 1 ($4.40 cap; 2,048M and 4,096M against 1,024M on the lean menu), approved, not launched | **Held** until this roadmap places it (Fred, 2 Dec). Proposed: not run as registered, its cap released; if run, its pooled tables take the deck as the unit (2.1) | Its question (which file Phase 8b's leaf tables and Mark 4 build on) went with Mark 4. What is left, a point on the lean menu's training curve (T3), is replaced by S1b's own scaling curve (2.10), which measures the tree that matters. Run it as registered only if Kevin wants T3 measured on the lean menu before S1b's pre-registration |
| Phase 8 Check 2 ($2.85 cap; A5, purification of Mark 3), approved, not launched | **Held** (Fred, 2 Dec). Proposed: folded into S1a, its cap released | A play-time setting, screened with S1a's other fixes on Mark 3 under the new standard, at $0 on Kevin's Mac or this container (4.1, item 6); survivors judged inside S1b |
| Variance cloud run ($3 cap, central about $1.30), approved, not launched | **Goes ahead after Phase 9 Stage 1** (Fred, 2 Dec, under Kevin's guidance); counts $3 against the $100 | S0.1's first cloud step (S0-later): the agreement check on the real files, and the variance figures the new gates' sizes need |
| Phase 8 gate (G4 failed), Mark 3 not promoted | Stands as measured | Mark 3 is measured again in S1a; B0 stays the six-max agent until a promotion |
| Phase 8's open item: 13 decisions the engine couldn't replay | Continues | S0.5 |
| Phase 8b's gate as written (Mark 4: G1 to G3 at a hard 10 s on 16 threads, on `six-lean`) | **Replaced** (Kevin) | Search on the S1b blueprint (section 4.5), at the 30 s benchmark and the proposed 5 s gate budget |
| Phase 8b's 10 s hard limit | **Replaced for research** (Kevin, item 5) | The deployment track (L5) |
| Phase 8b's approved caps (C1 $15, C2 $45, C3 $40) | Lapse with the gate they were for (proposed; Kevin's call) | New caps come with the search plan |
| Phase 8b's $0 builds (#88, #95, #98 and #112 merged; #91, #100, #105 and #122 open; S4 begun on branches) | **Continue** (code with tests, off by default) | The multiway and two-player search of section 4.5; the build list (4.2) |
| Phase 8b's depth-limited turn measurement ($0; three-way measured, PR #121; four-way not yet) | **Continues** | Trade-off T5; PIR's D5 question |
| Phase 9 Stages 2 and 3 (caps $50 and $55 approved) | **Paused** (proposed; Kevin's call after Stage 1's O1) | L1. If O1 passes, Kevin decides whether Stage 2 runs now heads-up as a test of the value-network method shared with six-max, or waits for L1 |
| Phase 9 Stage 1+ (not approved) | Paused | L1 |
| Phase 10, heads-up depths (D-train, D-gate), raked heads-up (K-a, K-b), tournaments (F4, T), the app bridge (F6) | **Paused** (Kevin) | Later, as their own plans |
| Phase 10, F0 (built) and F2 (built; M1 and N1 provisional) | Kept | F2 is L3's model |
| Phase 10, F1 (the simulator's bots in the arena) | Continues (proposed) | S0.5's opponent sets |
| Phase 10, F3 (heads-up depth set), F5 (the 20bb exploitation dry run), E-a, E-b, E-c (heads-up exploitation) | Paused (proposed: heads-up-only, or L3 work) | L3 for the exploitation parts |
| Phase 10, six-max steps D6, X6, K6 | Paused (proposed) | D6 and K6 to deployment; X6 to L3 |
| Mark 4 | **Replaced** (Kevin) | Search on the S1b blueprint |
| Mark 7 (more sizes, longer training, value network retrained) | **Folded in** (Kevin) | More sizes: S1b. Longer training: T3 and S1b's scaling curve (2.10). The retrain: L1 |
| A1, the release profile (PR 101) | Merged 2 Dec | Done |
| A2, sequential gates (PR 94) | Adopted by Kevin 3 Dec 2026, for case-A gates pre-registered from that day | Cuts the expected deals of case-A gates (section 4.5); section 2.1's "one look" became up to four |
| A3, faster solves: the no-worse cloud check (not run); warm starts (PR 104, merged 2 Dec, off unless given; saves at most about 12% of a re-solve's time) | The cloud check: Kevin's call. Warm starts: built, not wired into search | Efficiency candidates for search on the S1b blueprint, judged on the no-worse bar inside its bench (proposed) |
| A4, memory-mapped files | Built | Free checks and Mark 3's measurement on Kevin's Mac; L5 |
| A5 | Is Phase 8 Check 2 | S1a, item 6 |
| A6 (LBR variance), A7 (common random numbers), B3 (AIVAT values from solves), B4 (price per unit of work), C7 (importance-sampling screens) | Continue | S0.2, section 4.5, S0.1, the leaderboard's cost columns, section 2.3 |
| B1 (range floor), B2 (preflop search) | Continue, gated | S1a |
| B5 (distilled policy for the Mac) | Continues | Neural arm (b) and L5 |
| C1 (per-flop buckets), C2 (smaller subgames), C3 (RL-chosen menus), C4 to C6, C8 | Later | PIR's D6; alternatives in 4.5; L1; search options |
| "A safe re-solving comparison" (`MANAGER.md`, open) | Replaced | S0.4's keep-or-revert check on small games |
| Huge pages for six-max (`MANAGER.md`, open) | Close (proposed): measured 1.000 and 1.002 times as fast on the C4A | Reopen only for x86 machines |
| GTO Wizard Benchmark ($20 cap proposed, key from Kevin's Terminal) | Continues where it validates shared parts (Kevin) | L4 and heads-up checks of shared parts; cap still Kevin's |
| Finer heads-up blueprint (500 to 1,000 buckets at 200bb, decided 28 Nov) | Paused (proposed: heads-up-only) | Reopen if S0's card-bucket errors call for it in six-max |
| Phases 7 to 10 (cloud-tool fixes from PR 46's review) | Continues | Every paid run uses `tools/cloud` |
| C4A quota resubmission (Thursday 3 Dec) | Continues | One 64-core machine at a time limits every schedule here |
| Reader bugs | Unchanged (`CLAUDE.md`) | |
| Camera capture into the existing reader (Kevin, 3 Dec 2026, under `AUTHORIZATION.md`) | **New, a reader track beside the engine work**, consolidated 3 Dec 2026 into one plan. Synthetic and saved camera images judged against `TableRecognizer` with one scorer, then the sandbox's generic parts, at $0. The GGPoker-specific parts (R-a to R-d) wait for the authorization to be operative | `CAPTURE_REQUIREMENTS.md` (the one camera plan; `CAMERA.md` points there) |

## 11. Conflicts with the current repository

What Kevin's decisions change in `README.md`'s rules and roadmap, `CLAUDE.md` and approved caps.
Changes Kevin decided are marked so; Fred records them after approval. **Everything else is a
question for Kevin, not an edit.**

**Changed by Kevin's decisions (to record):**

1. **Rule 1's promotion wording** (`README.md` rule 1; `CLAUDE.md`, second ground rule): "beats
   it by 2.5 SE, LBR wins less against it, and the result repeats on fresh seeds" becomes Kevin's
   standard: 2.5 SE in paired simulation, repeated on fresh seeds, and robustness not materially
   worse (the exploiter condition, numbers in section 2.2 once approved). The no-worse bar for
   efficiency-only changes is unchanged.
2. **The objective** (`README.md`, roadmap intro: "Modicum first, then Pluribus"; `CLAUDE.md`,
   "What this is": "a solver-based agent: Modicum first, then Pluribus"): the strongest six-max
   engine per dollar, with Pluribus a strength benchmark, not an architecture to copy.
3. **Roadmap rows and paragraphs**: row 8's six-max search and the Phase 8b paragraph (the gate,
   the hard 10 s limit, "$100 in caps") are replaced by sections 4.0 to 4.5; the Phase 10
   paragraph's heads-up and tournament steps are paused; Phase 8b's decisions 3 ("LBR6 wins
   less") and 9 (the 10 s limit) are superseded.
4. **"Shelved: Deep CFR and ReBeL (old Phase 5)"** (`README.md`): Deep CFR and ESCHER return at low
   priority on small rungs, and RL arms are added (section 5); ReBeL-style expert iteration is L2.
5. **Mark 4 and Mark 7** in `MANAGER.md`'s names: replaced and folded in.
6. **`KNOWLEDGE.md`**, the Pluribus row ("The Phase 4 target") and the Deep CFR row ("Planned only
   if Phase 4 shows abstraction limits strength"): out of date under the new objective and the
   ladder.

**Questions for Kevin (not edits):**

7. **The no-worse bar's exploiter clause**: today "LBR doesn't win more against it (paired)". With
   several exploiters, should it read "no exploiter in the diverse set wins more", or stay LBR
   alone?
8. **Phase 8's blueprint checkpoint conditions** (row 8: the last checkpoint beats the first, none
   loses to the one before, BR6 falls): does S1b keep them as judged conditions, or report them
   (proposed: report)?
9. **The held-out tables** (`CLAUDE.md`: never tune on them; judge promotions on them): proposed to
   stay as the fixed core of the development set, with new opponents added and refreshed each
   cycle. The sealed set is a new rule: built now, its spec off the public repository with only
   its sha256 committed, opened only at final validation. Agree?
10. **Approved caps under the new $100 limit**: answered in part by Fred (2 Dec): the $100
    counts new spending from 2 Dec; the running Stage 1 and Slumbot runs don't count; the
    variance run does; the Phase 8 checks would if launched (item 25). Still open: do Phase 8b's
    ($100) and Phase 9 Stages 2 and 3's ($105) approvals lapse, or stay dormant?
11. **"Python in speed-critical loops"** (shelved): RL training needs a fast game loop. Proposed:
    games and agents in Rust through the bindings, PyTorch only for learning; Python game loops
    allowed only on N0's toy games. Agree?
12. **Phase 9's decided G2 reading** ("LBR's paired difference below 0 on both settings") and
    Phase 10's LBR readings: if those steps resume, do they move to the new standard?
13. **PIR-1's depth** (deviation D5): "ends at the round's end" makes two-player flops and every
    turn depth-limited, where Pluribus searched to the end of the game. Keep the wording (and the
    deviation), or follow Pluribus there?
14. **PIR-1's leaves in two-player pots**: rollouts (Pluribus's method, proposed) or our bucketed
    leaf tables (cheaper, Phase 7's validated design)?
15. **Licenses**: Havoc's code states no license; Li and Huang's code (github.com/lbn187/
    MultiPlayerSolver) was not checked. Our rule: never copy code; reimplement from the paper.
    Running Havoc needs a license or the authors' permission: ask them?
16. **The finer heads-up blueprint** (decided 28 Nov) and Phase 10's F3, F5, E-a to E-c, D6, X6, K6,
    which Kevin's decisions don't name: paused as proposed in section 10?
17. **Mark names** for the new versions (S1b's blueprint, its search agent, PIR-1): Fred's or
    Kevin's.

**Added with PART 3 and Fred's answers (2 Dec).** Changed by those decisions (to record):

18. **The $100 limit counts new spending from 2 Dec 2026** (Fred, under Kevin's guidance), with a
    running total kept (section 12). `MANAGER.md`'s budget lines change when Fred records it.
19. **PART 3's rules** (Kevin): six leaderboards with equilibrium strength and robustness gated
    (2.7); leave-one-out integration testing (2.9); a minimum gain per dollar for paid runs and
    stops on scaling curves (2.10); the training-data quality gate and checkpointed neural jobs
    (5.0); every promotion candidate reported once under rake K1; uneven stacks later. They join
    `README.md`'s rules when Fred records them.

Questions for Kevin (not edits):

20. **The held-out tables: gated or reported?** `CLAUDE.md` says promotions are judged on them,
    and the addendum gates S1b on them; PART 3 makes the exploitative board reported. Proposed:
    gated for S1b, as the addendum says; reported from search on the S1b blueprint on, with any loss at z ≤
    -2.5 sent to Kevin before a promotion. Or keep them gated everywhere, as `CLAUDE.md` stands?
21. **S1b's equilibrium board**: S1b at one seat among five Mark 3 at z ≥ 2.5 (proposed; Mark 3
    stands in for the incumbent there, since B0 is a rule engine), or the no-worse bar there,
    since S1b's purpose is the off-menu and exploitative loss?
22. **The gain-per-dollar bar** (2.10): 0.025 bb/100 per dollar and at least +2 bb/100 in all
    (proposed). It applies to runs that train or certify an agent; measurement runs are judged
    by what they decide (proposed). Agree?
23. **The leave-one-out rule** (2.9): point estimate above 0 at a pilot-sized N, training-time
    components left out only at lab scale (trade-offs T23, T24). Agree?
24. **The training-data quality limit** (5.0): from 200 spot checks, mean label error at most 1%
    of the pot on two-player spots and 3% on multiway spots. Agree?
25. **The Phase 8 checks** (section 10): Check 1 not run as registered; Check 2 folded into
    S1a's screens at $0; both caps ($7.25) released. Agree?

**Added with the second outside review (adopted by Fred, 2 Dec).** Changed by it (to record):

26. **The first paid run is chosen by cheap controlled comparisons** against a repaired lean
    baseline (4.1, 4.2), not committed in advance to a wider menu. This supersedes the
    addendum's "the first paid strength run is a modestly wider bet menu on the repaired tree";
    the addendum's gate for it (B0, the held-out tables, a six-max exploiter) is kept for
    whichever candidate wins.
27. **The exploiter tolerance is not adopted automatically**: a pilot first, then Kevin fixes Te
    from its numbers (2.2).
28. **Development sets rotate each cycle, and the sealed set's every use is logged** (2.6). This
    changes how `CLAUDE.md`'s held-out rule works over time (see question 30).

Questions for Kevin (not edits):

29. **If search (b) wins S1b.0, how large a gate?** Sized for 5 bb/100 it costs about $40 to
    $190, central $100, with its repeat (4.3; with Mark 3's census, 4 Dec 2026), over the $100
    with the items before it; for 10 bb/100, about $40 central, but a real +5 would then pass only about one time in five. Proposed: size it for the gain the comparison
    expects (at least 5 bb/100), on AIVAT if AIVAT has passed by then; any overrun of the $100 to
    Kevin first.
30. **The four held-out tables** (2.6): kept for S1b for continuity with G4, then each retires to
    the training set after its third promotion decision, with new development tables drawn each
    cycle. Agree (with questions 9 and 20)?
31. **The sensitivity tests** (4.1): Mark 3 and R0 played as they are at 50bb and 200bb (their
    100bb strategy, all-ins capped by the real stacks) and under rake K1, report only. Agree, or
    wait for a depth-aware player?

**Added with the independent review (safeguard 4, PR #120; section 15).** Questions for Kevin
(not edits):

32. **The exploiter condition's anchor at S1b**: R0 (proposed) or a fixed ceiling on what
    LBR6-wide-H may win (Mark 3 as the anchor would pass almost anything); and one family-wise
    false-fail rate of 20% across all exploiter conditions and repeats (proposed). Agree?
    (4 Dec 2026: with P off S1b's default, the anchor is R0-P, Mark 3 + N, and Te is unchanged:
    `runs/s1b/AMENDMENT_P_OFF.md`.)
    **Decided (Kevin, 3 Dec 2026): anchor R0; Te 10 for fcpa6, 20 for wide-T and wide-H; plus
    the equal-budget reading on S1b's stage file nearest 1,024M, reported only** (section 13,
    decided item 5; the 20% rate with the amendment, `runs/s1b/AMENDMENT.md`).
33. **Fresh development tables at S1b**: reported beside the four held-out tables (proposed), or
    gated by the same rule?
34. **Gate sizes**: blueprint conditions sized for 2 bb/100 and the blueprint arena for 1 (a few
    dollars more), search conditions kept at 5 (proposed). Agree?
35. **The search budget's form** (4.5): a fixed iteration count for each kind of decision, the
    slowest kind 5 s on 28 cores, with Phase 8b's cost model (proposed). Agree?
36. **ABR6's $2 to $10** (S0-later): a measuring tool, proposed as outside 5.0's rule of no
    neural spending before N3. Agree?
37. **The $100 at the central estimate**: with S1b's training cost corrected, the counted items
    come to about $120 central. When the calibration reports: a smaller widening, candidate (a),
    or a higher limit?

No change here touches B0, rule 2, rule 3, rule 4, the TUNING dict rule or the AGPL rule.

## 12. Budget

Estimates are low / central / high. The $100 counts new spending from 2 Dec 2026 (Fred, under
Kevin's guidance). "Running total" adds the central figures of the counted items in the order
they are expected to run.

| Item | Central | Range | Cap | Counts against the $100? | Running total |
| --- | ---: | --- | ---: | --- | ---: |
| Phase 9 Stage 1 (running) | $22 | $21 to $30 | $30 | No (approved before 2 Dec) | |
| Slumbot match (running) | $23 | to $35 | $35 | No (approved before 2 Dec) | |
| Variance run (after Stage 1; S0-later's first step; central about $1.30, counted at its cap) | $3 | $3 | $3 | Yes | $3 |
| Phase 8 Checks 1 and 2 (held) | $0 if question 25 is agreed | $0 to $7.25 | $7.25, held | Yes, if launched | $3 |
| **S0-min** | $0 | $0 | | Yes | $3 |
| **S1a**: Mark 3 and R0 measured (on the cloud; $0 on Kevin's Mac but for the file's egress); the memory layout's no-worse run with the training tables | $12 | $5 to $22 | $12 and $10 proposed | Yes | $15 |
| **S1b.0**: cheap comparisons (a cloud bench, short cloud runs if needed) | $8 | $0 to $20 | $20 proposed | Yes | $23 |
| **S1b**: the first paid run on the winner, planned at (c)'s figure: calibration, full run, gate and repeat, doubling curve, leave-one-out, the K1 report | $89 | $38 to $197 ((a) $67 central; (d) $78; (b) $20 to $190 by gate size, 4.3) | calibration $10 proposed; full run from the calibration | Yes | $112 |
| **S0-later**, paid parts (AIVAT's new value function, ABR6) | $8 | $4 to $20 | $12 proposed | Yes | $120 |
| **Counted, to the end of S1b and S0-later** | **$120** | **$50 to $270** | | | |
| Scaling: search on the S1b blueprint, with leave-one-out (if (b) didn't win first) | $85 ($60 if AIVAT passes) | $45 to $155 | with its plan | Envelope | |
| Heads-up benchmarks of shared parts (GTO Wizard; a Slumbot rerun if a shared part changes) | $36 | $13 to $58 | $20 and $35 | Envelope | |
| L1, search with learned parts | $200 | $100 to $400 | with its plan | Envelope | |
| L3, opponent adaptation | $80 | $50 to $150 | with its plan | Envelope | |
| L4, final validation | $100 | $50 to $150 | with its plan | Envelope | |
| L5, deployment | $10 | $0 to $20 | | Envelope | |
| Paid neural work, only after N3 and Kevin's approval | $200 | $0 to $300 | with its plan | Envelope | |
| **New items in all (without L2 and the table's first two rows)** | **about $830** | **about $310 to $1,500** | | | |
| L2, expert iteration, only if L1 gains | | $200 to $1,000 | | Beyond $1,000 | |

**Against the $100.** At the central estimates the counted items come to about $120 by the end of
S1b and S0-later's paid parts: over the $100, since the review corrected S1b's training cost
(finding 10; it was $90). The calibration measures that cost before the full run; the full run's
cap is then set so the running total stays under $100 (a smaller widening, or (a) at about $67
central instead of (c)), or the overrun goes to Kevin before launch (question 37). S0-later's paid
parts can wait until after S1b if room is short. If search (b) wins the comparisons, it fits only
at 10 bb/100 (question 29).

**Against about $1,000.** The new items come to about $830 central without L2 ($930 before
Mark 3's census lowered search's estimate, 4 Dec 2026). Under the gain-per-dollar bar (2.10)
each later item runs only when its expected gain clears the bar, so the envelope is a ceiling,
not a plan to spend it all. The search gate's cost depends mostly on the match budget (T4), on
AIVAT passing and on A2.

## 13. Decisions waiting on Kevin

### Decided by Kevin, 2 Dec 2026 (after the S1a free check)

Kevin's priority: strategic strength per dollar, and the strongest validated baseline kept. No
paid run beyond the benchmark below.

1. **The dense layout with the full running average everywhere: adopted, on conditions.** The
   snapshot mean after the flop failed BR6 at lab scale and is dropped. The full-average layout
   is accepted once it shows, before any paid training uses it: (a) strategy equivalence with the
   index layout (every regret and strategy sum bit for bit) on representative configurations:
   two, three and six players, the cloud trainer's settings (integer regrets, the floor, linear
   weighting, pruning), with and without limps, k10 and a larger bucket count where it fits;
   (b) BR6 and LBR6-wide-T on the lab file of each layout, within the tolerances pre-registered
   for them; (c) memory headroom: peak memory measured against the memory model, at k10 and
   projected to k200, with the margin on the 128 GB machine stated; (d) checkpoint recovery:
   stopped and resumed, bit for bit. The speed benchmark at k200 is approved, cap $1. The
   expensive strength test (the $10 no-worse run) is skipped only if (a) holds on the
   representative configurations; otherwise it comes back to Kevin.
2. **Limps: off for now; A, B or D not chosen yet.** Kevin asked first for a study of cheaper
   routes to limped pots without the 7.3 times larger blueprint (reading limps apart from
   limping ourselves, smaller abstractions or single-limper trees for limped pots, on-demand
   subgame solving, reusing Mark 3's parts, expanding only important branches, and how Pluribus
   and other published systems handled limps), each with memory, cost, limitations and
   complexity, and the EV lost to limp handling measured on Mark 3 against diverse opponents
   ($0; `runs/phase8b/s1a/LIMP_ALTERNATIVES.md`, to come). Limps stay off until cheap controlled experiments ($0, lab scale) show
   their marginal value: the EV lost to limps (hands with a limp, read as an open, against
   limping tables and LBR6-wide-T), how much preflop search (item 2c) recovers, and the
   multiway weaknesses left. The memory estimates (88 GB dense as built, 258 GB full average,
   about 77 GB index) are measured, not projected, before any paid training is proposed.
3. **A new testing rule, adopted.** Any change to how a strategy is stored, averaged,
   compressed or serialized must pass BR6 and LBR6-wide-T, besides the ordinary matches. Also,
   where they apply: strategy equivalence (bit for bit, or within a stated tolerance), checkpoint
   recovery, and a test at representative scale. Every stochastic test of this kind has its
   numerical tolerance written down before it runs.

### Decided by Kevin, 3 Dec 2026

4. **Decision speed is reported, never a gate** (2.12). No 10 s limit as a promotion requirement
   in the research phase; promising approaches aren't constrained by today's speed; every major
   engine version reports p50, p95, p99, worst case, fallbacks and deadline violations, measured
   at $0 (a cloud container or Kevin's Mac), reference-machine runs capped by Kevin first; the
   priority order in 2.12; deployment limits with L5.
5. **S1b's gate amendment and question 32** (`runs/s1b/AMENDMENT.md`, PR #167; put to him by
   the manager, his reply "yes"): the amendment as written (P's keep, drop or refer rule, the
   per-table reporting, the investigation rule, the repeats on disjoint seeds, the 2.5 SE bar
   unchanged, leave-one-out before the gate); question 32: anchor R0, Te 10 for LBR6 fcpa6, Te 20
   for LBR6-wide-T and LBR6-wide-H, plus the equal-budget reading on S1b's stage file nearest
   1,024M, reported only; and the added cost, put to him as about $9 to $25 (about $11 to $26
   once BR6 on Mark 3's second seed and boot were counted). Each paid run's cap still comes
   through the manager. BR6 on Mark 3 (the amendment's option 2, cap $4.80) was approved under
   his small-run rule the same day.

### Waiting on Kevin

1. **The gates table** (section 3), with every proposed threshold, size, seed block and MDE, and
   section 3.1's sizes and costs.
2. **The exploiter condition** (section 2.2): Te from the pilot's numbers (not +20 automatically), and the
   diverse set {LBR6, LBR6-wide-H, ABR6}, BR6 reported only.
3. **PIR-1.0** (section 6), including D5 (depth) and the two-player leaves (questions 13, 14).
4. **The trade-offs marked "to Kevin"** (section 7): T1 to T12, T14, T15, T17, T18, T22 to T25, T27.
5. **The gate budget for search** (section 4.5): 5 s on 28 cores for gate matches, 30 s by EV
   loss and one reported match, or another split.
6. **Caps**: S0-later's paid parts $12; Mark 3's measurement $12; the memory layout's no-worse
   run $10 (or as step 0 of S1b); S1b's calibration $10, its full run from the calibration.
7. **Older approved caps**: whether Phase 8b's and Phase 9 Stages 2 and 3's lapse (question 10;
   Fred has settled what counts against the $100), and the Phase 8 checks' placement (question
   25).
8. **Phase 9 Stages 2 and 3**: paused until Stage 1's O1 (proposed), then his call.
9. **Opponent sets** (section 2.6, question 9) and the sealed set's storage.
10. **The screening rule** (section 2.3): Benjamini-Hochberg at q = 0.10.
11. **The neural ladder's targets, budgets and time boxes** (section 5), and the instability
    tests.
12. **Kevin's Mac** for free checks and Mark 3's measurement ($0, hours of his machine), or the
    cloud for a few dollars.
13. **A3's no-worse cloud check**, already pending (A2 was adopted on 3 Dec 2026, 2.1).
14. **Havoc**: whether to ask the authors for a license (question 15).
15. Questions 7, 8, 11, 12, 16 and 17 of section 11.
16. **A human test**: strength against people stays unverified unless he names an authorized
    environment (rule 4).
17. **The six leaderboards** (2.7): the reference sets, which boards are gated, and the
    held-out tables after S1b (question 20); S1b's equilibrium board (question 21).
18. **The gain-per-dollar bar** (2.10, question 22).
19. **The leave-one-out rule** (2.9, question 23).
20. **The training-data quality limit** (5.0, question 24).
21. **S0-min's contents and order** (4.0) as written, and the sealed set defined now.
22. **The neural architecture comparison's shape** at N1 and N3 (5.2, 5.5): its budget and the
    eight-week time box for N3.
23. **The cheap comparisons and their selection rule** (4.2), with trade-off T27. **Decided
    (Kevin, 7 Dec 2026)**: the rule as 4.2 writes it, a transfer factor of 0.5 for lab-scale
    results; Te 20 for S1b.0's LBR6-wide-T guard (the lab comparisons); 3 runs an arm, read on
    LBR6-wide-T at 6,000 deals (E1b's counts), when two trainings are compared
    (`runs/s1b/b_lab/pf/NEXT.md`).
24. **The first paid run's gate if search wins** (question 29).
25. **Te**, from the exploiter pilot's numbers when it has run (2.2). Decided for S1b (3 Dec
    2026, decided item 5): 10 for fcpa6, 20 for wide-T and wide-H.
26. **Rotation of the development tables and the sealed set's log** (2.6, question 30), and the
    sensitivity tests (question 31).
27. **The sample sizes and costs** of section 3.1, condition by condition.
28. **The answers to the independent review** (section 15) and questions 32 to 37: the exploiter
    condition's anchor and its family-wise rate, fresh development tables at S1b, gate sizes of 2
    and 1 bb/100, the search budget's form and cost model, ABR6's spending, and the counted total
    of about $120 central. Question 32 decided (3 Dec 2026, decided item 5).
29. **Training noise** (2.11, `EVALUATION.md`, proposed 3 Dec 2026): the two questions, the lab
    bank, the pooled t with its guard, the three outcomes with their margins (δ and ν per metric,
    section 6 of that file), the looks and their calibrated level, the tier counts from the bank's
    measured training sd (`EVALUATION.md` 7.1), and whether the full-scale transfer check (about $8
    to $10) is wanted. Manager decision, 3 Dec 2026, under Kevin's guidance (Kevin can overturn
    each):
    - LBR6-wide-T is read on 6,000 deals a run at the 20 bb/100 margin in plans pre-registered
      from now on (post hoc to E1, whose verdict at 3,000 deals stands);
    - the bank's strategy files are not kept: the specs retrain the configuration at $0;
    - a no-pruning bank was built (E1b, results 6 Dec 2026, `experiments.md`; the E1 bank trains
      with pruning at -3M; item 30).
30. **Pruning in S1b** (T29; `runs/phase8b/cfr_pruning/AUDIT.md`, 3 Dec 2026): none,
    plain or importance-weighted. Recommended: **none, by route A** (one paid run, the arm
    chosen on the free evidence). At -3M pruning saves about 2% of a run to its stop rule
    (about $1); the large savings need a higher line, where the one lab screen of
    importance-weighted pruning lost on BR6 at matched compute. If pruning is kept: IW at -3M,
    after the $0 resume override and the monitoring of that report's section 7.
    **Decided (Kevin, 3 Dec 2026): no pruning in S1b.**

## 14. Sources

Checked on 2 Dec 2026 against arXiv, the publishers' pages or the PDFs (by a helper session for
this roadmap), unless marked "not checked". What each claims is paraphrased; no code from any of
them was read or copied.

- **[P] Pluribus**: Brown, Sandholm, "Superhuman AI for multiplayer poker", Science 365(6456),
  885 to 890, 2019. Checked: 48 mbb/game, SE 25, after AIVAT, five humans and one AI, 10,000
  hands; 32, SE 15, one human and five AIs; the blueprint 12,400 core-hours, 8 days on a 64-core
  server, under 512 GB; search on two Intel Haswell E5-2695 v3 CPUs, under 128 GB, 1 to 33 s a
  subgame (the core count, 28, is Intel's spec, not the paper's).
- **[PS] Pluribus's supplement**, as quoted in `runs/phase8b/README.md`, section 0. The memory
  layout's snapshot schedule is not checked here.
- Kim, Sandholm, "Heuristic Pathologies and Further Variance Reduction via Uncertainty Propagation
  in the AIVAT Family of Techniques", arXiv 2605.14261, May 2026, preprint. Checked: a critique of
  learned value functions in AIVAT-style estimators (implausibly low variance, contradictory
  tests when fitted to the data), with uncertainty propagation and inverse-variance weighting
  (about 24.5% lower SE, unbiased only with data-independent weights); tested on the public
  Pluribus hands; says the value function should be fixed before observing the evaluation data.
  Not a six-max AIVAT method as such.
- Li, Huang, "Safe Subgame Resolving in Multiplayer Games", arXiv 2611.25981, Nov 2026,
  preprint. Checked: a post-hoc certificate for uncorrelated multiplayer resolving of full-depth
  public subgames (four terms, a structural one zero only in constant-sum games); experiments on
  multiplayer Kuhn and 3-player Leduc; depth-limited resolving called the main open problem.
- Rudolph, Lichtle, Mohammadpour, Bayen, Kolter, Zhang, Farina, Vinitsky, Sokota, "Reevaluating
  Policy Gradient Methods for Imperfect-Information Games", ICLR 2026, arXiv 2502.08938. Checked
  (section 5.0 for the claim and its limits).
- Sokota et al., "A Unified Approach to Reinforcement Learning, Quantal Response Equilibria, and
  Two-Player Zero-Sum Games" (MMD), ICLR 2023, arXiv 2206.05825. Checked.
- Shapira, Rom, Shabtai, Katz, "Team of Rivals: Hierarchical Deep Reinforcement Learning and
  Behavior Cloning for Multiplayer Poker" (Havoc), AAMAS 2026. Checked; its code's repository
  exists with no license stated.
- McAleer, Farina, Lanctot, Sandholm, "ESCHER", ICLR 2023, arXiv 2206.04122. Checked.
- Timbers et al., "Approximate Exploitability: Learning a Best Response", IJCAI 2022 (arXiv
  2004.09677). Checked.
- Brown, Sandholm, Amos, "Depth-Limited Solving for Imperfect-Information Games" (Modicum), arXiv
  1805.08195. Moravcik et al., DeepStack, arXiv 1701.01724. Brown, Bakhtin, Lerer, Gong, ReBeL,
  arXiv 2007.13544. Brown, Lerer, Gross, Sandholm, Deep CFR, arXiv 1811.00164. Zarick et al.,
  Supremus, arXiv 2007.10442. Lisy, Bowling, LBR, arXiv 1612.07547. Burch et al., AIVAT, arXiv
  1612.06915. Brown, Sandholm, Discounted and Linear CFR, arXiv 1809.04040. Brown, Sandholm, safe
  and nested subgame solving, arXiv 1705.02955. Heinrich, Silver, NFSP, arXiv 1603.01121. Lanctot
  et al., PSRO, arXiv 1711.00832. Perolat et al., R-NaD (DeepNash), arXiv 2206.15378. Schulman et
  al., PPO, arXiv 1707.06347. Anthony, Tian, Barber, expert iteration, arXiv 1705.08439. Schmid et
  al., Student of Games, arXiv 2112.03178. Zhao et al., AlphaHoldem, AAAI 2022. Li, Fang, Huang,
  RL-CFR, ICML 2024, arXiv 2403.04344. All checked (identifiers and titles).
- **Unverified** (not checked for this roadmap; cited as background only): Brown, Sandholm, Libratus, Science
  2018; Ganzfried, Sandholm, action translation (IJCAI 2013) and safe opponent exploitation
  (2015); Johanson et al., restricted Nash responses (2007) and data-biased responses (2009);
  Benjamini, Hochberg, false discovery rate (1995); NexusGTO (2026, self-reported, not peer
  reviewed, as in `IDEAS.md`).
- This repository: `experiments.md` (Phases 6 to 9 and the 1 to 2 Dec entries),
  `runs/phase8/README.md`, `runs/phase8/g4_diagnosis/`, `runs/phase8b/README.md`,
  `runs/phase8b/turn_rate.md`, `runs/phase9/README.md`, `runs/phase10/README.md`, `IDEAS.md`,
  `STATE_OF_THE_ART.md`, `BENCHMARKS.md`, the crate READMEs.

## 15. Answers to the independent review (safeguard 4)

The review: PR #120, `docs/research/runs/roadmap_review/REVIEW.md`, by a fresh session given only
this plan (at commit 43bbf0e) and the code; 15 findings, ranked. Fred's steer (2 Dec) adopted the
top five and asked for an answer to each. Every finding is adopted; none is rejected. Where an
answer changes a gate or rule beyond Kevin's decisions, it is a proposal, and the question for
Kevin is named.

| # | Finding (severity) | Answer | Where |
| ---: | --- | --- | --- |
| 1 | The pooled held-out-table SE is about 31% too small: the tables share their decks (High) | **Fixed on 23 Dec 2026, not before.** This row said it was fixed, with a test; it wasn't, until the engineering audit found it (`--shared-cards` replays the runs from before; tests in `app/tests/test_table_cards.py`). Checked here: the review's `table_correlation.py`, run again on G4's saved runs, gives the same figures (pooled SE 2.35 and 2.32 as `compare.py` pools it, 3.08 and 3.05 with the deck as the unit). Each table gets its own decks (the table joins the hand seed, with a test that the pooled SE equals the deck-clustered SE when decks are shared). That costs nothing and keeps 665 a hand valid, so the table sizes stand; where decks stay shared, the deck is the unit (about 870 a hand, 1.7 times the hands). S1a's screens get the same fix. G4's verdict stands (z -12.3 and -13.3 corrected) | 2.1, 3, 3.1, 4.0, 10 |
| 2 | Leave-one-out on the held-out tables chooses S1b's components (High) | **Fixed.** Leave-one-out runs on the training tables, LBR6-wide-T and the arena; on the held-out tables it is reported only. If Kevin wants the held-out tables able to remove a component, each removal goes to him and the re-gate runs on fresh development tables | 2.9, 3, 4.3, 9 |
| 3 | LBR6-wide (and Mark 3) are used both to choose and to judge (High) | **Fixed.** Every exploiter and Mark is placed in one set. Two disjoint grids: LBR6-wide-T (screens, size placement, leave-one-out, free checks) and LBR6-wide-H (gates only, fixed now, never run before a gate; the pilot uses LBR6-wide-T as its stand-in). The out-of-distribution sizes are disjoint from both, and a grid that has judged a promotion retires to training. Mark 3 stays in training; its field is also the equilibrium board's reference, a stated exception (a strong balanced field, not a style) | 2.2, 2.6, 2.7, 3, 4.0, 8, 9 |
| 4 | The exploiter condition fails an equally robust candidate most of the time; its sizes rest on a misread (High) | **Fixed.** One family-wise false-fail rate (20%, proposed) across all exploiter conditions and repeats, each Te derived from it (3.6 SE with four conditions, 3.8 with six); strata by players in the pot reported, not judged; the 230,000 hands are a paired count; the pilot measures the sd paired and unpaired and LBR6's speed, and every exploiter cost line is marked a placeholder until then. The anchor (R0 or a fixed ceiling) goes to Kevin | 2.2, 3, 7 (T15); question 32 |
| 5 | Cheap gates are capped at 5 bb/100; S1b's equilibrium condition will likely fail a good candidate (Medium-high) | **Fixed, as a proposal.** The B0 arena and the held-out tables sized for 2 bb/100 (268,000 deals; 1,230,000 hands), the equilibrium arena for 1 (1,072,000 deals, minutes), search conditions at 5; the pilot may raise N as well as lower it; chunked runs take one seed a chunk, sized so a run and its repeat fit a sub-block. S1b's gate and repeat go from $8 to $20 to $13 to $27 | 2.4, 3, 3.1, 4.3, 7 (T16); question 34 |
| 6 | Nothing checks, before the money, that the winner can pass its absolute gate against B0 (Medium-high) | **Fixed.** S1a reports R0 against B0 on the seven training tables ($0); S1b.0 writes the winner's projected reading against B0 and sends it to Kevin before any paid step if it is short of the gate's bar; S0-min item 7 is the decision point for L3 (over half the loss from strategy, proposed); the free check reports against B0 and adds a lab-baseline arena | 4.0, 4.1, 4.2, 4.3, 8 |
| 7 | The S1b.0 selection rule can't be applied as written (Medium) | **Fixed.** One yardstick for all four candidates: a lab-scale paired match against a lab R0 at matched core-hours on the training tables and LBR6-wide-T, with a p value for Benjamini-Hochberg; the bank's weighted EV loss beside it; a numeric transfer factor (0.5 proposed, an opinion) and the cost, all pre-registered | 3, 4.2 |
| 8 | The search cost estimates contradict each other and Phase 8b's (Medium) | **Fixed.** The choice is stated: a fixed iteration count for each kind of decision, the slowest 5 s on 28 cores; multiway flops and turns spend all of it, since they don't converge in 5 s (the turn measurements). One model is used throughout, 8b's formula: 18 to 320, central about 100 core-seconds a deal (8b's own 31 assumed decisions stop well under the cap; that is now the low case). A census on Mark 3 at $0 narrows it before S1b.0 ranks (b). Search at scale $55 to $490, central $180 ($120 on AIVAT); (b) as the first paid run about $230 central at 5 bb/100, $70 at 10. Sections 2.10 and 4.5 now agree | 2.10, 3.1, 4.2, 4.3, 4.5, 7 (T4), 12; question 35 |
| 9 | Steps depend on code that isn't built, with no build step or days (Medium) | **Fixed.** A build list with days (4.2): S3c, S3d and the limit merged, S2's leaf tables, S4, S5, rake in `run_match` and `b0_arena.py`, a depth option, PIR-1's parts; before S1b.0 for (b), before the search step for PIR-1. PIR-1's comparison moves from S1b's report to the search step. The build status is corrected (#112 is merged too; S3f is PR #122) | 0, 2.7, 3, 4.2, 4.5, 10 |
| 10 | S1b's training cost and memory: the plan's own checks point higher (Medium) | **Fixed.** Training 10 to 65 times `six-lean`'s work, central 25 (Pluribus's rate is the high end: it overpredicts `six-lean` itself 4 to 7 times): (c) $44 to $197, central $89; (a) $38 to $124, central $67; the calibration 64 to 160 core-hours, $4 to $10 (cap $10 proposed). The file size follows slots: 59 to 88 GB (41 to 47 GB for (a)), mapped in every gate process; (a) planned on the 512 GB machine unless the export fits; 4.1's 70 GB marked as the model (32.6 GB measured). The counted total is now about $120 central, over the $100: the calibration decides, and an overrun goes to Kevin | 0, 4.1, 4.3, 12; question 37 |
| 11 | The four held-out tables already shaped the fixes they will judge (Medium-low) | **Adopted.** The four stay (Kevin's addendum); fresh development tables (F1's bots, new parameters, never looked at) are reported beside them at S1b; whether they are gated goes to Kevin | 2.6, 3, 4.3, 9; question 33 |
| 12 | Two trade-offs are measured on the wrong opponents (Low-medium) | **Fixed.** The memory layout's no-worse run adds the seven training tables, paired; each doubling of the scaling curve adds the training tables and LBR6-wide-T | 2.10, 3, 4.1, 4.3, 7 (T13) |
| 13 | The leak test and the sealed set each need one more sentence of design (Low-medium) | **Fixed.** The leak test replays the same public history with only the hidden cards swapped and the agent's seed held; the sealed set's spec and its bots' code live in a private repository of Kevin's, the sha256 of both committed here, and its only earlier use is a smoke test reporting pass or fail | 2.6, 3, 4.0 |
| 14 | ABR6 is paid neural training; the money rule says none before N3 (Low) | **Adopted.** Stated as a measuring tool outside 5.0's rule (proposed), with Kevin's yes | 5.0; question 36 |
| 15 | Factual slips (Low) | **Fixed.** The tables ran on 64 workers (1.1 to 1.7 core-hours per 20,000 hands); the 230,000 hands are paired; #88, #95, #98 and #112 are merged; the variance run's central (about $1.30) is noted, counted at its $3 cap; the 1,024M file's egress (a few dollars at most, asked first) is noted on the "$0" items; 2.10 and 4.5 agree on search's cost | 2.2, 2.5, 3.1, 4.0, 4.1, 10, 12 |
