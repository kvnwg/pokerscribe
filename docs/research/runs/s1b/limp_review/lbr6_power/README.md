# Limp review, items 4 and 6: the LBR6 audit and statistical power (no spend)

Pre-registration: [PREREG.md](PREREG.md) (committed before any reading). Seeds 1,316,201 to
1,316,240 (`docs/research/seeds.json`, `s1b-limp-review-lbr6-power`). Everything ran in this
lane's own container at $0. No gate, rule, B0 or LBR6 gate is changed; the sensitivity readings
are diagnostics only.

## In plain words

(Written last, once the readings are in.)

## Item 6: statistical power of the gate's conditions

`power.py` (output `results/power.txt`, `results/power.json`) computes every figure here from the
per-deal variances the repository has measured: Route L's and A0's full-scale readings, the lab
readings of the diagnosis and the remedies, the crossover's three trainings an arm, and this
lane's own lab readings once they are in (`--lab results/lab_sd.json`).

### The variance inputs

| condition | SD a deal, planning (Route L) | other measurements |
| --- | --- | --- |
| fcpa6 excess (paired, candidate minus incumbent) | 478 | A0 4,096M 402, A0 2,048M 354, lab 447 |
| wide-T excess (paired) | 669 | A0 510 and 450, lab 735 and 672 |
| strength (per square root of hands a table) | 156 (x4, L4096 minus Mark 3's 4,096M) | 174 (d), 147 (d4), 157 (d4'), 125 (d2) |

Training-seed spread (tau), the part of a result that changes with the training seed and that no
number of evaluation deals removes:

- fcpa6 excess: the lab replicates agree closely (M minus S 7.41 and 7.61; L2 minus S 4.16 and
  2.89, each about ± 1.4), so the point estimate of tau is 0. The planning value is the largest
  80% upper bound (3.56 for a pair of trainings) over the square root of 2, 2.52, because the gate
  compares a fresh candidate with a fixed incumbent file: only the candidate's training varies.
- wide-T: 5.04 bb/100, the crossover's within-arm SD over four rungs and three arms; strength:
  0.66. Both are upper bounds: the crossover's runs share decks, so part of that spread is
  evaluation noise.

tau matters for one question only: the chance that a fresh training of a configuration passes.
A gate judges a fixed file, and for that file tau is not noise. The tables give both (tau 0 / tau
planning).

### The external review's claims

| claim | this lane's figure | verdict |
| --- | --- | --- |
| C1: 43% pass chance at a true +4 with 20,000 fcpa6 deals | 0.427 with Route L's SD; 0.561 with A0's; 0.441 with tau | **correct** |
| C2: fcpa6 needs about 50,000 deals (80% at +4) | 49,817 with Route L's SD; 35,171 with A0's; about 75,000 with the planning tau | **correct** on its assumption (no training spread, which the replicates support); up to 75,000 if tau is at its upper bound |
| C3: wide-T needs about 36,000 deals at +10 and 55,000 at +12 | 35,156 and 54,931 with Route L's SD; 20,452 and 31,957 with A0's | **correct**; with the crossover's tau (an upper bound) 80% at +10 needs about 80,000 and +12 does not reach 80% by 80,000 |
| C4: strength needs about 110,000 hands a table, read twice, at +2 | 106,357 with d's SD (candidate minus R+); 85,449 with x4's, the direct candidate-versus-incumbent comparison the gate makes; 55,000 to 86,000 with A0's | **correct** on d's SD; with the gate's own comparison 85,000 suffice, so today's 120,000 already gives 0.95 at +2 (0.79 with the strength tau) |

So the arithmetic of all four holds. What the review left out: the training-seed spread (it
caps the pass chance of a fresh training however many deals are read), the gate as a whole (the
conditions multiply), the family-wise error over several candidates, and the cost, which is small.

### What today's gate can and cannot see

- ROADMAP 2.2 sizes Te at 3.6 SE or more for four exploiter conditions at a 20% family-wise
  false-fail rate. With Route L's measured SDs today's deals give Te / SE = 2.96 (fcpa6, 20,000
  deals) and 2.31 (wide-T, 6,000). Meeting 3.6 needs 29,612 and 14,512 deals. (With A0's smaller
  SDs, 3.52 and 3.03.) This is reported, not changed: the gate stays as written.
- A candidate exactly as robust as the incumbent (true excess 0 on both) fails at least one
  exploiter condition with chance 0.51 at today's deals (fcpa6 0.21, wide-T 0.38, with tau). At
  50,000 / 36,000 deals, 0.055.
