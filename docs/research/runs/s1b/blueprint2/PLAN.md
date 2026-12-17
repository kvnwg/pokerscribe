# S1b: a stronger base blueprint, the plan (10 to 15 Dec 2026)

A worker for Manager Fred. $0: nothing here is paid or launched, and nothing is promoted. It
proposes how to get a stronger base blueprint than R0-P (Mark 3 with the never-all-in read; R+ in
the r0_search runs adds the near-all-in read and `map=1`) for S1b, priced and ready to build.
Every paid step's cap goes to Kevin, with the four quality safeguards (`CLAUDE.md`). Figures are
bb/100, plus or minus one standard error, unless marked otherwise.

**Status (15 Dec 2026): complete as a plan; nothing launched.** It is the synthesis Manager Fred
asked for on 10 Dec, of four pieces of work:
- this worker's loss analysis and routes (10 Dec);
- the design worker's `DESIGN.md` (PR #241): menus, sharing of postflop trees, memory, engine
  changes;
- the crossover worker's lab ladder (`crossover/README.md`, PR #240): whether richer menus
  overtake `six-lean` with training;
- the judged run's diagnosis (`../r0_search/DIAGNOSIS.md`, #250): where R+ loses to B0 at full
  scale.

The crossover changed the recommendation. On 10 Dec it was Route 1 (Mark 3 trained on). It is
now **Route L: `six-lean` with merged limps, trained at full scale**, with Route 1's A0 kept as
the first step and A1 as the fallback. Kevin's guidance of 10 Dec still applies:
- take more time on the foundation, and prefer thorough evidence, independent review and tests
  over speed;
- the finished app must decide in under 10 s always, with the blueprint as the fallback
  (reported here, not a gate in research: section 10);
- the L3 opponent-adaptation layer plugs into search on whatever base this plan builds.

## 0. In one page

