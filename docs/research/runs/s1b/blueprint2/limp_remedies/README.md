# S1b limps: remedies at lab scale, at $0 (18 Dec 2026)

The question, asked by the manager after the limped-pot diagnosis (`../route_l/diagnosis/`):
**is there a limp rule, or a play-time remedy, that keeps the strength limps give while removing
the extra exploitability in limped multiway pots?**

It is not a gate: nothing here promotes, stops or changes an agent, B0, a gate or a rule. It was
pre-registered in `PREREG.md`, committed before any training or reading, and the rules below are
read as written there. Two readings were added after seeing figures and are marked so where they
appear. The held-out tables were not used.

Everything ran in one cloud session's container (4 cores, 15 GB): **no cloud spend ($0)**.

**Added 24 Dec 2026:** everything below is at 64M iterations. `length/README.md` trains the same trees to
512M: M then does beat S, L2 keeps about 0.4 of that lead, and the exploiter's excess does not train
away.

## The answer

**At lab scale, one rule passes as written: L2.** In L2, only the cutoff, the button and the
small blind may limp, and at most two players limp. But the pass is weaker than it sounds,
because at lab scale limps give no strength to keep.

- **M does not beat S at the lab's tables.** M, Route L's merged limps, scores −0.00 ± 1.28
  bb/100 against S, the small blind only, at the seven tuning tables (z 0.0). E, every limp its
  own tree, scores +1.76 ± 1.26 (z 1.4). So the lab does not reproduce the full-scale strength:
  there, L4096 beat Mark 3 by +4.61 ± 0.45. "Keeps M's strength" therefore only means "not
  measurably worse than M". It fails only on an observed loss to M of more than about 2.7
  bb/100 (two SE), so a smaller true loss would pass.
- **L2 removes more than half of the excess.**
  - LBR6-fcpa6 wins +3.23 ± 0.53 bb/100 more against L2 than against S in flops of three or more
    players, against +7.25 ± 0.58 for M. L2 minus M there is −4.02 ± 0.59 (z −6.8).
  - At the tables, L2 scores −1.30 ± 1.21 against S and −1.30 ± 1.37 against M. Neither differs
    from zero.
  - Its tree is 1.05 times S's, against M's 2.49.
- **A limping exploiter finds no large hole in L2 either.** This wide-T reading was added after
  L2's fcpa6 figures; seed 1, 6,000 deals. Over S, wide-T wins +4.59 ± 3.92 in flops of three or
  more against L2 and +7.76 ± 4.31 against M. In total it wins −7.83 ± 8.68 against L2 and
  −23.60 ± 9.49 against M.
- **F and L1 make it much worse.** They let a seat limp first but forbid the limp behind it.
  LBR6-fcpa6 wins +59.7 ± 1.4 (F) and +23.5 ± 1.1 (L1) bb/100 more against them than against S,
  against +7.5 for M.
  - The cause is how a blueprint reads an action its tree does not have. LBR6 calls behind the
    limp, as S's preflop does facing what it reads as the smallest open. That second limp is not
    on F's or L1's tree, so the blueprint reads it as the raise above the limp. The blueprint
    then plays a pot that is not the one on the table, and loses about 40 to 54 bb a hand in
    those pots (section 4).
  - This is the failure S1a recorded for F in `../../../phase8b/s1a/LIMP_ALTERNATIVES.md`.
  - The tables do not show it (F −0.32 ± 1.25, L1 −0.39 ± 1.21); the exploiter does.
- **M_nl costs strength.** M_nl is M's file with its own limps removed at play time. It scores
  −2.60 ± 0.61 against M at the tables (z −4.2), and −2.61 ± 1.25 against S. Its fcpa6 figure
  (+3.27 ± 0.96 over S) is low by construction, as the pre-registration said.
- **The search arm could not be read here.** LBR6 asks the searching agent for its strategy over
  a whole range at each of its decisions. In M's limped multiway pots each of those queries is a
  multiway solve. The pilot's 10 deals had not finished after two hours, so at most 30 deals would
  fit in the six-hour budget, against the 200 the pre-registration needs. By its rule the arm was
  not run (section 6).