- The whole gate for one fresh training at +2 bb/100 of strength and no robustness loss: 0.36 to
  0.48 at today's 20,000 / 6,000 / 120,000 (the range is the correlation between conditions, -1
  to +1); 0.74 to 0.78 at 50,000 / 36,000 / 120,000.
- Several candidates: if each is exactly at Te, at least one of 3 passes fcpa6 with chance 0.16
  and wide-T 0.13 (5 candidates: 0.26 and 0.21). The best of 3 equal candidates picked by
  strength reads 0.85 SE high on its screen; the repeat on fresh decks is not biased by the pick,
  which is why the repeat matters.

### Sequential strength reads (rule 1)

Four equal looks, the largest N 1.02 times the fixed N, bars 5.35, 3.70, 2.96, 2.53, for the
strength condition only (exploiter and no-loss conditions are read once). At 120,000 hands a table
and +2: pass chance 0.797 against 0.794 fixed, expected hands 0.68 of the fixed design's largest
against 0.93; at +4.6, 0.40 against 1.00. The non-binding futility stop changes nothing at +2
and saves a further 0.13 of the hands at 0. It saves money on the cheapest part of the gate.

### Cost

Measured core-seconds (the remedies' lab readings on this class of container, 4 cores):
fcpa6 0.018 a deal, wide-T 1.06 a deal, strength 0.060 a hand a table. A0's whole reading took
19.2 core-hours on 64 vCPUs (about $0.47); at the lab rates it would have taken 26.4, so the
full-scale rates are about the lab's. At $1.579 an hour for 64 vCPUs:

- today's design (20,000 / 6,000 / 120,000), both files read on each exploiter: about $0.78;
- one more point of whole-gate power at the recommended design costs $0.02 through fcpa6, $0.04
  through wide-T, $0.045 through strength;
- for scale, Route L's training to 4,096M cost $10.57. Reading every condition at 100,000 /
  50,000 / 200,000 costs about 18% of that.

### Recommended evaluation design (no threshold changed)

The pre-registered rule: the cheapest design whose whole-gate pass chance is at least 0.80 for a
candidate with no robustness loss and +2 bb/100 of strength, with the planning tau.

| condition | today | recommended |
| --- | --- | --- |
| LBR6-fcpa6 | 20,000 deals | 100,000 deals |
| LBR6-wide-T | 6,000 deals | 22,000 deals |
| strength, each of the two reads | 120,000 hands a table | 150,000 hands a table (sequential: expected about 0.7 of that) |
| whole-gate pass chance | 0.36 to 0.48 | 0.80 to 0.83 |
| reading cost | about $0.78 | about $1.20 |

The incumbent's exploiter readings can be reused when the deals are the same (Route L reused A0's
readings of R+), which halves the exploiter part. Reading cost is a few percent of a training's,
so where a condition is limited by the training spread rather than by deals, more deals buy
little, and more trainings (or a check of the training spread) buy more. (Final figures after this
lane's readings are added with `--lab`.)

## Item 4: the LBR6 audit

### What LBR6 is, and the one thing that cannot be an artefact

LBR6 (`engine/crates/lbr6/src/player.rs`, lines 1 to 28) keeps a range for each opponent, updated
by Bayes' rule from that opponent's own actions; for each option it lets each player still to act
fold with its range-averaged fold probability or else call (a raise counts as a call); a branch
ends when the round would close, when the next player may check (then the hand is assumed checked
down), or when everyone folds; the leaf is LBR6's expected share of the pots against the ranges
still in, less what it added. It picks the best option if above 0, else folds or checks.

The arena scores what LBR6 actually wins, on the real cards (`engine/crates/arena/src/runner.rs`:
every hand is played, then scored). LBR6 is a legal strategy, so its realized winnings against Y
are a valid lower bound on the best response's: BR(Y) >= LBR6(Y). Every approximation below only
changes LBR6's choices, never the scoring, so none of them can make LBR6 report more than Y really
gives up. They can only make the bound looser.

The excess is a different matter. LBR6(Y) - LBR6(S) = [BR(Y) - BR(S)] - [slack(Y) - slack(S)],
with slack = BR - LBR6 >= 0. A difference of two lower bounds is not a lower bound on the
difference: the excess overstates the true gap exactly when LBR6 is a looser bound against S than
against Y. The audit asks where the slack differs.

### Point by point (static reading of the code)

1. **Independent ranges.** Each range is updated by its own player's actions only (player.rs
   lines 3 to 7, 25 to 28). In a pot of three or more, the opponents' answers to a bet and their
   hands at a showdown are treated as independent. What this misses multiway: correlation between
   opponents (if one limper's range is capped, the others' are not adjusted), so LBR6 misjudges
   the chance that at least one of several players continues. It touches choices only.