- **Where R+ loses** (section 1, the judged run's 210,000 hands a row): -14.63 ± 1.12 against B0
  pooled over the seven training tables.
  - 88% of it starts before the flop (-12.87 ± 0.95): pots a bot limped -6.63 ± 0.48, pots a bot
    raised -3.67 ± 0.68 (maniacs -18.8), pots folded to R+ -2.56 ± 0.43.
  - After the flop R+ loses in one place: weak-hand bets into four or more players,
    -2.87 ± 0.27 (stations -18.6). The rest of its postflop play is ahead of B0 (+1.10 ± 0.48).
  - Search on Mark 3 (S) gains +8.72 ± 1.23 over R+ and still trails B0 by -5.91 ± 1.55. Most of
    what is left is preflop, which S does not search.
- **What the lab says** (section 2: the crossover, k10, three trainings an arm, matched iterations,
  read against one reference at five rungs):
  - **merged limps (Vlm) are ahead of `six-lean`** from 256M lab on: +2.08, +2.29, +2.76, then
    **+3.48 ± 0.74 at 2,048M** (+3.21 at equal seconds). They are ahead on six of the seven
    tables, and LBR6-wide-T wins 8.2 ± 3.6 less against them (not more exploitable);
  - **the re-raise menu (Vre) has not crossed** by 2,048M (-1.01 ± 0.50; if its steps keep
    halving, it levels near -0.7). LBR6-wide-T wins 74 less against it, its strong point;
  - training of the same game keeps paying at a falling rate: doublings +2.77, +1.35, +0.63,
    +0.35 (a ratio near 0.5).
- **Recommended menu: `six-lean` with `limp: merged`**, k200 buckets (169 / 200 / 200 / 200),
  100bb, dense layout with the full average, no pruning (T29), Mark 3's other trainer settings.
  - Size: 3,334,421,084 information sets (2.41 times Mark 3), 7.33B slots, 188 nodes an
    iteration (1.31 times).
  - Memory: dense 88.4 GB, export peak about 130 GB, checkpoint 88.0 GB, strategy file
    14.7 GB.
  - It runs on today's engine. `Limp::Merged` is in the trainer and the player, and the
    crossover trained and played it.
- **The run, Route L** (sections 4 and 7): a fresh training on one c4a-highmem-64 Spot machine,
  read at 2,048M and 4,096M (the 4,096M reading includes a direct comparison with Mark 3's
  4,096M file at matched iterations), then doubling by doubling under the roadmap's curve rule.
  - Cost: central **$35** (stop at 8,192M), **$60** (16,384M, the central expectation), $110
    (32,768M); slow $154 to 32,768M.
  - **Proposed cap: $180.** The curve rule, not a second approval, decides where it stops.
  - Then the final reading and the leaf tables for search on the new base, in one run: central
    $22, cap $30 (measured in its dry run and its review, 17 Dec: about $28.9 without a
    preemption, $0.9 to $2.1 more for each during the build, section 4).
  - With A0 (Route 1's reading of Mark 3's 2,048M and 4,096M files, cap $4.80, a small run):
    central about **$84**, caps **$214.80** in three runs.
  - Wall time: 15 to 64 hours of training on one machine, then about 12 hours for the leaf
    tables. A higher quota does not shorten one run.
- **Expected** (blueprint level, training tables, over R+, a lab-to-full transfer of 0.5 to 1.0):
  - about **+6.9 at 16,384M** (+5.3 to +10.6);
  - of which the menu, over Mark 3 trained as long, about **+1.7** (+1.3 to +2.7);
  - the 4,096M reading measures the menu's part at full scale for about $16, before most of the
    money is spent.
- **Safeguards** (section 9):
  - trade-offs are listed in bb/100; three go to Kevin (limps on the tree at all, his 2 Dec
    decision; the re-raise menu's robustness, forgone; the multiway postflop menu, kept);
  - the free check is at $0 (the crossover, plus section 8's additions);
  - coverage is stated;
  - a fresh session reviews the plan and the job code before launch, since the run is over $10.
- **Not recommended now**:
  - Route 1's A1 (the fallback if the 4,096M reading stops Route L);
  - Q_re at full scale;
  - limps for everyone unmerged (the same game at 2.9 times the slots);
  - Q_re with merged limps (9.85B sets, dense 260 GB);
  - design B (`DESIGN.md`), whose engine work is under way and whose lab checks L1 and L2 have
    not run. B with limps is the natural base after Route L, and Route L's file is what it
    must beat.
- **Said once**: with S on the new base, the central projection against B0 is about -0.7
  (-3.3 to +4.7), from S's -5.91 on R+, if 0.5 to 1.0 of the blueprint's gain survives search.
  It reaches S1b's +1.5 bar only in the upper part of that range. The remainder is mostly B0's
  exploitation of these bots, which is opponent modelling (L3).

## 1. Where R+ loses to B0

### 1.1 At full scale: the judged run's diagnosis (14 Dec)

`../r0_search/DIAGNOSIS.md` recovered R+'s actions in the judged run's 210,000 hands a row (B0
replayed exactly; R+'s lines found by a search over its menu that reproduces each hand's
recorded result) and credited each hand to the first decision where R+ parts from B0. The parts
add up to the reader's totals (pooled -14.63 ± 1.12; read.json -14.63 ± 1.13).

| Leak (where R+ first parts from B0) | Stations | Pooled | What reaches it |
| --- | --- | --- | --- |
| Before the flop, limped pots | -27.15 ± 2.73 | **-6.63 ± 0.48** | limps on the tree; more training (Mark 3's tree 2.8 times longer: +3.3 ± 0.7 in limped hands, lab) |
| Before the flop, raised pots | -10.62 ± 1.81 | **-3.67 ± 0.68** (maniacs -18.8) | B's opens and 3-bet sizes; re-raises in part. At most +3.7 |
| Before the flop, pots folded to R+ | -2.31 ± 0.88 | **-2.56 ± 0.43** | B's 2x open for the larger opens (at most +0.9); the ranges are opponent modelling's |
| After the flop, weak-hand bets into four or more players | -18.63 ± 1.77 | **-2.87 ± 0.27** | training coverage in pots of four or more; the multiway all-in (a menu question for Kevin). Ceiling +2.9; four times the training roughly +0.7 |
| After the flop, everything else | +1.10 ± 2.15 | +1.10 ± 0.48 | nothing to close |
| The flagged preflop all-ins (inside the first three rows) | -4.95 ± 1.07 | -2.06 ± 0.28 | half the limp read (row 1), half the menu's all-in (B's big re-raises, at most +1.2). Not a bug |

- The limped-pot leak is the largest pooled and the one only limps on the tree, more training or
  a better limp read reach. The limp read sends R+ into lines self-play rarely reaches (an open
  with two cold calls, a squeeze), where the strategy is least trained.
- Part of every row is B0 exploiting these bots. The lab's best first decision against limps
  gains +8.84 ± 0.91 pooled (+43.8 at fish247) by exploitation alone: that is L3's.
- The search figures: G = S - R+ = +8.72 ± 1.23; H = S - B0 = -5.91 ± 1.55; S_pf - S =
  -0.75 ± 0.56 (no gain from preflop search at full scale). Search narrows stations (-57.6 to
  -51.3) but cannot close it.

### 1.2 The earlier split (3 Dec, 6,000 hands a table)

`../../s0/mac_mark3/results/split/analyze.txt` (the "No all-in reads" run, the same agent as R0-P,
pooled -19.4 ± 3.3), aggregated by street and flag with a scratch script. A hand is credited to
its first parting decision, so a category carries the later decisions of its hands: an
attribution, not a causal value. It agrees in shape with 1.1 at a tenth of the hands.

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

The held-out rows are reported only; nothing here is chosen on them.

### 1.3 What it says for the base

- **Preflop is where a blueprint can gain.** -12.9 of -14.6 starts there, and S doesn't search
  it (S_pf's preflop search added nothing at full scale). A gain in the blueprint's preflop
  play reaches the final agent nearly whole.
- **Limped pots are the largest part** (-6.63 pooled; -27.2 at stations, -12.3 at fish247). Two
  things reach them: limps on the tree, which the crossover now measures as a gain at matched
  training (section 2), and more training.
- **Raised pots** (-3.67) are design B's target (its 3-bets of 1.1 and 2 pots, its 2x and 5x
  opens). The re-raise menu reaches part of them, but at matched training it trails in the lab.
- **The multiway postflop leak** (-2.87) is training coverage in pots of four or more, or a
  menu question for Kevin. No candidate menu changes it by itself; more iterations narrow it.
- **Off-menu bets at these tables** are small (off-tree decisions 0.3% to 5.2%, about -0.1 a
  table). Off-menu exposure matters against exploiters (LBR6-wide-T +320 to +344 against Mark
  3): a robustness question, measured at every reading.

## 2. What each fix would recover

At the seven training tables, over R+. Lab figures are k10 files at the same seven tables.
Projections multiply a lab gain by a transfer factor of 0.5 to 1.0, central 0.65 (the judged
run's f = G / 13.44 = 0.65 for search, Fieller 95% 0.43 to 1.01, is the only lab-to-full transfer
measured; for training gains it is a hypothesis). Iterations map by iterations per information
set of `six-lean`, 18.4 times (the crossover's assumption t1): Mark 3's 1,024M is about the
lab's 56M, 4,096M about 223M, 16,384M about 890M, 32,768M about 1,781M.

| Fix | Where it acts | Evidence | Expected over R+ at the tables |
| --- | --- | --- | --- |
| Search, S (and S_pf) | every postflop decision (S_pf: and preflop in pots of two) | **measured at full scale**: G = +8.72 ± 1.23 over R+; S_pf - S -0.75 ± 0.56 | measured; independent of the base's menu |
| Training the same game (Route 1) | everywhere; most at stations and maniacs | crossover control C against R: doublings +2.77 (64M to 256M, each), +1.35, +0.63, +0.35 ± 0.22; ratios 0.49, 0.47, 0.56 | Mark 3's 4,096M: about +3.6 (+2.8 to +5.5); 16,384M about +5.1 (+4.0 to +7.9); A0 measures the first directly |
| **Merged limps, `limp: merged` (Route L)** | limped pots, and play after limps; measured on six of seven tables | **crossover Vlm - C at matched iterations**: +0.28 (64M), +2.08, +2.29, +2.76, **+3.48 ± 0.74** (2,048M, 95% +1.22 to +5.75); equal seconds +3.21; per table at 2,048M mixed +4.5, stations +6.1 ± 3.3, nits +4.5, tags +3.7, lags +3.7, maniacs -0.9 ± 1.3, fish247 +2.9; LBR6-wide-T 8.2 ± 3.6 lower | the menu's part over Mark 3 trained as long: about +1.2 at 4,096M (+1.0 to +1.9), **+1.7 at 16,384M** (+1.3 to +2.7), +2.2 at 32,768M (+1.7 to +3.3) |
| Re-raise menu, Q_re (Vre) | raised pots, off-menu exposure | crossover Vre - C: -7.53, -3.87, -2.17, -1.31, **-1.01 ± 0.50** (2,048M); steps +1.83, +1.71, +0.85, +0.30 (halving or faster); LBR6-wide-T **73.9 ± 4.5 lower** | at the tables about -0.7 to 0 at matched training (no crossing expected); a robustness gain |
| Design B (DESIGN.md: rich preflop sizes, postflop shared by stack-to-pot band) | raised pots, folded-to pots, off-menu exposure | not trained yet; its premise (sharing costs little) is lab check L1, its value L2 | at most +3.7 (raised pots) and +0.9 (folded-to) by the diagnosis's ceilings; unmeasured |
| More card buckets, more postflop sizes | everywhere; off-menu sizes | bucket error 0.259 ± 0.064 and menu error 0.121 ± 0.027 on Mark 3 | about +0.3 and +0.1 |
| A better multiway postflop play | weak-hand bets into four or more players | lab: four times the training halves the multiway all-in (0.093 to 0.052) | ceiling +2.9; training roughly +0.7 |
| Opponent modelling (not a blueprint fix) | limped pots, folded-to ranges, maniacs | the lab's first-decision exploit +8.84 ± 0.91 | L3's |

How the Route L line is projected: the lab's Vlm at the mapped rung, minus C at 56M (R+'s
equivalent), times the transfer. Interpolating the crossover's rungs (log-linear), Vlm over C at
56M is +7.4 (4,096M), +9.4 (8,192M), +10.6 (16,384M) and +11.7 (32,768M), so **+4.8, +6.1,
+6.9 and +7.6 central** (half to all of the lab figure as the range).

## 3. Settings shown not to help (or not yet)

- **Bigger preflop raise menus at matched iterations**: Vre still behind at 2,048M lab (above);
  earlier, Q_re -3.7 ± 0.8 at 256M (G256) and Q_op -7.3 ± 0.8 at 64M
  (`../preflop/results/README.md`). Q_re gains only at equal training per information set,
  about three times the compute.
- **Limps for everyone, unmerged**: the same game as merged limps, but every limp line keeps its
  own postflop tree: 21.52B slots against 7.33B. The lab found merged lines cost nothing against
  full limps (+0.01 ± 1.17, `../../phase8b/s1a/LIMP_ALTERNATIVES.md` 3.1). Merged is the same
  play at a third of the memory.
- **The earlier limp result at equal iterations** (P2, M180 against S180: -0.16 ± 0.84 in limped
  hands, -1.46 ± 1.29 in all; one training, `../../phase8b/s1a/LIMP_APPROX.md`) is superseded by
  the crossover. The crossover has three trainings an arm, five rungs and one fixed reference, and
  it places 180M at about +1.6 by interpolation, about 2.2 SE above P2's -1.46. The tension is
  noted as a risk (section 9, t2), and the full-scale run measures it at 4,096M.
- **Q_re with merged limps** (counted here): 21.55B slots, 9.85B information sets, dense 260 GB,
  strategy file 43.1 GB, 224.7 nodes an iteration. It fits 512 GB, but Vre has not crossed, so
  there is no case for paying three times Route L's training for it.
- **Preflop search at full scale**: S_pf - S -0.75 ± 0.56 (the judged run).
- **More card buckets**: Phase 5 (more buckets don't show in LBR; 200 kept); bucket error on Mark
  3 0.26 ± 0.06.
- **Repair flags**: L (last node) regresses; P (purification) off by Kevin's decision (BR6 on Mark
  3 purified +254 more exploitable).
- **Storage**: snapshot-mean dense averaging fails BR6 (dropped); IW pruning at -30,000 is 4.48 ±
  1.70 more exploitable by BR6 (z 2.64).
- **Pruning**: E1b, no pruning minus pruning, exploiters' winnings: LBR6-wide-T +2.45 ± 3.19,
  fcpa6 +1.29 ± 0.93, BR6 +1.39 ± 0.70; no interval excludes 0. Kevin's no-pruning choice for
  S1b (T29) rests on the audit, not on strength; Route L is unpruned throughout.

## 4. The routes

**Prices** (Spot, us-central1): c4a-highcpu-64 (128 GB) $1.537 an hour plus about $0.06 for disk
and address, **$1.60 an hour**; c4a-highmem-64 (512 GB) $2.342 plus about $0.08, **$2.42 an
hour**. One 64-vCPU machine at a time at today's 72-vCPU quota.

**Speeds.** Mark 3's calibration (`../../phase8/results/calibration/`): 359,835 iterations a
second over its run, 462,090 over its last third, pruning on from 140M; with pruning off,
**410,000 central, 330,000 slow** on 64 vCPUs (`six-lean`, 144 nodes an iteration). The dense
layout trained Mark 3's spec 1.92 times as fast as the index from 1M to 64M (481,000 a second,
the gain falling 2.35, 2.02, 1.72; not measured later), so these are conservative for a dense
run. Table play at full size: about 0.15 core-seconds a hand for a blueprint pair.

### Route L (recommended): `six-lean` with merged limps at full scale

**The game.** `six-lean` (Mark 3's menu), `limp: merged` (every seat may limp and limp behind;
limp lines that start the flop in the same state, who is in and what each seat has put in, share
one postflop tree, so their preflop order is forgotten after the flop), k200 tables (169 /
200 / 200 / 200), 100bb, six players. Counted by `blueprint size` (crossover
`results/size_k200.jsonl`) and by `bp2_sizes` (`DESIGN.md`'s counter), which agree:

| | Mark 3 (`six-lean`) | Route L (`six-lean`, merged limps) | Times |
| --- | ---: | ---: | ---: |
| Information sets | 1,384,710,084 | 3,334,421,084 | 2.41 |
| Slots | 2.94B | 7.33B | 2.49 |
| Decision points (pre, flop, turn, river) | 38,836; 584,724; 2,036,672; 4,269,338 | 289,036; 1,013,242; 4,099,250; 11,315,378 | |
| Nodes an iteration (uniform) | 144.0 | 188.0 | 1.31 |
| Dense layout in training | 35.5 GB | 88.4 GB | |
| Export peak (dense + file + weights) | about 52 GB | about 130 GB | |
| Checkpoint (dense) | 35.3 GB | 88.0 GB | |
| Strategy file (2 B a slot) | 5.88 GB | 14.66 GB | |
| Two-player turn starts (S's leaf tables) | 45,999 | 120,922 | 2.63 |

The last row was counted here (a scratch walk of the merged graph, not committed, which
reproduces 45,999 for `six-lean` and 355,367 for unmerged limps, as `bp2_sizes` does).

**Machine.** c4a-highmem-64 (512 GB), $2.42 an hour: the export peak (about 130 GB) does not fit
the 128 GB c4a-highcpu-64. A c4a-standard-64 (256 GB) would fit and may cost less; its Spot price
is checked at launch, not assumed here.

**Speed.** **Central 241,000 iterations a second** (410,000 / 1.70, the crossover's measured ρ for
Vlm against C on four threads, which includes the memory effect at k10); **slow 176,000** (a
further 10% for a table 2.5 times Mark 3's). `DESIGN.md`'s model gives 262,000 and 187,000.

**The stages** (training from scratch, seed 1,302,921; stage files at 1,024M, 2,048M, 4,096M,
8,192M, 16,384M, 32,768M; checkpoints every 45 minutes, about 2 minutes each, counted as 4% of
training time):

| Step | Training, central / slow | Reading (section 7) | To here, central | To here, slow |
| --- | --- | --- | --- | --- |
| Boot, k200 tables, set-up | | | 0.5 h, $1.2 | 0.5 h |
| 0 to 4,096M (through 1,024M and 2,048M) | 4.9 h / 6.7 h | M2 at 2,048M and M4 at 4,096M, 1.2 h | 6.6 h, $16.0 | 8.8 h, $21.2 |
| 4,096M to 8,192M (D1) | 4.9 h / 6.7 h | 0.45 h | 12.0 h, $28.9 | 16.1 h, $38.9 |
| 8,192M to 16,384M (D2) | 9.8 h / 13.4 h | 0.45 h | 22.2 h, $53.8 | 30.1 h, $72.7 |
| 16,384M to 32,768M (D3) | 19.6 h / 26.8 h | 0.45 h | 42.3 h, $102.4 | 57.5 h, $139.0 |
| At the stop: BR6 on the result (1.4 h, slow 1.8), uploads (0.5 h), preemptions (1 or 2 central, 3 to 6 slow, 0.6 h each) | | | | |

| Where the curve rule stops | Central | Slow |
| --- | --- | --- |
| 8,192M (r = 2.5 iterations an information set) | 14.5 h, **$35.0** | 20.3 h, $49.0 |
| 16,384M (r = 4.9), the central expectation | 24.7 h, **$59.8** | 34.9 h, $84.3 |
| 32,768M (r = 9.8) | 45.4 h, **$109.9** | 63.5 h, **$153.6** |

- **Cap: $180** (1.17 times the slow case to 32,768M), so the curve rule decides where it stops.
  If Kevin prefers a fixed ceiling, $100 stops at 16,384M at the latest (D3 then needs his yes).
- **The calibration stop** (in the first hour, section 7) ends the run for about $2.5 if the speed
  or memory is far off the model.
- **The fallback**: if the 4,096M reading stops Route L (merged limps shown worse than Mark 3 at
  matched iterations, or not ahead of it: x4 > 0, Kevin's decision of 15 Dec), the run ends at
  about $16, and Route 1's A1 goes to Kevin. A1 needs Mark 3's 4,096M checkpoint, not verified
  yet.
- **Checkpoints and Spot**: 88 GB at about 0.8 GB/s, about 2 minutes, past Spot's 30-second
  notice. A preemption loses the time since the last timed save (at most 45 minutes) plus a
  restart, boot and checkpoint load (about 10 minutes).
- **Clean-up**: the machine and its disks are deleted when the job ends or the cap stops it. The
  judged build run billed a stopped machine's disk for 17 hours ($1.45 over its cap), because
  the time limit stopped the machine rather than deleting it. So the job deletes them as its last
  step, the disks are created to be deleted with the machine, and the time limit's action is to
  delete, not stop. A test covers each (section 11).

**The final reading and the leaf tables for search on the new base** (a separate run, after
Route L). It first plays section 7's final reading (about 1 hour, $1.7) and builds the leaf
tables only if the result becomes the base candidate; otherwise it stops there. The build is the
r0_search build pipeline on the result file. 120,922 two-player turn starts against Mark 3's
45,999: the judged build took 4.35 hours (249 core-hours) for 45,999, so about 11.4 hours, 12.2
with boot and uploads, on a c4a-highcpu-64 with a 500 GB disk. In all **central $22, slow $28,
cap $30**. The tables are 310 GB in f32 at 16 lanes (155 GB in f16); the preflop leaf for S_pf
about 5.6 GB (scaled by two-player flop starts, 6,978 against 1,701; an estimate). S1b's own
launch is priced in its own plan.

Measured in that run's dry run (17 Dec, `route_l/dry_run_final/README.md`): a turn start of
Route L's tree costs 1.43 times one of Mark 3's in CPU (1.44 times the nodes under it), so the
build takes about 16.4 hours, not 11.4, and the run about 18.3 without a preemption: **central
about $28.9** at $1.579 an hour, inside the $30 cap, which buys 19.0 hours (A0's measured 18
minutes for its boot and reading, the review of 17 Dec, S1). Each Spot preemption during the
build adds about 0.6 to 1.3 hours ($0.9 to $2.1), now that a new machine restores the run's
files in batches (tools/cloud, the review's B1; one call a file would have cost 2.5 to 6.5
hours). Kevin's decision on the cap, and his confirmation of R+ as the reading's base:
`route_l/LAUNCH_FINAL.md` step 0. The build's disk peak is the parts and the table at once,
619.1 GB (5.12 MB a turn start; the table alone 309.6 GB), so the disk is 700 GB, not 500; its
memory about 18.5 GB.

**Route L in all**, with A0: central about **$84** (A0 $2.4, training to 16,384M $59.8, final
reading and leaf $22.1); slow to 32,768M about $186; caps **$4.80 + $180 + $30 = $214.80** in
three runs.

**Wall time.** At today's 72-vCPU quota only one 64-vCPU machine runs at a time: A0 (1.5 h), then
Route L (15 to 64 h by where it stops), then the leaf build (12 to 16 h). About 1.5 to 4 days
from A0's launch to the leaf tables, plus Kevin's decision gaps. A0 can run beside another
64-vCPU run on an 8-vCPU machine. A higher quota lets these run beside other work but does not
shorten the training: one trainer runs on one machine.

**Expected gain** (blueprint level, training tables, over R+; section 2's projection):

| Stop | Over R+, central (range) | The menu's part over Mark 3 trained as long | Doubling's gain |
| --- | --- | --- | --- |
| 4,096M | +4.8 (+3.7 to +7.4) | +1.2 (+1.0 to +1.9) | g0 (2,048M to 4,096M) about +2.4 |
| 8,192M | +6.1 (+4.7 to +9.4) | +1.5 | about +1.3 |
| 16,384M | **+6.9 (+5.3 to +10.6)** | **+1.7 (+1.3 to +2.7)** | about +0.8 |
| 32,768M | +7.6 (+5.8 to +11.7) | +2.2 (+1.7 to +3.3) | about +0.7 |

- By the curve rule (section 7) with these figures: D1 continues (0.53 × 2.4 = 1.27 against
  0.025 × $13.0 = 0.33), D2 continues narrowly (0.69 against 0.62), D3 stops (0.42 against
  1.22). Hence the central stop at 16,384M.
- Per table, the lab gain is spread: six of seven tables ahead, maniacs about level (-0.9 ±
  1.3). The largest is at stations (+6.1 ± 3.3), where R+'s deficit is largest, then mixed and
  nits (+4.5); fish247 +2.9.
- Gain per dollar: about +6.9 for $82 (training, final reading and leaf), about 0.08 bb/100 a
  dollar, above the proposed bar (0.025). Against Route 1 to the same iterations (A1 and its
  leaf build about $26 central, +5.1), Route L's extra +1.7 costs about $56: 0.03 a dollar,
  above the bar but not by much. M4 measures that part at full scale before most of it is
  spent.
- Under search: S searches every postflop decision and none before the flop, so a preflop gain
  should pass through nearly whole, and a postflop one in part (hypothesis; alpha below).

### Route 1: Mark 3 trained on (A0 kept as step one; A1 the fallback)

The same game as Mark 3 and R+'s read. Sections 6 (A0) and 9 have its details.

- **A0** reads Mark 3's calibration files at 2,048M and 4,096M (`strategy-2048000000.bps` and
  `strategy-4096000000.bps`, 5,881,958,696 and 5,881,958,700 bytes in `stages.jsonl`) against
  R+ at the seven training tables with the exploiters, the 4,096M comparison repeated on fresh
  decks. About 1.5 h, **$2.4 central, $4.2 slow, cap $4.80** on a c4a-highcpu-64 (a small run).
  Alternatives: an 8-vCPU machine beside another run, about 8 h and $2.2 (13 h, $3.5 slow;
  Kevin's cap, over 3 hours); or Kevin's Mac, $0 machine time, about 8 h, plus about $0.71 to
  $1.41 of egress. It is kept for three reasons:
  - it is the first full-scale measurement of training gain, which tests the transfer factor
    before Route L spends;
  - its 4,096M file is Route L's matched-iteration comparator at M4;
  - if the file beats R+, it is the current best that Route L's result must beat.
- **A1**, the fallback: continue Mark 3's run from its 4,096M checkpoint with pruning off to
  8,192M, 16,384M and 32,768M under the same curve rule. With the crossover's control curve:
  about +5.1 over R+ at 16,384M. Cost $19.2 central if it stops at 16,384M, $38.7 to 32,768M,
  $50.6 slow; cap $60. Proposed only if M4 stops Route L. If the 4,096M checkpoint is gone, a
  fresh unpruned run of Mark 3's spec costs $5.5 to $7.2 more.

### Route 2 (not recommended): the re-raise menu, Q_re, at full scale

- Size: `six-lean-reraises` at k200, 4,374,137,660 information sets (3.16 times Mark 3), 9.39B
  slots, 177.6 nodes an iteration, dense 113 GB, strategy file 18.8 GB.
- Leaf tables: 138,731 two-player turn starts, **355 GB** in f32 (178 GB in f16), counted by
  `bp2_sizes` (`DESIGN.md` 3.2).
- Machine: c4a-highmem-64.
- At matched iterations Vre has not crossed `six-lean` by 2,048M lab (about 38B full-scale),
  and its steps halve. At matched training it is not stronger at the tables. Matching training
  per information set (about three times the iterations) was costed on 10 Dec at about $300
  central, $460 slow.
- Its one clear advantage is robustness: LBR6-wide-T wins 74 less against it in the lab. That is
  listed as a trade-off forgone (t1) for Kevin.
- `DESIGN.md`'s design A (Q_re plus a multiway flop raise) is the same case: $35 at r = 3, $141
  at r = 12 (`DESIGN.md` 4.1).

### Route 3 (superseded): limps for everyone, unmerged

The same game as Route L without the merge: 10,068,336,284 information sets (7.27 times Mark 3),
21.52B slots, 188.0 nodes an iteration, dense 258.3 GB with the full average, strategy file
43.1 GB, 355,367
two-player turn starts (**910 GB** of leaf tables in f32, 455 GB in f16; `DESIGN.md` 3.2). It
plays the same game as Route L at 2.9 times the memory, and the merge cost nothing in the lab
(+0.01 ± 1.17). Costed on 10 Dec at about $680 central. Not proposed.

### Design B and C (`DESIGN.md`): the next base after Route L

The design worker recommends design B:
- the rich preflop sizes LBR6-wide-T profits from (opens 2x, 2.5x, 5x; 3-bets of the min, 3x,
  1.1 and 2 pots; 4-bets of the min, 2.25x and 1.1 pots);
- postflop shared by players in, last raiser and stack-to-pot band (13 bands);
- buckets 169 / 1,000 / 200 / 200;
- 7.43B slots, 3.45B sets, dense 90 GB, leaf tables 50 GB in f32.

Its training is $39 at r = 3 and $157 at r = 12 (`DESIGN.md` 4.2 and 5), after the engine work
(E1, E4a, E5, E6; parts merged as #251 to #256) and two lab checks:
- L1, the cost of forgetting preflop sizes after the flop (a no-worse test);
- L2, B's value at equal iterations.

How it relates to Route L:
- **B targets the leaks Route L leaves**: raised pots (-3.67) and folded-to pots (-2.56). B keeps
  the limp read, so it leaves the limped-pot leak (-6.63) where it is. The two are
  complementary.
- **B with limps is design C** (B's preflop, limps for every seat, the multiway flop raise;
  18.0B slots, $127 at r = 3, `DESIGN.md` 4.3). Its sharing by band subsumes the merge. The
  crossover removes C's main unknown ("whether limps pay at all"). C's size and the 2^30 decision
  points of its full tree (E4b, 2 to 3 more weeks) remain.
- **Today's engine refuses to share a merged tree by band** (`abstract_game/src/share.rs`,
  `ShareError::Merged`), so Route L's game cannot simply be "B plus merged limps" without
  engine work.
- **Recommended order**: Route L now, on today's engine. B's engine work and L1 and L2 continue at
  $0. If they pass, the next base is B with limps (C, or a smaller limp tree first counted, as
  `DESIGN.md` suggests), and Route L's file is the one it must beat at the tables with the
  exploiter guards.

### Side by side

| | Route L (recommended) | Route 1, A1 (fallback) | Route 2, Q_re | Route 3, limps unmerged | Design B (DESIGN.md) |
| --- | --- | --- | --- | --- | --- |
| Game | `six-lean`, merged limps, k200 | Mark 3's | `six-lean-reraises` | `six-lean`, limps for everyone | rich preflop, shared postflop, flop k1000 |
| Information sets | 3.33B (2.41 times) | 1.385B | 4.37B | 10.07B | 3.45B (shared) |
| Lab evidence at matched iterations | **+3.48 ± 0.74 at 2,048M** | control curve, ratio about 0.5 | -1.01 ± 0.50, not crossing | same play as Route L | L1, L2 not run |
| LBR6-wide-T in the lab, against `six-lean` | -8.2 ± 3.6 | | **-73.9 ± 4.5** | | unmeasured |
| Engine | today's | today's (+ the pruning override) | today's | today's | E1, E4a, E5, E6 (in progress) |
| Machine | c4a-highmem-64 | c4a-highcpu-64 | c4a-highmem-64 | c4a-highmem-64 | c4a-highmem-64 (128 GB with E3) |
| Training, central | $35 to $110 ($60 expected) | $19 to $39 | about $300 | about $680 | $39 (r = 3) to $157 (r = 12) |
| Training cap | **$180** | $60 | about $500 | about $1,100 | not proposed |
| Leaf tables, f32 / f16 | 310 / 155 GB | 118 / 59 GB | 355 / 178 GB | 910 / 455 GB | 50 / 25 GB |
| Expected over R+, blueprint | **+6.9 (+5.3 to +10.6)** at 16,384M | +5.1 (+4.0 to +7.9) | Route 1's or less at the tables | Route L's | unmeasured; ceilings +3.7 and +0.9 on two leaks |

## 5. Recommendation and the decisions for Kevin

**Recommended: Route L**, in this order:
1. **$0, now**:
   - the free check's additions (section 8, about two container-days);
   - Route L's job and reader, with tests and the dry run (section 11);
   - a listing of Mark 3's run folder on Kevin's Mac.
2. **A0** (cap $4.80, a small run).
3. **The independent review** of this plan and the job code, with its findings answered.
4. **Route L's training** (cap $180), read at 2,048M and 4,096M, then doubling by doubling under
   the curve rule.
5. **Route L's final reading** (fresh decks and a repeat), then the leaf build if it passes, in
   one run (cap $30).
6. **S1b's launch** on the result: S, and S_pf as S1b's plan decides, with the latency harness.

Decisions for Kevin:
1. **Limps on the tree.** His decision of 2 Dec (item 2) kept limps off until a $0 study of
   cheaper alternatives and the memory were in. Since then:
   - `LIMP_ALTERNATIVES.md` and `LIMP_APPROX.md` have been written;
   - the crossover now measures merged limps ahead at matched iterations with three trainings
     an arm;
   - this plan gives the memory.

   Recommended: merged limps in the base (Route L).
2. **Route L's cap: $180**, once the free check reads clean and the review's findings are
   answered (central $60 expected, slow to 32,768M $154). Or $100 with a stop at 16,384M at the
   latest. Then **the final reading and leaf build's cap: $30**.
3. **A0's machine**: a c4a-highcpu-64 (about $2.4, cap $4.80, pre-authorized as a small run once
   the quota is free), an 8-vCPU machine beside another run (about $2.2, his yes, over 3 hours),
   or his Mac ($0 machine time, about $0.71 to $1.41 of egress).
4. **The per-dollar part of the curve rule** (ROADMAP 2.10): keep it, with the expected stop at
   16,384M, or waive it for strength. Waived, the run goes to 32,768M while each doubling gains
   and the exploiters hold: about +0.7 more for about $50. The "+2 in all" line is met by the
   series (+6.9 central) either way.
5. **Trade-offs t1 and t4** (section 9):
   - t1, the re-raise menu's robustness forgone (LBR6-wide-T 74 lower in the lab);
   - t4, the multiway postflop menu and its all-in kept as in R0-P (the -2.87 leak).

   Both are listed; neither is changed here.
6. **Design B's engine work** continues at $0 as approved, and its lab checks L1 and L2 decide
   whether B with limps follows Route L. That scope is the manager's and his; nothing here
   changes it.

Said once, not argued again: S on R+ is -5.91 ± 1.55 against B0. With Route L's +6.9 (+5.3 to
+10.6) and 0.5 to 1.0 of it surviving search, the central projection is about -0.7 (-3.3 to
+4.7). S1b's +1.5 bar needs alpha times the gain at 7.4 or more, the upper part of the range. The
rest is mostly B0's exploitation of these bots (L3's, or the decision note's option 3), both
Kevin's.

## 6. A0, pre-registered (the reading of Mark 3's 2,048M and 4,096M files)

Written before any figure is seen; the launch brief copies it. Unchanged from 10 Dec except that
its 4,096M figure now also feeds Route L (sections 4 and 7).

- **Files**: base R+ on Mark 3 (sha256 `0b20bc0b...75817445`); candidates `strategy-4096000000.bps`
  (first) and `strategy-2048000000.bps`, from Mark 3's run folder, read only. Their sha256s are
  recorded at the job's first start and checked at every restart, and their sizes against
  `stages.jsonl`.
- **Agents**: every file with R+'s read: `blueprint:<file>?tables=<k200>&read=never-all-in+near-all-in&map=1`.
- **Tables** (S1b's tuning set; the held-out tables are not played): mixed, stations, nits, tags,
  lags, maniacs and fish247.
  - 60,000 hands a table, `tools/compare.py`, duplicate deals, "replayed 6 times", each deck one
    unit.
  - Table i (in that order) on seed 1,302,961 + i. Both candidates play the same decks, so
    d4 - d2 is paired.
  - **The repeat**: 4,096M against R+ again on fresh decks, table i on 1,302,971 + i, the same
    size (d4'), so that the base choice repeats on fresh seeds.
- **Exploiters**, paired by deal, against 4,096M, 2,048M and R+: LBR6-fcpa6 at 20,000 deals
  (seed 1,302,968) and LBR6-wide-T at 6,000 deals (1,302,969).
- **Arena**: each candidate at one seat among five R+, 3,000,000 deals (1,302,970); reported
  (on-menu only).
- **Figures**:
  - d4, d4' and d2 (candidate minus R+, pooled and per table), and g = d4 - d2 with its paired
    SE;
  - the exploiters' De (winnings against the candidate minus against R+) with SE;
  - the arena;
  - the off-tree share by street, and unreplayable hands (expected 0).
- **Reading**, in this order:
  - **4,096M is the base candidate** if d4 >= 2.5 SE(d4) and d4' >= 2.5 SE(d4') (the repeat), and
    De + 1.96 SE(De) < Te for both exploiters (Te 10 for fcpa6, 20 for wide-T: ROADMAP 2.2,
    decided by Kevin on 3 Dec, question 32).
    Route L's final reading then compares against this file.
  - Otherwise **2,048M** if d2 >= 2.5 SE(d2) and the guards hold. It has no repeat in A0, so it
    is reported as a candidate pending one.
  - **Neither**: R+ stays the comparator.
  - A d4 between 0 and 2.5 SE is reported as "not shown stronger" and goes to Kevin.
- **Stops**: the cap. A sha256 or size mismatch refuses before any hand. An unreplayable hand is
  reported, not dropped.
- Not a promotion: nothing replaces R0-P as an agent version on A0, and S1b's gate judges the
  final agent.

## 7. Route L's readings and stop rules, pre-registered

Written before any figure is seen; the launch brief copies it, and the reader script is frozen
with its sha256 in the brief. Every reading is read once, on the training machine with training
paused. Agents: `blueprint:<file>?tables=<k200>&read=never-all-in+near-all-in&map=1` for every
file, as the crossover played Vlm.

**Training**:
- Mark 3's cloud trainer settings, with `"dense": {}` (the full average), the menu `six-lean`,
  `"limp": "merged"`, pruning none and linear weighting;
- the k200 tables (sha256s recorded);
- seed 1,302,921, 64 threads;
- stage files at 1,024M, 2,048M, 4,096M, 8,192M, 16,384M and 32,768M, each with its sha256;
- timed checkpoints every 45 minutes, the last two kept.

**Calibration stop.** After 30 minutes of training the job records iterations a second, resident
memory and the first checkpoint's write time. It **stops and reports** (about $2.5 spent) if:
- the speed is under 141,000 a second (0.8 times the slow figure);
- resident memory exceeds 110 GB in training (the model's 88.4 GB plus 25%);
- or a checkpoint takes over 5 minutes.

**M2, at 2,048M.** L2048 against R+ at the seven tables, 60,000 hands a table, on A0's decks
(table i on 1,302,961 + i), so that the whole curve, and A0, pair by deck: d(2,048).

**M4, at 4,096M.** Three parts:
- (a) L4096 against R+ on A0's decks: d(4,096); g0 = d(4,096) - d(2,048), paired.
- (b) **The matched-iteration reading, the crossover at full scale**: L4096 against Mark 3's
  4,096M file with R+'s read, directly, 120,000 hands a table on seeds 1,302,961 + i (SE about
  0.5): x4.
- (c) LBR6-fcpa6 (20,000 deals, 1,302,968) and LBR6-wide-T (6,000 deals, 1,302,969) against
  L4096: De against R+, paired by deal with A0's readings.

**Continue past 4,096M** if all four hold:
- x4 - 2.5 SE(x4) > -2.0: merged limps are not shown worse than Mark 3 at matched iterations,
  Kevin's no-worse form;
- x4 > 0, the point estimate: merged limps ahead of Mark 3 at matched iterations (Kevin's
  decision, 15 Dec 2026, on the independent review's S3: without it, a menu that buys nothing
  over Mark 3's game, at 1.31 times the cost an iteration and 2.5 times the memory, would let
  Route L go on); when it fails, A1 is the alternative;
- De + 1.96 SE(De) < Te for both exploiters against R+ (Te 10 and 20);
- 0.53 g0 >= 0.025 x C(D1) = 0.025 x $13.0, that is g0 >= 0.61. If Kevin waives the per-dollar
  part (decision 4), this condition reads g0 > 0, as each doubling's reads g_k > 0.

Otherwise **stop**: L4096 is kept and reported, BR6 is not run, Route L ends, and Route 1's A1
goes to Kevin as the fallback. x4 is also reported against the crossover: "ahead" if
x4 >= 2.5 SE(x4), "no clear difference" otherwise.

**D1, D2, D3 (at 8,192M, 16,384M, 32,768M).** At each stage s:
- s against R+ on A0's decks (60,000 a table): d(s), and g_k = d(s) - d(s/2), paired;
- the two exploiters against s on A0's seeds: De(s) - De(s/2), paired by deal.

**Continue** to the next doubling if both hold:
- 0.53 g_k >= 0.025 x C_next, with C_next written in the job's config: D2 $24.8, D3 $48.6, so
  g_k >= 1.17 before D2 and >= 2.29 before D3. These are the costs at the central speed
  (241,000 iterations a second); the bars stay these dollars whatever the calibration measures
  (the review's M5, accepted: a run at the calibration's floor, 141,000 a second, pays up to 1.71
  times as much a doubling, so the rule then goes on more readily than its per-dollar logic says;
  the calibration's speed is in the run's summary beside every reading);
- De(s) - De(s/2) + 1.96 SE < Te for both exploiters.

Else stop:
- the result is s if g_k > 0 and its exploiter condition holds, else s/2;
- 32,768M is the last stage;
- if Kevin waives the per-dollar part, the rule keeps only g_k > 0 and the exploiter condition.

The ratio 0.53 is fixed now (the lab's t256 doublings; the crossover's control ratios are 0.49,
0.47 and 0.56). Noise: at an SE of about 0.7 a reading, a wrong call costs at most one doubling's
gain (under +1.3) or its dollars. The rule is a spending rule, not a promotion.

**BR6** on the result (training seed 1,302,979, valuation 1,302,980 + seat, as A1 had): reported
beside Mark 3's (+4.67 ± 0.48 and +5.29 ± 0.48, 4 Dec), never judged across the two. Their menus
differ, and BR6's values live in each agent's own abstract game (ROADMAP 2.2). Its budgets are
Mark 3's, on a game 2.41 times larger, so the same iterations give a looser lower bound: Route
L's BR6 may read lower partly from less training of the responder, and the report says so.

**The final reading (the base choice)**, after the run, at the start of the leaf build's run on
a c4a-highcpu-64 (about 1 h, $1.7, inside that run's cap; the build follows only if F passes).
The result F is read against the current base: Mark 3's 4,096M if A0 made it the base candidate,
else R+.
- The tables: directly, 60,000 hands a table on fresh decks (table i on 1,302,922 + i), and
  repeated on 1,302,929 + i: y and y'.
- LBR6-fcpa6 (1,302,936, 20,000 deals) and LBR6-wide-T (1,302,937, 6,000 deals) against F and
  the base.
- The arena: F at one seat among five of the base, 3,000,000 deals, 1,302,938; reported.
- The off-tree share by street.

**F becomes S1b's base candidate** if y >= 2.5 SE(y), y' >= 2.5 SE(y') and De + 1.96 SE(De) < Te
for both exploiters. Otherwise it is reported and the current base stays. This is not a promotion
of an agent version: S1b's gate judges the searcher built on it.

**Stops**:
- the cap;
- a sha256 or size mismatch refuses before any hand;
- an unreplayable hand is reported, not dropped;
- a shard of a reading that fails is played again once from its start (each shard is fixed by
  its seed and deal numbers); a second failure is recorded and ends the run (the job exits 2),
  and a relaunch is Kevin's. After a preemption the next machine keeps the finished shards and
  plays the rest, so a reading's figures are those of one uninterrupted run (the review's S7: the
  plan now says what the job does).

## 8. The free check ($0), and the optional alpha check

**Safeguard 2 asks for a small version at $0 against every kind of opponent the gate uses.** Most
of it is done:
- **Done, the crossover** (`crossover/README.md`). Vlm against C (the lab stand-in for Mark 3)
  and Vre, three trainings an arm, five rungs to 2,048M lab:
  - the seven tuning tables (60,000 hands a table, against one reference R, the current best's
    stand-in);
  - LBR6-wide-T (sizes off the menu, limps and opens of 2x, 3.5x and 5x in its grid), cost and
    memory.

  Its results are section 2's. No held-out table was played.
- **Added here, before Route L's launch** (lab spec as the crossover's: k10, 100bb, dense, full
  average, no pruning, four threads; the held-out tables not played):
  - **Training**: a fresh Vlm (seed 1,302,939) and a fresh C (1,302,940), each to 1,024M lab:
    about 19.5 h and 11.5 h on four threads, in two containers.
  - (i) **Direct, Vlm against C**, the seven tables, 60,000 hands a table, table i on
    1,302,941 + i, with the **off-tree share by street** for each (limps are on Vlm's tree, so
    its share should fall).
  - (ii) **LBR6-fcpa6** against both (20,000 deals, 1,302,948): De = Vlm minus C, paired. The
    crossover ran wide-T only.
  - (iii) **The arena**: Vlm at one seat among five C, 3,000,000 deals, 1,302,949; reported.
  - (iv) **BR6** against both (training 1,302,950, valuation 1,302,951 + seat); reported only
    (different menus).
  - (v) **Search on a merged base**: the turn-start leaf tables built on the lab Vlm file
    (1,302,957; `search::leaf::turn_starts_in` deduplicates node ids, so it should walk the
    merged graph, unverified). Then S on Vlm against Vlm at the seven tables, 3,000 hands a
    table, on item (i)'s decks. This is a function check (the build, the ranges through merged
    limp lines, no crash, no unreplayable hand) and a sign check.
  - (vi) **Coverage**: `../r0_search/diagnosis/`'s `bet_spots.py`, `spots.py --from` and
    `untrained.py` on both files. Two shares: decision points the tables reach that are still
    near uniform, on limp lines and in pots of four or more. A bigger tree can leave rare lines
    untrained; this measures it.
- **Stop and report before Route L** if:
  - (i) is below -2 SE pooled (against the crossover);
  - (ii)'s De + 1.96 SE exceeds 10;
  - (v) fails, or S on Vlm loses to Vlm at 2 SE;
  - (vi) shows Vlm with a clearly larger near-uniform share than C at the spots the tables
    reach;
  - or anything systematic appears (a table where Vlm loses at 3 SE, a street where its
    off-tree share rises).
- About two container-days. Seeds `s1b-blueprint2-route-l`.

**Alpha check (optional).** The share of a blueprint gain that survives S: S on the lab Vlm at
1,024M against S on the lab C at 1,024M, against Vlm minus C as blueprints. About two
container-days more on item (v)'s tables. It would turn section 5's -3.3 to +4.7 into a narrower
projection. Seeds from the held part of the allocation, with their own entry first.

## 9. The four safeguards for Route L (and A0)

**1. Trade-offs** (bb/100; how measured):

| | Choice | Cost estimate | Measured by | To Kevin? |
| --- | --- | --- | --- | --- |
| t1 | `six-lean`'s preflop raise sizes kept (no re-raise menu, no B sizes) | at the tables, none at matched training (Vre -1.01 ± 0.50); raised pots carry -3.67 (B's ceiling +3.7, unmeasured); against exploiters, the re-raise menu's **74 lower LBR6-wide-T** forgone | LBR6-wide-T and fcpa6 at every reading; B's L2 later | **yes** (robustness forgone, over 2 against an exploiter) |
| t2 | Limps on the tree, merged (imperfect recall of limp order after the flop) | lab +3.48 ± 0.74 net of the merge; merge against full limps +0.01 ± 1.17; one older single training disagrees (P2, -1.46 ± 1.29 at 180M) | M4's direct matched-iteration reading at full scale (stops the run if shown worse) | **yes** (Kevin's 2 Dec decision on limps) |
| t3 | k200 buckets kept (169 / 200 / 200 / 200) | 0.259 ± 0.064 on Mark 3 | the spot bank's bucket error | no |
| t4 | `six-lean`'s postflop menus kept, the multiway all-in included | menu error 0.121 ± 0.027 on the tree; the multiway weak-hand bets -2.87 pooled (-18.6 at stations), part coverage, part menu | the tables' per-table figures; free check (vi) | **yes** (status quo from R0-P; over 2 at stations) |
| t5 | Training stopped by the curve rule (16,384M expected, r = 4.9 iterations an information set; r = 12 would be 40B) | the next doubling's projected +0.4 to +0.7 forgone | each doubling's reading | no (the rule is pre-registered; its waiver is decision 4) |
| t6 | M4's comparator is Mark 3's pruned index run (pruning on from 140M), against an unpruned dense run | about 0 (E1b, no interval excludes 0; dense equals the index bit for bit on one thread) | none separately: it is inside x4 | no |
| t7 | Readings at 60,000 hands a table (SE about 0.7) | a wrong continue or stop: at most one doubling's gain (under +1.3) | none: it is the measurement | no |
| t8 | Spot machines | none for strength; a preemption loses at most 45 minutes | the restart log | no |
| t9 | Projections by the lab's mapping (18.4 times) and a transfer of 0.5 to 1.0 | none for strength: every stage is measured before the next is paid | the readings | no |
| t10 | Selection on the tuning tables only | none; the held-out tables judge at S1b's gate | S1b's gate | no |
| t11 | S's leaf tables in f32 at 16 lanes, as Mark 3's (f16 halves them) | none at f32 | the leaf build's own checks | no |
| t12 | c4a-highmem-64 rather than a checked c4a-standard-64 | none for strength; about 20% of the dollars, perhaps | the launch's price check | no |

**2. Free check before paying**: section 8. The crossover is the tables and off-menu part, at
$0. The additions cover fcpa6, the arena, BR6, the off-tree share, search on the merged base and
coverage. Route L's job is a new pipeline, so it also gets the mandatory dry run (`tools.cloud
local-test` on lab files, and `launch --dry-run` for the price and cap lines). A0's job is a new
configuration and gets one too.

**3. Coverage** (which opponents and sizes each condition tests):

| Reading | Opponents | Bet sizes | Not covered |
| --- | --- | --- | --- |
| Tables (M2, M4, every doubling, the final reading) | the seven tuning tables of rule bots, including limpers (stations, fish247, mixed) | the bots' own sizes, mostly on the menu (off tree 0.3% to 5.2% for R+) | held-out tables (S1b's gate), B0 directly (S1b's gate), people, adaptive bots |
| M4 (b), direct | Mark 3's 4,096M file with R+'s read | menu sizes both ways, limps against a tree that reads them as opens | |
| LBR6-fcpa6 | a local best response | fold, call, pot, all-in | sizes in between |
| LBR6-wide-T | a local best response | a wide grid off the menu: 0.2, 0.5, 1.1 and 2 pots, min-raises, **limps**, opens of 2x, 3.5x and 5x | wide-H (S1b's gate only) |
| Arena | five copies of the base | menu sizes only | anything off the menu |
| BR6 (result) | a best response inside the abstract game | menu sizes only | reported, not compared across menus |

The early conditions don't only meet the agent's own menu. From M2 on, the tables and (at M4)
LBR6-wide-T bring off-menu sizes and limps, and the free check's additions are run before any
money is spent.

**4. Independent review**: Route L leads to more than $10 (cap $180), and so does the leaf build
(cap $30). A fresh session reviews, before launch:
- this plan;
- Route L's job and reader code;
- the leaf build's path on a merged (graph) tree.

It is given the plan and the code, not this plan's conclusions about them. Its findings are
answered in the launch brief. A0 is under $5 and 3 hours and wouldn't need one, but with
Kevin's 10 Dec guidance its job code gets a fresh-session review too.

The review of 15 Dec (`route_l/LAUNCH.md`, "The independent review") covered the final reading's
config (`make_config final`) and the leaf walk on a merged tree (the fix and its tests), not the
$30 run itself. That run's job (the final reading, then the leaf build) is built
(`tools/s1b_bp2/final.py`, 17 Dec) and its dry run done (`route_l/dry_run_final/README.md`),
with the disk sized from the build's measured peak: 619.1 GB, the parts and the table at once
(the 310 GB above was the table alone), on a 700 GB disk. Its fresh review (it is over $10,
`route_l/REVIEW_FINAL.md`, 17 Dec) is answered in `route_l/LAUNCH_FINAL.md`, "The independent
review": the batched restore (B1), the cost without a preemption and with one (S1), R+ as the
base to Kevin (S2), the memory priors on F's tree (S3: compare and lbr6 2.0 GB, the arena 2.5),
step 6's download without the arena's rows (S4), and the minor items. The two-player turn starts are
counted with the fixed `TableLeaves`: the free check's readings dry run built the leaf tables on
Vlm's merged 32M stage (six-lean, merged limps, 100 bb: Route L's betting tree, which the card
buckets don't change) and wrote 120,922, the scratch walk's count.

## 10. Play time: memory and decision speed against the 10 s deadline

Reported, not a gate in research (`CLAUDE.md`, "Decision speed"). The finished app's hard limit is
10 s a decision, with the blueprint as the fallback (Kevin, 10 Dec, relayed). The latency
harness (`engine/crates/arena/README.md`, "Latency": `latency::Guarded`) plays any agent behind a
deadline with a fallback and counts fallbacks and violations.

| Base | Blueprint file (the fallback) | S's leaf tables, f32 at 16 lanes / f16 | Two-player turn starts | Preflop leaf (S_pf, pots of two) |
| --- | ---: | ---: | ---: | ---: |
| R0-P, R+, Route 1 (same tree) | 5.88 GB | 117.8 / 58.9 GB | 45,999 | 1.36 GB |
| **Route L, merged limps** | **14.66 GB** | **309.6 / 154.8 GB** | 120,922 (counted here) | about 5.6 GB (estimate) |
| Route 2, Q_re | 18.8 GB | **355 / 178 GB** | 138,731 | larger, not measured |
| Route 3, limps unmerged | 43.1 GB | **910 / 455 GB** | 355,367 | larger, not measured |
| Design B (shared by band) | 14.9 GB | 50 / 25 GB | 19,694 shared | under 0.5 GB |

The 10 Dec draft scaled the leaf tables of Routes 2 and 3 by `blueprint size`'s turn starts (4.06
and 4.64 times). That count is of distinct turn states, not of the tree's two-player turn start
nodes the leaf build uses. The figures above are `bp2_sizes`'s node counts (`DESIGN.md` 3.2) and
this plan's count for merged limps.

- **The blueprint alone** decides in microseconds once its pages are in memory (lab files: p99
  0.013 to 0.08 ms, worst 0.5 to 2.9 ms). A first touch of a page reads the disk, about a
  millisecond (hypothesis). As the fallback it meets 10 s for every base.
- **S at full scale** (the judged run's speed run on Mark 3, 903 decisions, one thread, guard
  59 s, deadline 60 s): p50 281 ms, p95 13.0 s, p99 32.5 s, worst 40.9 s; 0 fallbacks.
  - Behind a 10 s deadline on one thread, a little over 5% of decisions would fall back to the
    blueprint (p95 13.0 s), and every fallback gets the stronger blueprint.
  - S's own tree is set by its own menu, not the base, so its solve time should not change with
    Route L (hypothesis, measured in S1b's launch as for every major version).
  - What the base changes is residency. 310 GB of leaf tables stay resident on the 512 GB play
    machine in f32, beside the 14.7 GB blueprint. Q_re's 355 GB would too; the unmerged limps'
    910 GB would need f16 and would still not fit with room to spare.
- **On Kevin's Mac** (8 GB memory, about 18 GB free disk, per `DESIGN.md` 6):
  - Route L's 14.66 GB file fits the disk, tightly, memory-mapped. At 1 byte a slot (E7, 2 to 3
    days of work) it would be 7.3 GB.
  - None of these leaf tables fits the Mac. Search there is the deployment track's (L5: smaller
    tables, fewer lanes, f16, or a value network).
- **L3**, the opponent-adaptation layer, adjusts the search's opponent model and adds work to
  each solve. Its latency is reported on top of S's by that track.

## 11. $0 work before launch, and what isn't verified

- **Route L's job** (a new pipeline). Train to a stage, pause, read (`compare.py`, `lbr6` at full
  scale), apply section 7's rules, continue or stop, run BR6 at the end, upload, delete the disk.
  - Built on the cloud trainer and `tools/s1b_r0s/`'s reading code; whichever needs the smaller
    change.
  - Tests with fake tools: every branch of section 7, the cap, a restart mid-stage, the disk's
    deletion.
  - `local-test` on lab files, and `launch --dry-run`.
- **The reader** for M2, M4, the doublings and the final reading, frozen with its sha256 before
  launch.
- **A0's job**: a configuration of `tools/s1b_r0s/job.py` with blueprint-only comparisons and
  three files, or of `tools/phase8_checks/job.py`, whichever needs the smaller change. Tests and
  the dry run.
- **The merged graph through search** (free check item (v)): ranges through merged limp lines,
  the turn-start enumeration, the leaf build. A unit test at small scale goes with it.
- **Done here**:
  - the k200 counts of the merged game (crossover `size_k200.jsonl`, 3,334,421,084 sets);
  - its two-player turn starts, 120,922 (a scratch walk of the graph, matching `bp2_sizes` on
    the two counts it shares);
  - Q_re with merged limps, 21.55B slots (`bp2_sizes`).
- **The final run's job** (the final reading, then the leaf build; section 4): built 17 Dec
  (`tools/s1b_bp2/final.py`, `make_config final-run`, a config for each result Route L can
  give), with tests and a dry run at $0 (`route_l/dry_run_final/README.md`: the job end to end
  under the real supervisor, SIGTERM and a new machine mid-build, the leaf build's disk, memory
  and time measured on Route L's tree and scaled to k200). Launch brief
  `route_l/LAUNCH_FINAL.md`. The fresh review is answered there; open: Kevin's answers in step
  0 (the cap, and R+ as the base) and step 2's check of Route L's records for the priors.
- **Not verified, for Kevin's listing at $0** (no paid action):
  - that Mark 3's run folder still holds `strategy-2048000000.bps` and
    `strategy-4096000000.bps` (`../../phase8/LAUNCH_CHECKS.md` has the listing command);
  - that it holds the 4,096M checkpoint (needed only for A1).

  If the 4,096M file is gone:
  - A0 reads 2,048M only;
  - M4 (b) compares against R+ (weaker evidence for the menu's part);
  - the crossover stands as the matched-iteration evidence.
- **Not verified, the speed at full scale**: 241,000 a second rests on the lab's ρ (1.70) and
  Mark 3's index speed. The calibration stop measures it in the first hour.

## 12. Seeds

- `s1b-blueprint2`, 1,302,961 to 1,303,000 (registered 10 Dec):
  - A0's tables 1,302,961 + i, fcpa6 968, wide-T 969, arena 970;
  - A0's repeat 1,302,971 + i (978 spare);
  - BR6 on the result of A1 or Route L, whichever runs: training 979, valuation 980 + seat;
  - A1's lab free check 986 to 996, used only if A1 is proposed;
  - 997 to 1,000 held.

  Route L's curve readings reuse A0's deck and exploiter seeds by design, so the curve pairs with
  A0.
- `s1b-blueprint2-route-l`, 1,302,921 to 1,302,960 (registered here):
  - Route L's training 1,302,921;
  - the final reading's tables 922 + i, its repeat 929 + i;
  - final fcpa6 936, wide-T 937, arena 938;
  - the free check's lab trainings: Vlm 939, C 940;
  - its direct tables 941 + i, fcpa6 948, arena 949;
  - its BR6 training 950 and valuation 951 + seat;
  - its leaf build 957, which the final run's leaf build on Route L's result also uses (the
    manager's brief, 17 Dec);
  - 958 to 960 held.

## 13. Sources

- This folder:
  - `DESIGN.md` (PR #241) and `sizes/` (`bp2_sizes`, `cost.py`);
  - `crossover/README.md`, `PREREG.md` and `results/` (PR #240);
  - `INTERFACES.md` and `REVIEW_242.md` (design B's parts).
- S1b:
  - `../r0_search/DIAGNOSIS.md` and `diagnosis/` (#250);
  - `../r0_search/judged_results/` (#247);
  - `../r0_search/PLAN.md`;
  - `../S1B0_DECISION.md`, `../mac_r0p/RESULT.md`;
  - `../preflop/results/README.md` (t128, t256), `../menu_mark3/results/README.md`;
  - `../br6_mark3/results/README.md`.
- Earlier work:
  - `../../s0/mac_mark3/results/split/`;
  - `../../phase8b/s1a/LIMP_ALTERNATIVES.md` and `LIMP_APPROX.md`;
  - `../../phase8b/s1a/full_average/` (`RESULT.md`, `BENCH_RESULT.md`);
  - `../../phase8/` (trainer, calibration, `CHECKS.md`, `LAUNCH_CHECKS.md`);
  - `../../phase8b/cfr_pruning/AUDIT.md`.
- `experiments.md`: E1b, the pruning audit, S_pf option B, the judged run, the diagnosis, the
  dense layout's conditions and bench.
- ROADMAP 2.2, 2.10, 4 and 13.
- Code: `engine/crates/abstract_game/src/table.rs` (`Limp::Merged`, `count_table`),
  `src/share.rs` (`ShareError::Merged`); `engine/crates/search/src/leaf.rs` (`turn_starts_in`).