## Options for Kevin

Lab scale (k10, 64M), two trainings an arm unless said; bb/100.

- **Strength**: Y minus S at the seven tuning tables.
- **Exploitability added**: LBR6-fcpa6 against Y minus against S. The total is over all hands;
  "3+" is the part from flops of three or more players.
- **Size**: the k200 tree's slots, as a multiple of `six-lean`'s 2.94 billion.

| Option | Strength | Exploitability added, total | 3+ | Size |
| --- | ---: | ---: | ---: | ---: |
| S: the small blind only (R+'s, Mark 3's) | 0 | 0 | 0 | 1.00 |
| M: everyone, merged (Route L's) | −0.00 ± 1.28 | +7.51 ± 1.00 | +7.25 ± 0.58 | 2.49 |
| E: everyone, every line its own tree | +1.76 ± 1.26 | +6.75 ± 1.00 | +7.43 ± 0.57 | 7.32 |
| **L2**: CO, BTN and SB, two limpers at most | −1.30 ± 1.21 | +3.52 ± 0.97 | +3.23 ± 0.53 | 1.05 |
| L1: CO, BTN and SB, one limper | −0.39 ± 1.21 | +23.49 ± 1.13 | +24.17 ± 0.80 | 1.03 |
| F: anyone, first in only | −0.32 ± 1.25 | +59.67 ± 1.38 | +60.96 ± 1.12 | 2.16 |
| M_nl: M's file, never limping itself | −2.61 ± 1.25 | +3.27 ± 0.96 (by construction) | +2.35 ± 0.52 | 2.49 |
| Ms: M's file, searched | not played (PREREG 4.1) | not read (section 6) | | 2.49 + leaf tables |

At full scale, only M is measured: L4096 against Mark 3, +4.61 ± 0.45 at the tables (x4).

The options, with their trade-offs:

1. **Keep M (Route L as trained).**
   - Its strength at full scale is measured.
   - It costs the limped multiway excess (+7.25 at lab scale, mostly LBR6 in the big blind) and
     2.49 times S's tree.
   - Nothing here makes M less exploitable without retraining.
2. **Move the next blueprint to L2.**
   - It has more than half the excess removed (−4.02 ± 0.59 against M in 3+ flops).
   - Its tree is 1.05 times S's: 58% fewer slots than M, so more buckets or more iterations
     per dollar.
   - No large hole against a limping exploiter at this resolution (wide-T, seed 1).
   - Unknown: whether L2 keeps M's full-scale strength. The lab cannot tell, because M shows none
     here. Measuring it needs an L2 training at a scale where M beats S, which is paid and
     Kevin's call.
   - L2 keeps the limps where M makes them most (CO, BTN, SB). It drops UTG's and HJ's, 11 to
     14% first-in limps in M. A bot's limp from those seats is read as the smallest open, as S
     reads it today.
3. **F or L1 only with a new reading for the limps they leave off**, such as an extra limper
   read as folded with its chip left in the pot. Without one, they are the most exploitable trees
   here. No such reading is built.
4. **M_nl is not an option.** It loses 2.6 against M with the same tree.
5. **Search on M's file is untested here.** Reading it needs LBR6 against a searching agent in
   limped multiway pots, at 12 minutes a deal or more in this container. It needs either a
   cheaper exploiter for search agents or a paid reading. That is a separate decision.

Kevin's two open decisions from the diagnosis stay his: whether to keep limps from seats other
than the small blind, and whether to pay for a breakdown of L4096 and R+ by line at full scale.
L2 is a third choice between those two: limps kept from three seats only, at about S's tree size.

## 1. What was run

**Arms** (`PREREG.md`, section 3). Every arm uses the diagnosis's recipe: `six-lean`, 6 players,
100bb, k10, index layout, no pruning, linear averaging [437,500, 17,500,000], regret floor
−3,100,000, compact scale 100, 4 threads.

- **S, M, E**: the diagnosis's files, reused (two trainings each, 64M).
- **F, L2, L1**: trained here with `train.py`, two each, to 32M and then 64M. The specs are in
  `specs/`, and the training seeds are 1,316,061 to 1,316,066. Only the 64M files were read. For
  these three, the small blind's complete counts as a limp (`Limp::Limited`):
  - **F**: `first_in`;
  - **L2**: `limited:co+btn+sb:2`;
  - **L1**: `limited:co+btn+sb:1`.
- **M_nl**: M's 64M file with its own limps removed at play time. At the tables this is
  `limp_tables.py --no-own-limp`. For LBR6 it is the new `no-own-limp:` opponent
  (`engine/crates/lbr6/src/no_own_limp.rs`, unit-tested).
- **Ms**: M_1's file with depth-limited search on every postflop decision. It uses S_fix's name
  from `../../multiway_fix/` and M_1's own leaf tables (seed 1,316,077, 775 MB).

**Readings:**

- **Tables (4.1)**: `limp_tables.py` unchanged. Each arm plays S of the same seed at the seven
  tuning tables, 12,006 hands a table on seeds 1,316,067 + i, replayed 6 times.
- **LBR6-fcpa6 (4.2)**: 100,000 deals on 1,316,047, the exploiter's preflop S of the same seed,
  by line. These are the same deals as the diagnosis's rows.
- **LBR6-wide-T**: against M_nl_1 (4.3) and, added after L2's fcpa6 figures, L2_1. 6,000 deals
  on 1,316,048, the same deals as the diagnosis's wide-T rows against S_1 and M_1.
- **Self-play (4.4)**: 50,000 deals on 1,316,049.
- **The search arm (4.5)**: LBR6-fcpa6 against Ms on the first N deals of 1,316,047, N from a
  10-deal pilot on 1,316,074; not run (section 6).

**The determinism check passed** (section 2). The rebuilt lbr6 read S_1 again on the
diagnosis's command. Its 100,000-deal rows and its 200-deal prefix equal the diagnosis's exactly
(`results/determinism.json`). So every new reading pairs deal by deal with the diagnosis's.

## 2. Strength at the tuning tables

T(Y) is Y minus S, bb/100, replayed 6 times (`results/tables/`):

| | Seed 1 | Seed 2 | Pooled | z |
| --- | ---: | ---: | ---: | ---: |
| T(M) | +0.18 ± 1.82 | −0.19 ± 1.78 | −0.00 ± 1.28 | −0.00 |
| T(E) | +1.84 ± 1.81 | +1.69 ± 1.76 | +1.76 ± 1.26 | +1.40 |
| T(F) | −2.53 ± 1.77 | +1.88 ± 1.78 | −0.32 ± 1.25 | −0.26 |
| T(L2) | −1.61 ± 1.71 | −1.00 ± 1.72 | −1.30 ± 1.21 | −1.08 |
| T(L1) | −1.67 ± 1.73 | +0.89 ± 1.69 | −0.39 ± 1.21 | −0.32 |
| T(M_nl) | −2.38 ± 1.79 | −2.83 ± 1.74 | −2.61 ± 1.25 | −2.09 |

T(Y) − T(M) is taken deck by deck from the two comparisons (the same decks, the same S):

| | Seed 1 | Seed 2 | Pooled | z |
| --- | ---: | ---: | ---: | ---: |
| E | +1.66 ± 1.91 | +1.88 ± 1.93 | +1.77 ± 1.36 | +1.30 |
| F | −2.71 ± 1.95 | +2.07 ± 1.96 | −0.32 ± 1.38 | −0.23 |
| L2 | −1.79 ± 1.93 | −0.81 ± 1.93 | −1.30 ± 1.37 | −0.95 |
| L1 | −1.85 ± 1.98 | +1.08 ± 1.95 | −0.39 ± 1.39 | −0.28 |
| M_nl | −2.56 ± 0.82 | −2.64 ± 0.91 | −2.60 ± 0.61 | −4.24 |

By table, seed 1 / seed 2:

| | mixed | stations | nits | tags | lags | maniacs | fish247 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M | +1.1 / +10.7 | +5.7 / +2.1 | +3.7 / −0.2 | −0.8 / −2.7 | +6.3 / −10.1 | −10.0 / −4.7 | −4.8 / +3.7 |
| E | +6.9 / +11.8 | −0.8 / −6.3 | +5.4 / +2.1 | +2.4 / −0.3 | +0.3 / −0.7 | +2.9 / −0.0 | −4.2 / +5.3 |
| F | −0.1 / +8.0 | −10.2 / +2.3 | +0.6 / +4.3 | +2.6 / +0.9 | +0.0 / +1.1 | −5.8 / −0.4 | −4.8 / −3.0 |
| L2 | −4.6 / +8.1 | −3.2 / −10.9 | +1.6 / +1.9 | +1.2 / −1.7 | +0.4 / +0.5 | −3.0 / −4.8 | −3.7 / +0.0 |
| L1 | +0.0 / +4.2 | −6.2 / −3.7 | +1.1 / +0.7 | +1.1 / −1.5 | −1.5 / −1.2 | −0.9 / +4.1 | −5.3 / +3.6 |
| M_nl | −1.6 / +5.5 | −2.8 / −0.9 | +0.1 / −3.7 | −2.4 / −4.4 | +0.9 / −14.8 | −10.4 / −8.7 | −0.4 / +7.2 |

In 24.6% of hands a bot limped before the agent's first action (class A). There, every arm is
within 1.6 of S. The agents' own limps, as `limp_tables.py` counts them: a call of the big blind
before any raise, from a seat other than the blinds. S's are calls of a bot's limp, which it reads
as the smallest open. The other arm's are counted in the hands it played differently from S.

| | S | M | E | F | L2 | L1 | M_nl |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seed 1 | 599 | 4,898 | 4,822 | 6,373 | 2,048 | 2,750 | 0 |
| Seed 2 | 601 | 5,043 | 4,977 | 6,200 | 2,100 | 2,945 | 0 |

**Why M_nl loses** (a likely reason, not tested). M_nl takes M's limps away and spreads their
weight over folding and raising in proportion. M's other actions were trained on the assumption
that it limps those hands, so the result is a strategy that is neither M nor S.

## 3. Exploitability: LBR6-fcpa6 by line

De(Y) is LBR6 against Y minus against S. The figures are in bb/100 over all hands, paired by
deal, with all-in equity, pooled over two seeds (`results/analysis.txt` has every cell, per
seed):

| | Total | 3+ at the flop | `limped` & 3+ | LBR6 in the BB |
| --- | ---: | ---: | ---: | ---: |
| M | +7.51 ± 1.00 | +7.25 ± 0.58 | +7.09 ± 0.29 | +4.90 ± 0.56 |
| E | +6.75 ± 1.00 | +7.43 ± 0.57 | +7.73 ± 0.29 | +6.14 ± 0.56 |
| F | +59.67 ± 1.38 | +60.96 ± 1.12 | +61.86 ± 1.02 | +1.65 ± 0.55 |
| L2 | +3.52 ± 0.97 | +3.23 ± 0.53 | +3.27 ± 0.19 | +2.61 ± 0.52 |
| L1 | +23.49 ± 1.13 | +24.17 ± 0.80 | +24.96 ± 0.65 | +0.50 ± 0.51 |
| M_nl | +3.27 ± 0.96 | +2.35 ± 0.52 | +0.00 | −0.60 ± 0.50 |

D3(Y), the 3+ column minus M's, paired by deal: F +53.72 ± 1.14, L2 −4.02 ± 0.59 (z −6.8), L1
+16.93 ± 0.85, M_nl −4.89 ± 0.41 (z −12.1).

**The pre-registered readings** (section 5), as written:

- **R1**: M beats S: **no**. E beats S: **no**.
- **F**: removes the excess no; keeps M's strength yes; beats S no; **does not answer the
  question**.
- **L2**: removes the excess **yes** (X3 is 0.45 times M's; D3 z −6.8); keeps M's strength
  **yes** (z −0.95); beats S no, which R2 does not need, since M does not beat S. **Answers the
  question at lab scale.**
- **L1**: removes the excess no; keeps M's strength yes; beats S no; **does not answer the
  question**.
- **M_nl**: removes the excess yes, by construction; keeps M's strength **no** (z −4.24); **does
  not answer the question**.

## 4. Why F and L1 fail (added after F_1's figure, not pre-registered)

LBR6-fcpa6's gain in `limped` pots with three or more at the flop, split by LBR6's seat. The
contribution is in bb/100 over all hands; the bb a hand is over those hands only:

| | LBR6 in | Hands | Contribution | bb a hand |
| --- | --- | ---: | ---: | ---: |
| M_1 | BB | 12,037 | +3.62 | +1.8 |
| M_1 | BTN | 10,577 | +1.30 | +0.7 |
| F_1 | BTN | 3,242 | +22.82 | +42.2 |
| F_1 | SB | 3,046 | +20.94 | +41.2 |
| F_1 | CO | 1,621 | +12.66 | +46.9 |
| F_1 | HJ | 649 | +5.35 | +49.4 |
| L1_1 | SB | 2,010 | +14.41 | +43.0 |
| L1_1 | BTN | 1,436 | +10.49 | +43.8 |
| L2_1 | BB | 5,514 | +2.13 | +2.3 |
| L2_1 | SB | 2,096 | +0.88 | +2.5 |

Seed 2 repeats every row within 5 bb a hand (`results/analysis.txt`).

- **What it means.** F's limped pots with three players at the flop arise only when LBR6 has
  called behind F's limp. LBR6's preflop is S's, which has no limps outside the small blind and
  reads a limp as the smallest open. So its "call" of that open is an over-limp.
- **F's side.** After one limp F's tree has no second limp. F reads the over-limp as the raise
  above the limp and plays the hand from there. It then misjudges the pot and LBR6's range, and
  LBR6 wins about 40 to 54 bb in each such hand.
- **L1** fails the same way with LBR6 in the button or the small blind, the seats left to act
  behind its cutoff or button limp.
- **Why L2 escapes.** L2 has room for a second limper, so LBR6's over-limp is on its tree. Its
  remaining excess sits in the big blind, like M's, at 2 bb a hand.
- **The tables do not show this.** F's and L1's figures there are within noise of S's. How
  often the bots over-limp behind the agent's limp is not counted here. LBR6 over-limps every
  time its preflop says call, so it finds the misread reliably.

## 5. Self-play counts (4.4)

50,000 deals, every seat the same file, in percent (`results/selfplay.txt`):

| | `limped` hands | 3+ flops / hands | First-in limp: UTG, HJ, CO, BTN, SB |
| --- | ---: | ---: | --- |
| S | 0.0 | 3.8 | 0, 0, 0, 0, 37 |
| M | 26.9 | 16.1 | 11, 14, 17, 15, 38 |
| E | 27.0 | 16.1 | 11, 15, 17, 15, 37 |
| F | 30.5 | 3.6 | 14, 20, 24, 24, 39 |
| L2 | 12.2 | 9.5 | 0, 0, 17, 16, 37 |
| L1 | 16.2 | 3.9 | 0, 0, 24, 25, 37 |

These are the means of the two seeds; each seed is within two points of them.

- L2 cuts the hands that reach a flop with three or more players from 16% (M) to 9.5%.
- F and L1 limp more often than M from the seats they allow; on their trees nobody may limp
  behind them.

## 6. The search arm (4.5)

**Not run, by the pre-registered rule.** N had to be at least 200 deals within six hours, and
the pilot showed at most 30 fit.

- **M_1's leaf tables were built.** Seed 1,316,077, 20,000 deals, 775 MB, 2,680 s beside the
  training (`results/search/leaf.json`).
- **The first pilot** started at 22:23 UTC on 18 Dec, with the training done. It ran on one core:
  `search lbr6` gives each thread 32 deals in a row, so 10 deals fall to a single thread. It was
  still running, unfinished, when the container restarted at about 23:41 UTC (no end is logged
  in `results/steps.jsonl`).
- **The second pilot** ran on the four cores, as section 4.5 says, with `--block 3`. It started
  at 23:43 UTC and was stopped unfinished after 7,168 s (`results/search/pilot.json`).
  - Two workers finished their deals in 37 and 81 seconds of CPU.
  - The other two were each still inside one hand after 7,141 seconds.
  - Their stacks (gdb) show where the time goes. LBR6 asks the searching opponent for its
    action probabilities over its range (`action_prob_for_range`). Each such query runs the
    multiway search (`search::multi`, `cfr::batched::Walk`) with S_fix's iteration counts, and its
    rollouts read M's table.
- **The arithmetic.** At 716.8 seconds a deal or more, six hours hold at most 30 deals, under 200.
  So `results/search/run.json` records the arm as not run.
- **This cost was foreseen** in the multiway fix's `DESIGN.md`, section 4, and the
  pre-registration missed it. With `mfocus=on`, a multiway solve is focused on the searcher's own
  hand. A range question therefore asks each hand's own solve: about 1,000 solves for each
  searched multiway decision LBR6 asks about. That design note says the cost goes to the manager
  and Kevin before LBR6 is run on S_fix. Here five seats search, and M sees three or more players
  at the flop four times as often as S.
- **What would make it feasible** (not built, not pre-registered):
  - a solve focused on the whole range, which the fix avoids on purpose (`DESIGN.md`, 2.1);
  - or an exploiter that asks a search agent about the hand it holds only.
  Either changes what is measured, so it needs its own validation first.

Two changes were made to `search.py` after the first pilot, neither touching anything read:

- the pilot's `--block 3`;
- the run in shards of 500 deals with `--first-deal`, so a restart loses one shard. The shards
  were never used.

## 7. Limits

- **Lab scale.** These are k10 trees at 64M; the full-scale runs are k200 at 4,096M. The lab does
  not reproduce M's full-scale strength, so it cannot say whether L2 keeps it.
- **Power.** The tables' SE is about 1.2 bb/100 an arm pooled, and 1.4 for a difference from M.
  "Keeps M's strength" fails only on an observed loss of more than about 2.7 bb/100, so it cannot
  see a smaller one.
- **One exploiter preflop.** fcpa6's preflop is S's, as in the diagnosis. wide-T, which limps
  everywhere, was read on seed 1 only and has an SE of about 4 in the 3+ cell.
- **Equal iterations, not equal compute.** Sizes are beside every figure.

## Files

- `PREREG.md`: the pre-registration, committed before any run.
- `train.py`, `specs/`: the six trainings.
- `readings.py`: tables, fcpa6, wide-T and self-play; `results/steps.jsonl` logs every step.
- `search.py`: M_1's leaf tables, the pilot and the search arm.
- `analyze.py`: every figure and the rules, as `results/analysis.txt` and `results/analysis.json`.
- `selfplay.py`: the self-play counts, as `results/selfplay.txt` and `results/selfplay.json`.
- `results/`: the reports. The per-hand rows (several GB) stay in the container's scratch space
  and are not in the repository.

**Timings.**

- Training: 15.0 hours wall for the six runs, sharing four cores with the readings; peak
  3.9 GB (F at 64M).
- Readings: tables 4.1 hours, fcpa6 1.1 hours, wide-T 0.9 hours, M_1's leaf tables 0.7 hours,
  self-play under a minute. The two search pilots ran about 3 hours 15 minutes in all, with
  nothing else running, and neither finished.

**Spend**: $0. Nothing is added to the project's spend.