2. **Card removal between opponents** is ignored (the ranges drop LBR6's and the board's cards,
   not each other's). Measured in `docs/research/runs/s0/lbr6.md` (line 78): LBR6 expects 1 to
   4.5% more than it gets against always-call, growing with the players. A choice-side bias that
   is largest in multiway pots, so if anything it makes LBR6 a looser bound against the file with
   more multiway pots (M, L2): it pushes the excess down, not up.
3. **One-step lookahead and the checkdown.** Branches end at the round's close or when the next
   player may check, and the rest of the hand is valued as a checkdown (player.rs lines 15 to 17,
   `walk` lines 388 to 395). A raise counts as a call (line 12). These bias the option values;
   which way, and whether differently against S and Y, is measured by R5's calibration rows.
4. **fcpa6's preflop is the incumbent's own strategy.** With `--play`, LBR6 plays preflop with
   that file (`config.rs`, `StreetPolicy::Play`; the gate sets `"play": "R"` in Route L's config,
   the diagnosis used S). Against S it therefore plays S's own preflop: it cannot exploit S before
   the flop at all, so S's preflop weaknesses are all slack. Against Y it plays S's preflop into
   Y's limps, which S's file reads as the smallest open where the tree has no limp
   (`engine/crates/blueprint/src/table_play.rs` lines 11 to 12, 628), and a big blind's abstract
   fold where folding is illegal becomes a check (line 862). This is the largest asymmetry in
   slack the code allows: slack(S) holds all of S's preflop exploitability, which wide-T shows is
   large. R1 measures it directly (e1 against e2, and the off-diagonal cells).
5. **The population is five copies of the target.** Multiway limped pots need several limpers, so
   five copies of a limping file make them far more common than a mixed table would. R6 measures
   the excess one copy adds among four S.
6. **Other exploiter preflop policies.** e2 (the target's own preflop), fcpa-all (a local preflop
   on the fcpa menu), wide-T (a local preflop with limps and opens) and ABR6 (a learned
   exploiter) each read the same files (R1 to R4).
7. **Realized, estimated and candidate-specific losses.** R5 compares, decision by decision,
   LBR6's estimate of the action it took with what that action realized, by street, opponents in
   and line; the by-line figures say where each file loses.

### The readings

(Filled in from `results/analysis.txt` once the readings are in.)

## Decisions made during the run, each before the figures it touches were read

- The fcpa-all pilot (R2) projects the start-up (a one-deal run) plus the pilot's time a deal
  beyond it; counting the start-up 500 times would have cut the reading below 100,000 deals. Fixed
  in the dry run on the pilot seeds, before any reading. It projected 1.45 hours a file; all three
  ran at 100,000 deals (1.07 to 1.11 hours each).
- ABR6 is evaluated at its last checkpoint (`policy-16.json` at the registered length, as
  planned).
- R0 to R4 ended at 04:57 UTC on 20 Dec, 10 hours after the first training's start, so the
  optional parts ran: R6, and a second ABR6 training per file (1,316,210 to 1,316,212, evaluated
  on the same 100,000 deals). Rule B uses the first seed's ABR6 figure, as R4 defines it; the
  second is reported beside it as a replicate. Fixed before any ABR6 figure was read.
- The second S training (1,316,204) was not run: the pre-registration names no reading for it.
- R1 and R5 were looked at once after R1 finished (01:15 UTC), before R2 to R4 ended. Nothing in
  the later readings or the rules depended on them.

## Files

- `PREREG.md`: the pre-registration. `specs/`, `train.py`: the three lab files (k10, 64M).
- `readings.py`: R0 to R6 (and a dry-run mode on the pilot seeds). `analyze.py`: section 4's
  figures and rules. `power.py`: item 6.
- `results/`: training log with each strategy's sha256, step log with wall and CPU seconds, each
  reading's report, the analysis and the power output. The per-hand, per-deal and per-decision
  rows stay outside the repository.
- `engine/crates/lbr6`: `--decision-rows FILE` (off by default, tested to change no figure).
