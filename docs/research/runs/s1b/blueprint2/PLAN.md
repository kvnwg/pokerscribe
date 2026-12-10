# S1b: a stronger base blueprint, the plan (10 Dec 2026)

A worker for Manager Fred, 10 Dec 2026. $0: nothing here is paid or launched, and nothing is
promoted. It proposes how to get a stronger base blueprint than R0-P (Mark 3 with the
never-all-in read) for S1b, priced and ready to build, so that it can start alongside the
r0_search result (`../r0_search/PLAN.md`) or as soon as that result says search alone ((b),
now S_pf) falls short of S1b's table bar. Every paid step's cap goes to Kevin, with the four
quality safeguards (`CLAUDE.md`). Figures are bb/100, plus or minus one standard error, unless
marked otherwise.

**Status: a draft in progress (PR #237 stays a draft).** Manager Fred (10 Dec) made this file the
synthesis of two more workers' results, to be folded in when they land: the richer-game design
(`DESIGN.md` here: menus, preflop multiway and limps, buckets, memory, engine changes) and a lab
measurement of whether richer menus overtake the current one with more training
(`crossover/` here). Until then Routes 2 and 3 rest on the evidence already in the repository
(t256, the limp studies) and Route 1 is the recommendation. Kevin's guidance relayed the same day:
take more time on the foundation and prefer thorough evidence, independent review and tests over
speed (so A0 now repeats its main comparison on fresh decks, A0's job code gets a fresh-session
review as well as A1's, and A1 waits for the free check and for the crossover reading); the
finished app must decide in under 10 s always, with the blueprint as the fallback (reported here,
not a gate in research: section 10); and an L3 opponent-adaptation layer, being designed now,
plugs into search on whatever base this plan builds.

## 0. In one page

- **Where R0-P loses** (section 1): about 57% of its loss to B0 at the training tables comes from
  hands where someone limped (the limp is read as a 2.5bb open), mostly at stations and fish247;
  about 38% from unlimped preflop play, mostly at maniacs and stations; postflop play in
  unlimped pots, off-menu bets and all-in misreads are each under 0.5 a table on average. Much of
  the limp share is B0 exploiting limpers (B0 wins +111 at stations, the blueprint loses there),
  which no blueprint fixes.
- **What helps** (section 2): search (S_pf, adopted 9 Dec) is the largest single fix; more
  training of the same tree is next, and it gains most where R0-P loses most (stations,
  maniacs); bigger preflop menus, limps in the tree, more bet sizes and more card buckets are
  each small, or negative at matched compute (section 3).
- **Recommended: Route 1, Mark 3 trained on.** The same six-lean tree and k200 buckets as Mark
  3, continued from Mark 3's own run (its 4,096M checkpoint) to 16,384M or 32,768M iterations,
  with pruning off from the resume (T29), doubling by doubling under the roadmap's scaling-curve
  rule (ROADMAP 2.10). It starts with **A0**, a $2 reading of the 2,048M and 4,096M files that
  Mark 3's calibration already wrote and nobody has measured at the tables.
  - Cost: central **$28** (the curve rule stops at 16,384M) to **$48** (32,768M), slow **$63**;
    caps $4.80 (A0), $60 (A1, the training) and $8.40 (the new base's leaf tables), $73.20 in all.
  - Time: about 1.5 to 2.5 days from A0's launch to the new base's leaf tables at today's
    72-vCPU quota (one 64-vCPU machine at a time); a higher quota lets A0 and A1 run beside the
    r0_search and S1b runs but does not shorten the training itself.
  - Expected gain at the blueprint level, at the training tables: about **+5** over R0-P
    (plausible +2 to +8), most of it from the 4,096M file that already exists (+4, +1.5 to
    +6.5), which A0 measures directly at full scale. With S_pf on top, the share of a blueprint
    gain that survives search is not measured; an optional $0 lab check gives it.
  - Kevin's decisions: A0 (pre-authorized as a small run, or $0 on his Mac); after A0, A1's
    cap; continuation or a fresh unpruned run (+$5 to +$7); whether the per-dollar bar may stop
    the series early.
- **Not recommended now**: Route 2, the re-raise preflop menu (Q_re) at full scale (about $300
  central, about +1 over Route 1 at equal training, below the per-dollar bar by a factor of
  about 6), and Route 3, limps for every player in the tree (about $680, about +0.5).
- **Said once**: no blueprint route closes the -18.3 alone. With S_pf at its projected +7.2 to
  +14.4 and Route 1's +5, the central projection is about -4, reaching the +1.5 bar only if
  every range lands near its top. The rest looks like B0's exploitation of the bots, which is
  opponent modelling (the roadmap's L3, later) or the decision note's option 3 (re-aim the
  comparison); both are Kevin's.

## 1. Where R0-P loses to B0

### 1.1 Sources

- `../mac_r0p/RESULT.md` (4 Dec, Kevin's Mac): R0-P minus B0, 6,000 hands a table, replayed 6
  times. Training tables pooled **-18.3 ± 2.5**; held-out -14.9 ± 3.5 (reported only).
- `../../s0/mac_mark3/results/split/analyze.txt` (3 Dec, the "No all-in reads" run, the same
  agent as R0-P on other decks, pooled -19.4 ± 3.3, agreeing with 4 Dec at z +0.27): for every
  table, the hands where B0 and the blueprint part, credited to the first decision where they
  part (street, facing a bet or not, B0's and the blueprint's actions) with flags for a limp read
  as an open, a misread all-in and an off-tree decision. The 14 most negative and 4 most positive
  categories of each table are listed; the rest is "unlisted".
- Aggregated here by street and flag (a scratch script over `analyze.txt`; nothing re-run).

### 1.2 The split (bb/100, replayed 6 times, 6,000 hands a table)

| Table | Total | Preflop, no limp | Preflop, facing a limp read as an open | Preflop, misread all-in | Preflop, off tree | Postflop, no limp | Postflop, limped pot | Unlisted | Hands with a limp read as an open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| mixed | -6.3 ± 6.5 | -6.3 | -2.8 | 0.0 | 0.0 | +1.3 | 0.0 | +1.5 | 27% |
| stations | -83.5 ± 11.9 | -16.1 | -30.6 | 0.0 | 0.0 | -0.5 | -21.7 | -14.6 | 65% |
| nits | +9.2 ± 3.1 | +6.1 | -0.7 | 0.0 | 0.0 | +0.1 | -0.1 | +3.8 | 10% |
| tags | +3.2 ± 3.9 | +1.3 | -0.8 | 0.0 | 0.0 | -0.2 | 0.0 | +2.9 | 7% |
| lags | -4.5 ± 5.4 | -3.6 | -2.9 | -0.2 | 0.0 | -2.1 | 0.0 | +4.3 | 13% |
| maniacs | -34.9 ± 9.1 | -26.9 | -2.6 | -3.1 | -0.7 | -1.0 | 0.0 | -0.6 | 20% |
| fish247 | -19.3 ± 5.2 | -6.3 | -11.9 | 0.0 | 0.0 | +1.1 | -3.0 | +0.8 | 61% |
| **mean of the seven** | **-19.4** | **-7.40** | **-7.47** | **-0.47** | **-0.10** | **-0.19** | **-3.54** | **-0.27** | |
| heldout (held-out) | -12.6 | -7.2 | -3.4 | -0.9 | 0.0 | -2.1 | -0.6 | +1.6 | 30% |
| regulars (held-out) | -17.3 | -11.1 | -3.6 | 0.0 | 0.0 | -3.3 | 0.0 | +0.7 | 23% |
| switchers (held-out) | -43.8 | -25.1 | -6.0 | -0.9 | 0.0 | -5.0 | -3.5 | -3.3 | 43% |
| wildcards (held-out) | -20.7 | -15.9 | -7.6 | 0.0 | 0.0 | +0.1 | 0.0 | +2.7 | 37% |

Read with care: a hand is credited to its first parting decision, so a category carries the
later decisions of its hands as well; it is an attribution, not a causal value. The categories
have no SEs of their own (each table's total has SE 3 to 12).

### 1.3 What it says

- **By pot type**: hands with a limp (read as a 2.5bb open) carry about -11.0 of the -19.4
  (57%): -7.47 preflop and -3.54 postflop. Most of it is stations (-52.3 of its -83.5) and
  fish247 (-14.9 of -19.3), the two tables where 61% to 65% of hands have a limp read as an open.
- **Unlimped preflop** carries -7.40 (38%): maniacs -26.9, all facing a raise (both re-raise
  but to different sizes, -10.7; the blueprint re-raises where B0 folds, -6.9; it folds where B0
  calls, -6.8; this is where a re-raise menu would act, and Q_re's lab gain is largest at maniacs,
  +7.5), stations -16.1, mixed -6.3, fish247 -6.3, lags -3.6; it wins at nits (+6.1) and tags
  (+1.3).
- **Postflop in unlimped pots** is about even (-0.19), so the blueprint's postflop play against
  these bots is not where it loses; that is also where search acts first, and search still gains
  there in the lab (section 2), because it plays better than B0's rules, not only less badly.
- **Off-menu bets at the tables**: off-tree decisions are 0.3% to 5.2% of the agent's decisions
  after the N read, and the categories flagged off tree sum to -0.10 a table. The bots' sizes
  rarely leave the tree. Off-menu exposure is large against an exploiter (LBR6-wide-T wins
  +320.3 ± 17.5 against Mark 3, 70% of its edge over fcpa6 before the flop), which is a
  robustness question, not this table loss.
- **All-in misreads**: -0.47 a table on average, -3.1 at maniacs; R+ (Amendment 3's near-all-in
  read, the r0_search arm) addresses these already.
- **Multiway preflop** is not separable from these records (they keep no count of players in the
  pot). Two indirect signs: the limp rows at stations and fish247 are mostly multiway (several
  bots limp), and 57% to 59% of the off-menu preflop decisions in the lab are in pots of three or
  more, which S_pf (pots of two) leaves translated. A $0 tool change and a rerun of the split on
  Kevin's Mac would separate it; not needed for this plan.
- **B0's own edge**: at stations B0 wins +111.2 raw while the blueprint loses (-13.2 raw); B0's
  rules isolate and value-bet limpers, which is exploitation of these bots. The lab's
  first-decision exploit (+8.84 ± 0.91, fish247 +43.84, `../../phase8b/s1a/LIMP_APPROX.md`) is
  the same thing: opponent modelling, which a better equilibrium approximation does not buy.

## 2. What each fix would recover

Projected gain over R0-P at the seven training tables, against B0. "Lab" figures are k10 lab
files measured at the same seven tables; the projection multiplies a lab gain by a transfer factor
(0.5 proposed, 1.0 for figures measured on Mark 3 itself).

| Fix | Where it acts (section 1) | Evidence | Expected at the tables | Uncertainty |
| --- | --- | --- | --- | --- |
| S_pf: search on every postflop decision and preflop in pots of two (adopted 9 Dec) | unlimped preflop in pots of two, every postflop decision | lab +13.2 ± 2.2 on the lab R0 (64M), per table for (b): stations +36.0 ± 10.9, mixed +15.8, maniacs +15.1, lags +12.0, fish247 +5.1, tags +5.0, nits +5.0; option B: S_pf beats (b) by +0.92 ± 0.34 pooled | +7.2 (0.5) to +14.4 (1.0), as option B's entry projects | r0_search measures it at full scale (G, H) |
| More training of the same tree (Route 1) | everywhere the blueprint plays; most at stations and maniacs | lab R at 256M against R at 64M: +5.5 ± 0.7 pooled (mixed +4.5, stations +13.3, nits +0.5, tags +3.3, lags +4.6, maniacs +8.0, fish247 +4.5); doublings +6.4, +3.7, +1.8 (a ratio of about 0.53 a doubling); at full scale Phase 8's arena doublings +19.9, +8.1, +3.5 | 4,096M file: about +4 (+1.5 to +6.5); trained on to 32,768M: about +1.5 more (+0.5 to +2.5) | mapping Mark 3 onto the lab by iterations per information set (Mark 3's 1,024M is about the lab's 56M, its 4,096M about the lab's 222M) and the transfer factor; A0 removes most of it for $2 |
| Re-raise preflop menu, Q_re (Route 2) | unlimped preflop (re-raise sizes), off-menu exposure | lab Q_re against R at matched iterations: -13.0, -6.8, -1.7 (32M to 128M), -3.7 ± 0.8 at 256M (G256), closing +1.7 ± 0.8 a doubling; at about equal iterations per information set Q_re at 256M beats R at 64M by +1.8 ± 0.8, against +1.1 for R's own equivalent training; LBR6-wide-T falls 96 (no search) | about +0.5 to +1 over Route 1 at equal training per information set; negative at equal compute | lab only; overlaps S_pf's preflop search |
| Limps for every player in the tree (Route 3) | limped pots (-11.0 by attribution) | lab: no gain at equal iterations (-0.16 ± 0.84); ceiling about +3.0; limp-hu +0.42 ± 0.05 | about 0 to +1 | much of the limp loss is B0's exploitation, not a blueprint error |
| More bet sizes, (c), on Mark 3's tree | off-menu sizes on the tree | menu error 0.121 ± 0.027 on Mark 3 | about +0.1 | small |
| More card buckets, (d) | everywhere | bucket error 0.259 ± 0.064 on Mark 3; Phase 5: more buckets don't show in LBR | about +0.3 | small |
| All-in reads (R+) | misread all-ins (-0.47) | Amendment 3 | already in R+ | |
| Opponent modelling (not a blueprint fix) | limped pots, maniacs | B0's raw edge at stations, the lab's first-decision exploit | the residual | out of scope (L3) |

## 3. Settings shown not to help (or not yet)

- **Bigger preflop menus at matched iterations**: Q_re -3.7 ± 0.8 at 256M lab (G256); Q_op
  -7.3 ± 0.8 at 64M and -4.0 at 128M with the pace slowing; Q_re -6.8 ± 0.9 at 64M; the joint
  menu doesn't fit the lab (`../preflop/results/README.md`). They gain only at equal training
  per information set, which costs 2.6 to 3.2 times the tree and about 4.6 times the compute.
- **More card buckets**: Phase 5 (more buckets don't show in LBR; 200 kept); on Mark 3 the
  bucket error is 0.26 ± 0.06.
- **Limps in the tree at equal iterations**: -0.16 ± 0.84 (P2); the cheap limp reads (post,
  pre, one, hupost) are not material; limp-hu +0.42 ± 0.05.
- **Repair flags**: L (last node) regresses; P (purification) off by Kevin's decision.
- **Storage**: snapshot-mean dense averaging fails BR6; IW pruning at -30,000 is 4.48 ± 1.70
  more exploitable by BR6 (z 2.64).
- **k5 patch**: can't tell.
- **Pruning** (for continuing a pruned run): E1b, no pruning minus pruning, exploiters' winnings:
  LBR6-wide-T +2.45 ± 3.19, fcpa6 +1.29 ± 0.93, BR6 +1.39 ± 0.70; every estimate leans
  slightly towards pruning and no interval excludes 0. Kevin's no-pruning choice for S1b (T29)
  rests on the audit, not on strength.
- **Dense layout for speed**: 1.92 times the index's speed from 1M to 64M at k200, falling
  (2.35, 2.02, 1.72) and not measured after pruning starts; a change of storage, so it would
  need BR6, LBR6-wide-T, equivalence and recovery checks (Kevin, 2 Dec). Not used here.

## 4. The routes

Prices (Spot, us-central1): c4a-highcpu-64 $1.537 an hour (the r0_search judged run's figure
from Kevin) plus about $0.06 for disk and address, so **$1.60 an hour**; c4a-highmem-64 $2.342
plus about $0.08, **$2.42 an hour**. Speeds from Mark 3's calibration
(`../../phase8/results/calibration/`): 359,835 iterations a second over the run, 462,090 over its
last third (pruning on from 140M); pruning saved about 6.7% of nodes from 128M to 4,096M (ceiling
14.6%) and saves more later, so with pruning off: **central 410,000 a second, slow 330,000**.
Table play at full size: about 0.15 core-seconds a hand for a blueprint pair at the tables (the
r0_search pilot's R-against-B0 shards: 0.085 to 0.23), slow 0.25.

### Route 1 (recommended): Mark 3 trained on

The same game as Mark 3 (six-lean menu, k200, 100bb, 1,384,710,084 information sets), the same
read as r0_search's R arm (R+: `read=never-all-in+near-all-in&map=1` with the k200 tables).

**A0, the reading of the files that already exist.** Mark 3's calibration ran to 4,096M and kept
`strategy-2048000000.bps` and `strategy-4096000000.bps` (5,881,958,696 and 5,881,958,700 bytes
in `stages.jsonl`). Phase 8's Check 1 (these files against 1,024M; Kevin approved it under $5 on
1 Dec) was never run, and it judged the files as built, without reads, on the held-out tables.
A0 asks S1b's question instead: each file against R+ at the seven training tables, with the
exploiter guards (section 6), and the 4,096M comparison repeated on fresh decks so that the
base choice repeats (Kevin's thoroughness, 10 Dec). One c4a-highcpu-64 run: boot and files
0.35 h, tables 0.8 h (three comparisons of 420,000 hands, about 52 core-hours), LBR6 and arena
0.2 h, uploads 0.15 h: **about 1.5 h, $2.4 central; 2.65 h, $4.2 slow; cap $4.80** (under the
small-run rule: $5 and 3 hours). Alternatives: an 8-vCPU machine beside a 64-vCPU run (it fits
the 72-vCPU quota today), about 8 hours and $2.2 (13 hours and $3.5 slow), which takes Kevin's
cap because it runs over 3 hours; or Kevin's Mac, $0 machine time, about 8 hours on 8 cores,
plus about $0.71 to $1.41 of egress for one or two files (Mark 3 is already there).

**A1, the training.** Continue Mark 3's run from its 4,096M checkpoint, copied into a new run
folder (Mark 3's own folder only read), with pruning off from the resume (a $0 override build,
`../../phase8b/cfr_pruning/AUDIT.md` 7.1), to 8,192M, 16,384M and 32,768M, each doubling read
against the file before it and continued only under the curve rule (section 7).

| A1 step | Training (central / slow) | Reading pause | Cost to here, central |
| --- | --- | --- | --- |
| boot, copy and load the 61.6 GB checkpoint | | | 0.5 h, $0.8 |
| 4,096M to 8,192M (D1) | 2.8 h / 3.5 h | 0.4 h | 3.7 h, $5.9 |
| 8,192M to 16,384M (D2) | 5.5 h / 6.9 h | 0.4 h | 9.6 h, $15.4 |
| 16,384M to 32,768M (D3) | 11.1 h / 13.8 h | 0.4 h | 21.1 h, $33.8 |
| BR6 on the last file (4 Dec's budget, $3.32 then), preemptions (1 central, 3 slow), saves, uploads | | | |
| **A1 in all** | **19.4 h / 24.1 h** | | **$19.2 if it stops at 16,384M; $38.7 to 32,768M; $50.6 slow** |

A1's cap: **$60** (about 1.2 times the slow case to 32,768M), so the curve rule, not a second
approval, decides where it stops. Fallback if the checkpoint isn't there or main's trainer can't
resume it: a fresh run of Mark 3's spec without pruning, about 3.4 hours (4.5 slow) and $5.5
($7.2) more; it also yields unpruned 1,024M to 4,096M files, so pruning's effect at full scale
gets measured on the way.

**The new base's leaf tables** (for S_pf on it in S1b's launch): the r0_search judged build
run's pipeline on the chosen file, 16M deals, at most 4.4 hours, about **$6.8, cap $8.40**. This
replaces the Mark 3 leaf build S1b would otherwise reuse; S1b's own launch is priced in its own
plan.

**Route 1 in all**: central **$28** (A0 $2.4, A1 to 16,384M $19.2, leaf $6.8) to **$48** (A1 to
32,768M); slow **$63**; caps **$73.20** in three runs.

**Wall time.** At today's 72-vCPU global quota only one 64-vCPU machine runs at a time, so A0, A1
and the leaf build queue with r0_search's judged runs (build 4.4 h, play 1 to 3 h): about 1.5 to
2.5 days from A0's launch to the new base's leaf tables, plus Kevin's decision gaps. A0 can run
now beside a 64-vCPU run on an 8-vCPU machine (64 + 8 = 72). At a higher quota (136 vCPUs or
more, two 64-vCPU machines; Kevin's request for C4A 96 was refused 5 Dec), A0 and A1 run beside
the other runs; A1 itself is not shorter, since one trainer runs on one machine and C4A's largest
shape (72 vCPUs) is about 1.1 times as fast for 1.125 times the price.

**Expected gain** (blueprint level, at the training tables, over R0-P):
- A0's 4,096M file: about **+4** (+1.5 to +6.5). Basis: the lab's R222 against R56 is about
  +6.3 by interpolation of the t256 doublings; transfer 0.5 to 1.0; the mapping by iterations per
  information set is crude (Mark 3 visited 10% to 13% of its information sets by 1,024M to
  4,096M, the lab far more), hence the wide range. A0 measures it at full scale (SE about 0.7).
- A1: the doublings shrink by about 0.53 each (lab +6.4, +3.7, +1.8). With A0's last doubling
  g = d4 - d2 at about +1.6 (central): D1 +0.85, D2 +0.45, D3 +0.24; about **+1.3** to 16,384M
  and +1.5 to 32,768M (+0.5 to +2.5).
- In all, about **+5** (+2 to +8), most of it at stations and maniacs if the lab's per-table
  pattern carries over.
- Under S_pf, the part that survives search (alpha) is unknown: search replaces the blueprint's
  postflop play but keeps its preflop play in pots of three or more, its leaf values and its
  model of the opponents. Alpha 0.5 to 1.0 gives +2.5 to +5 on top of S_pf. The optional $0 lab
  check in section 8 measures it.
- Gain per dollar: about +5 for $28 to $48, 0.10 to 0.18 bb/100 a dollar, above the proposed
  bar (0.025); A1 alone, about +1.3 for $19, 0.07, above the bar but under its "+2 in all" line
  (section 5, decision 3).

**How it is measured**: A0 (section 6); each doubling against the one before (section 7); BR6 on
the final file; then S1b's gate on the searcher built on it (held-out tables, B0, exploiters,
BR6), as S1b's plan already sets out. Nothing in this route is judged on the held-out tables
before S1b's gate.

### Route 2 (conditional, not recommended now): Q_re at full scale

The six-lean-reraises menu (Q_re) on k200: 4,374,137,660 information sets (3.16 times
six-lean), 177.6 nodes an iteration against 144.0, dense 113 GB, index 93 to 187 GB, checkpoint
about 196 GB, strategy 18.8 GB, two-player turn starts 46,344 (4.06 times). It needs a
c4a-highmem-64 (512 GB).

- **First, at $0**: a lab case-B check (Q_re against R to the lab's 1,024M, three runs an arm,
  LBR6-wide-T at 6,000 deals; about 100 container-hours). The projected crossing at matched
  iterations is about 1,200M lab; the route is worth pricing only if it confirms.
- **Calibration** (a short k200 run to 64M for speed and memory): about 1.5 h, $3.6, cap $5.
- **Training**, central 300,000 iterations a second (1.47 times R's time an iteration in the
  lab), slow 200,000: to the 4,096M-equivalent (2.96 iterations an information set, 12,950M)
  12 h / 18 h, about **$34 / $56**; to the 32,768M-equivalent (103,500M) 96 h / 144 h, with
  196 GB checkpoint saves (45 to 60 s, past Spot's 30 s notice) and more preemptions, about
  **$256 / $397**.
- **Leaf tables**: about 4 times Mark 3's (478 GB at f32 and 16 lanes), so f16 on disk and in
  memory (about 239 GB, read "C" passed the lab's no-worse test); build about 17.6 h on the
  highmem machine, $30 central, $43 at most.
- **In all**: about **$300 central, $460 slow, cap about $500**. Wall time at 72 vCPU: about 4.5
  to 7 days of training plus about a day for the leaf build, after about 4 days of lab check; a
  higher quota does not shorten it.
- **Expected gain**: about +1 over Route 1 at equal training per information set (0 to +2.5:
  +0.7 ± 1.0 lab at 256M, more if its matched-iteration trend of +1.7 a doubling holds), part of
  it overlapping S_pf's preflop search. About 0.004 bb/100 a dollar over Route 1, a sixth of the
  proposed bar. Robustness: LBR6-wide-T falls 96 in the lab without search.

### Route 3 (not recommended): limps for every player

Six-lean with limps for everyone: 10,068,336,284 information sets (7.27 times), 188.0 nodes an
iteration, index 214 to 430 GB, checkpoint about 448 GB, strategy 43 GB, turn starts 52,969
(4.64 times). At the edge of a c4a-highmem-64 late in the run (the index grows with visited
sets); a c4a-highmem-72 (576 GB) would take the whole 72-vCPU quota. Training at about 300,000 a
second (slow 200,000): to the 4,096M-equivalent (29,800M) about 28 h / 41 h, $79 / $128; to the
32,768M-equivalent (238,600M) about 221 h / 331 h with long checkpoint writes, about **$620 /
$940**; leaf tables (f16 about 273 GB) about $50. **In all about $680 central, $1,000 slow**,
11 to 17 days. Expected gain over Route 1: about +0.5 (-1 to +3); the lab shows no gain at equal
iterations. Six-lean-reraises with limps (30.05B sets, dense 781 GB) does not fit 512 GB.

### The three side by side

| | Route 1 | Route 2 | Route 3 |
| --- | --- | --- | --- |
| Tree | Mark 3's: six-lean, k200, 1.385B sets | six-lean-reraises, 4.374B (3.16 times) | six-lean with limps, 10.07B (7.27 times) |
| Machine | c4a-highcpu-64 | c4a-highmem-64 | c4a-highmem-64 at its limit, or -72 |
| Cost, central | $28 to $48 | about $300 | about $680 |
| Cost, slow | $63 | about $460 | about $1,000 |
| Caps | $73.20 in three runs | about $500 | about $1,100 |
| Wall time at 72 vCPU | 1.5 to 2.5 days | 6 to 9 days, after a 4-day lab check | 11 to 17 days |
| At a higher quota | runs beside other runs; not shorter | not shorter | not shorter |
| Expected gain, blueprint, at the tables | about +5 over R0-P (+2 to +8) | Route 1's plus about +1 (0 to +2.5) | Route 1's plus about +0.5 (-1 to +3) |
| Gain a dollar, over the route before | 0.10 to 0.18 | about 0.004 | about 0.001 |
| First evidence | A0 at full scale, $2 | a $0 lab check | the lab: no gain at equal iterations |

## 5. Recommendation and the decisions for Kevin

**Recommended: Route 1.** A0 first (now, beside r0_search), then A1 under the curve rule, then
the new base's leaf tables, so that S1b's launch builds S_pf on the stronger base. Routes 2 and 3
stay unpriced beyond this note; Route 2's $0 lab check can run in a container if Kevin wants that
option kept open.

Decisions for Kevin:
1. **A0**: on a c4a-highcpu-64 (about $2.4, cap $4.80, pre-authorized as a small run once the
   quota is free), on an 8-vCPU machine now beside r0_search (about $2.2, cap $4.50, his yes since
   it runs over 3 hours), or on his Mac ($0 machine time, about 8 hours, about $0.71 to $1.41 of
   egress).
2. **After A0, A1's cap ($60)**, with A0's figures, the curve rule's projection, the free
   check's reading and the crossover worker's result in front of him. If A0 shows d4 at or below
   0, Route 1 ends there and A1 isn't proposed; if the crossover shows a richer menu overtaking
   the current one at matched dollars, Route 2 is priced against A1 before either launches.
3. **The "+2 in all" line** (ROADMAP 2.10): A1's own projected gain (about +1.3 central) is under
   it; Route 1 as a series (A0's file plus A1) is well over it. Which reading applies is his
   call, and whether the per-dollar bar may stop the series early or he waives it for strength.
4. **Continuation or a fresh unpruned run** (trade-off t5): the continuation keeps Mark 3's
   first 4,096M as trained, with plain pruning at -3M (as R0 itself), and runs unpruned from
   there; the fresh run is unpruned throughout (T29 in full) for about $5.5 to $7.2 and 3.4 to
   4.5 hours more. Recommended: the continuation, because the files A0 measures are its starting
   point and its first doubling reads within about 4 hours; the fresh run is the fallback.
5. **Trade-offs t1 and t3** (section 9): the menu and the limp handling stay as in R0-P; their
   cost against exploiters and at full scale is unknown, so they go to him as listed.
6. **When S1b launches**: on the 4,096M file as soon as A0 passes, or after A1 (about a day
   later). Recommended: after A1, since a later base means another leaf build and another gate.

Said once, not argued again: with S_pf (+7.2 to +14.4 projected, (b)'s +13.44 plus option B's
+0.92 at transfer 0.5 to 1.0, measured soon by r0_search) and Route 1 (+5, alpha 0.5 to 1.0),
the central projection against B0 at the training tables is about -4 (from -18.3), with +1.5
reached only near the top of every range together (about +4 at best). Routes 2 and 3 add about +1 at most. The remainder is mostly B0's exploitation of these
bots; closing it is opponent modelling (L3) or the decision note's option 3 (judge on the
held-out tables, lower the bar, or anchor on exploitability), both Kevin's.

## 6. A0, pre-registered (the reading of the 2,048M and 4,096M files)

Written before any figure is seen; the launch brief copies it.

- **Files**: base R+ on Mark 3 (sha256 `0b20bc0b...75817445`); candidates `strategy-4096000000.bps`
  (first) and `strategy-2048000000.bps`, from Mark 3's run folder, read only; their sha256 are
  recorded at the job's first start and checked at every restart, and their sizes against
  `stages.jsonl`.
- **Agents**: every file with R+'s read: `blueprint:<file>?tables=<k200>&read=never-all-in+near-all-in&map=1`.
- **Tables** (S1b's tuning set; the held-out tables are not played): mixed, stations, nits, tags,
  lags, maniacs, fish247; 60,000 hands a table, `tools/compare.py`, duplicate deals, "replayed 6
  times", each deck one unit; table i (in that order) on seed 1,302,961 + i; both candidates on
  the same decks, so d4 - d2 is paired. **The repeat**: 4,096M against R+ again on fresh decks,
  table i on 1,302,971 + i, the same size (d4'), so that the base choice repeats on fresh seeds.
- **Exploiters**, paired by deal, against 4,096M, 2,048M and R+: LBR6-fcpa6 at 20,000 deals
  (seed 1,302,968) and LBR6-wide-T at 6,000 deals (1,302,969).
- **Arena**: each candidate at one seat among five R+, 3,000,000 deals (1,302,970); reported
  (on-menu only).
- **Figures**: d4, d4' and d2 (candidate minus R+, pooled and per table), g = d4 - d2 with its paired
  SE, the exploiters' De (winnings against the candidate minus against R+) with SE, the arena,
  the off-tree share by street, unreplayable hands (expected 0).
- **Reading**, in this order:
  - **4,096M is the base candidate** if d4 >= 2.5 SE(d4) and d4' >= 2.5 SE(d4') (the repeat),
    and De + 1.96 SE(De) < Te for both
    exploiters (Te 10 for fcpa6, 20 for wide-T, ROADMAP 2.2). Then A1 is proposed with the
    projection of section 7 from g.
  - Otherwise **2,048M** if d2 >= 2.5 SE(d2) and the guards hold; it has no repeat in A0, so
    it is reported as a candidate pending one, and A1 is not proposed on this evidence.
  - **Neither**: R0-P stays the base; Route 1 ends; reported to Kevin.
  - A d4 between 0 and 2.5 SE is reported as "not shown stronger" and goes to Kevin.
- **Projection for S1b**: H(S_pf on the new base) = H(S_pf on R+, r0_search) + alpha x d4, with
  alpha from section 8 if it has run, else stated as a range (0.5 to 1.0).
- **Stops**: the cap; a sha256 or size mismatch refuses before any hand; an unreplayable hand is
  reported, not dropped.
- Not a promotion: nothing replaces R0-P as an agent version on A0; S1b's gate judges the final
  agent. Phase 8's Check 1 (promotion of the blueprint itself, held-out tables, arena, BR6) stays
  available if Kevin wants the blueprint promoted alone; its approval was for the files as built,
  so with R+'s read it is a changed configuration and goes back to him.

## 7. A1's curve rule, pre-registered

- After each stage file s (8,192M, 16,384M, 32,768M) the job pauses training and reads s against
  the file before it (s/2): the seven tables at 60,000 hands a table on A0's seeds (1,302,961 +
  i, so the whole curve is paired), the two exploiters (A0's seeds), and the arena (s at one seat
  among five of s/2, 3,000,000 deals, seed 1,302,970). About $0.65 a reading (ROADMAP 2.10:
  "about $1.50 each").
- g_k = s minus s/2 at the tables, pooled. The next doubling's projected gain is 0.53 x g_k (the
  lab's ratio, fixed now). **Continue** if 0.53 x g_k >= 0.025 x C_next, with C_next the next
  doubling's central cost written in the job's config ($9.5 for D2, $18.4 for D3, training and
  reading), and De + 1.96 SE(De) < Te for both exploiters against s/2. **Else stop**: the last
  file that passed its reading is A1's result; BR6 runs on it before the machine stops.
- Before D1: Kevin's approval, with the projection 0.53 x g from A0 (D1 costs $5.1, so it needs
  g >= +0.24).
- If Kevin waives the per-dollar part, the rule keeps only g_k > 0 and the exploiter condition.
- Noise: at SE about 0.7 a reading, a true D2 gain of +0.45 reads at or above the +0.87 that D3
  needs about a quarter of the time; a wrong call costs at most one doubling's expected gain
  (under +0.5) or its dollars ($18.4). The rule is a spending rule, not a promotion.

## 8. The free check, and the optional alpha check ($0, a container)

**Free check (safeguard 2), before A1's launch.** The small version of A1 at lab scale, on every
kind of opponent the readings use: the lab R (six-lean, k10, seed 1, the lab spec) trained with
pruning to 256M (about the 4,096M-equivalent), then resumed with the override `--pruning none`
to 512M, 1,024M and 2,048M (about the 32,768M-equivalent), each stage read against the one before
and against R at 64M at the seven tuning tables (60,000 hands a table, seeds 1,302,986 + i), with
LBR6-fcpa6 (1,302,993) and LBR6-wide-T (1,302,994), the arena (1,302,995) and BR6 on the last
(training 1,302,996, valuation 1,302,980 + seat). It reports the gain a doubling past 256M (so
the curve's ratio past the lab's measured range), the off-tree share by street, and anything
systematic. Watch in particular: LBR6-wide-T rising with training (E2 saw +14.6 from 16M to 64M),
and the resume (no jump in the strategy at the switch). About 30 container-hours.
**Stop and report before A1** if a lab doubling past 256M is negative at 2 SE, wide-T rises by
more than Te (20), or the resume shows a break.

**Alpha check (optional, informs decision 3 and the S1b projection).** S on the lab R at 256M
against that file at the seven tables, against S on the lab R0 at 64M (+13.4): alpha = (5.5 +
G256 - 13.4) / 5.5, the share of the 64M-to-256M training gain left under search. About 1 to 2
container-days; seeds from the S1b block when it is set up.

## 9. The four safeguards for Route 1

**1. Trade-offs** (bb/100 estimate; how it is measured):

| | Choice | Cost estimate | Measured by | To Kevin? |
| --- | --- | --- | --- | --- |
| t1 | Six-lean menu kept (no bigger preflop menu) | on the tree 0.121 ± 0.027; off the tree, preflop in pots of three or more stays translated (57% to 59% of off-menu preflop decisions): unknown against exploiters, about 0.1 at these tables | LBR6-wide-T at every reading | yes (unknown; status quo from R0-P) |
| t2 | k200 buckets kept | 0.259 ± 0.064 | (d)'s bank on Mark 3 | no |
| t3 | Limps read as 2.5bb opens (status quo) | limp hands carry -11.0 by attribution, mostly B0's exploitation; a limp tree gains at most about +3.0 (lab), -0.16 ± 0.84 at equal iterations; unknown at full scale | the tables' limp rows | yes (unknown) |
| t4 | Stop at 32,768M, or earlier by the curve rule | the next doubling projected +0.1 to +0.3 | the doubling readings | no |
| t5 | Continue Mark 3's pruned run, unpruned from 4,096M | about 0 (E1b leans slightly towards pruning, no interval excludes 0) | BR6 and the exploiters at each reading | yes (T29) |
| t6 | Readings at 60,000 hands a table (SE about 0.7) | a wrong stop or continue: at most one doubling's gain (under +0.5) | none: it is the measurement | no |
| t7 | Spot machines | none for strength; a preemption loses at most 45 minutes of training | the restart log | no |
| t8 | The lab's doubling ratio (0.53) and the transfer hypothesis behind the projections | none for strength: every doubling is measured before the next is paid | the readings | no |
| t9 | Selection on the tuning tables only | none; the held-out tables judge at S1b's gate | S1b's gate | no |

**2. Free check before paying**: section 8, at $0. For A0, a measurement and not a training, the
lab's R64-to-R256 readings (t256) play that role; A0's job still gets a $0 dry run
(`tools.cloud local-test` on lab files), being a new configuration.

**3. Coverage**:

| Reading | Opponents | Bet sizes | Not covered |
| --- | --- | --- | --- |
| Tables (A0 and every doubling) | the seven tuning tables of rule bots | the bots' own sizes, mostly on the menu (off tree 0.3% to 5.2% of decisions) | held-out tables (S1b's gate), B0 directly (r0_search measures R+ against B0), people, adaptive bots |
| LBR6-fcpa6 | a local best response | fold, call, pot, all-in | sizes in between |
| LBR6-wide-T | a local best response | a wide set of sizes off the menu (the T set) | wide-H (S1b's gate) |
| Arena | five copies of the previous file | menu sizes only | anything off the menu |
| BR6 (final file) | a best response in the abstract game | menu sizes only | the real game's exploitability |

The early conditions don't only meet the agent's own menu: the tables and LBR6-wide-T bring
off-menu sizes into every reading.

**4. Independent review**: A1 leads to more than $10 (cap $60), so a fresh session reviews this
plan and A1's job code before launch, and its findings are answered in the launch brief. A0 is
under $5 and 3 hours and wouldn't need one by the rules, but with Kevin's 10 Dec guidance its job
code gets a fresh-session review too (code only, given the code and section 6, not this plan's
conclusions). The leaf build reuses the r0_search build run's pipeline, reviewed and run there.

## 10. Play time: memory and decision speed against the 10 s deadline

Reported, not a gate in research (CLAUDE.md, "Decision speed"); the finished app's hard limit is
10 s a decision with the blueprint as the fallback (Kevin, 10 Dec, relayed). The latency harness
(`engine/crates/arena/README.md`, "Latency": `latency::Guarded`) plays any agent behind a
deadline with a fallback and counts fallbacks and violations.

| Base | Blueprint file (the fallback) | S_pf's leaf tables, f32 16 lanes / f16 | Preflop leaf (pots of two) |
| --- | ---: | ---: | ---: |
| R0-P, and Route 1 (same tree) | 5.88 GB | 117.8 GB / about 59 GB | 1.36 GB |
| Route 2, Q_re | 18.8 GB | about 478 GB / about 239 GB (4.06 times the turn starts) | larger (more preflop lines; not measured) |
| Route 3, limps for everyone | 43.1 GB | about 547 GB / about 273 GB (4.64 times) | larger (limped pots of two; not measured) |

- **The blueprint alone** decides in microseconds once its pages are in memory (lab files:
  p99 0.013 to 0.08 ms, worst 0.5 to 2.9 ms, no fallbacks); a first touch of a page reads the
  disk. As the fallback it always meets 10 s, for every route.
- **S_pf** (lab, one thread, the registered set of 800 decisions): p50 378 ms, p95 16.0 s, p99
  28.9 s, worst 51.7 s, on the two-player turn; no fallback at the 59 s guard. Behind a 10 s
  deadline on one thread, roughly 5% to 10% of decisions would fall back to the blueprint. The
  six-max solver's speed on 16 threads isn't measured (Kevin's 1 Dec limit was 10 s on 16
  threads, set for the heads-up Mark 4). Full-scale figures on Mark 3 come from r0_search's
  judged speed run (300 deals, 60 s deadline).
- **What the base changes**: Route 1 leaves the search's own tree and its leaf tables' size as
  they are, so S_pf's latency on the new base should equal its latency on Mark 3 (to be measured
  in S1b's launch, as for every major version); a stronger blueprint also makes every fallback
  decision stronger. Routes 2 and 3 multiply play-time memory by 3 to 7 with no latency gain, and
  their leaf tables need f16 even on a 512 GB machine.
- **Memory against a real machine**: none of these fits Kevin's 8 GB Mac with search on; the
  blueprint alone (5.88 GB, mapped) does for Route 1, not for Routes 2 and 3. Smaller leaf
  tables (fewer lanes, f16, a subset of starts) are the deployment track's (L5) work.
- **L3**: the opponent-adaptation layer adjusts the search's opponent model; it adds work to
  each solve, so its latency is reported on top of S_pf's by that track.

## 11. $0 work before launch, and what isn't verified

- **A0's job**: a configuration of `tools/s1b_r0s/job.py` with blueprint-only comparisons and
  three files (it handles one Mark 3 file today; generalized to a list of files, each with its
  sha256), or of `tools/phase8_checks/job.py` (Check 1's job, held-out tables and no reads);
  whichever needs the smaller change. Tests, and the dry run.
- **The override** `train --pruning none|plain|iw[:line]` at resume (AUDIT 7.1): logged in
  `stages.jsonl`, with a test that a run resumed with pruning off matches, on one thread, a run
  that never pruned after the resume point.
- **Checkpoint compatibility**: main's trainer resuming the calibration's version-1 index
  checkpoint (the spec must give 1,384,710,084 information sets): a test on a small version-1
  checkpoint written by the calibration's commit.
- **A1's job**: train to a stage, pause, read, apply section 7's rule, continue or stop; tests
  with fake tools; `local-test` on lab files.
- **Not verified, for Kevin's listing at $0 (no paid action)**: that Mark 3's run folder still
  holds `strategy-2048000000.bps` and `strategy-4096000000.bps` (the calibration summary says
  they were kept; `../../phase8/LAUNCH_CHECKS.md` has the listing command) and the 4,096M
  checkpoint (KEEP_CHECKPOINTS=2 should have kept it, as the last). If the checkpoint is gone,
  A1 becomes the fresh run (+$5.5); if the files are gone, A0 can't run and A1 starts with no
  full-scale reading (then its D1 reading against Mark 3 replaces A0).
- **Seeds**: `s1b-blueprint2`, 1,302,961 to 1,303,000, registered in `../../../seeds.json` with
  this plan.

## 12. Sources

`../S1B0_DECISION.md`; `../mac_r0p/RESULT.md`; `../../s0/mac_mark3/results/split/`;
`../preflop/results/README.md` (t128, t256); `../menu_mark3/results/README.md`;
`../../phase8b/s1a/LIMP_APPROX.md`; `../../phase8/` (trainer, calibration, CHECKS.md,
gate1); `../../phase8b/cfr_pruning/AUDIT.md`; `../../phase8b/s1a/full_average/BENCH_RESULT.md`;
`../r0_search/PLAN.md` and its pilot's report (speeds and the build run's hours only; the pilot's
G, H and P are not a result and aren't used); `experiments.md` (E1b, the pruning audit, S_pf
option B); ROADMAP 2.2, 2.10, 4 and 13; tree sizes from `blueprint size --players 6 --stack 100
--buckets 200` on main today.
