# Limp review, items 4 and 6: the LBR6 audit and statistical power (no spend)

Pre-registration: [PREREG.md](PREREG.md) (committed before any reading). Seeds 1,316,201 to
1,316,240 (`docs/research/seeds.json`, `s1b-limp-review-lbr6-power`). Everything ran in this
lane's own container at $0. No gate, rule, B0 or LBR6 gate is changed; the sensitivity readings
are diagnostics only.

## In plain words

The question: our limping blueprints (M, which limps from every seat, and L2, which limps from
three) lose more chips than the no-limp blueprint S to the LBR6-fcpa6 exploiter. Is that because
they really are easier to beat, or because of how LBR6 measures them?

**The answer is both, and the two parts point in opposite directions.**

1. The limping files really do have a hole. When several players limp and see a flop together,
   they play badly, and an exploiter wins chips there. This is not a measuring mistake: the chips
   LBR6 wins are real (it plays real hands to the end), its own errors look the same against S as
   against M, and the hole is even bigger (+11.5 instead of +5.8 bb/100 for M) when the exploiter
   copies the target's own preflop. One M among four S players adds as much as five M players do.
2. But the limping files are not easier to beat overall. LBR6-fcpa6 plays the incumbent's own
   preflop, so it can never punish S before the flop. Exploiters that choose their own preflop
   moves (wide-T, and the learned ABR6) find S's preflop much easier to beat, and overall they find
   M as hard to beat as S or harder: wide-T wins 29.9 bb/100 less against M than against S, ABR6
   10.3 less. For L2 the exploiters disagree and nothing is settled.

So the fcpa6 excess measures a real local weakness, but read as "more exploitable overall" it is an
artefact of fcpa6's blind spot for the incumbent's preflop.

On item 6: the external review's arithmetic is right (four out of four claims), but the gate's
deal counts are small. A candidate exactly as robust as the incumbent fails at least one of the
two exploiter conditions about half the time (0.49) at today's 20,000 and 6,000 deals. Reading
100,000 fcpa6 deals, 22,000 wide-T deals and 150,000 strength hands a table raises the whole
gate's pass chance for a genuinely better file (+2 bb/100, no robustness loss) from about 0.4 to
about 0.8, for about $1 of computing a gate, a tenth of one training. No threshold changes.

## Item 6: statistical power of the gate's conditions

`power.py` (output `results/power.txt`, `results/power.json`) computes every figure here from the
per-deal variances the repository has measured: Route L's and A0's full-scale readings, the lab
readings of the diagnosis and the remedies, the crossover's three trainings an arm, and this
lane's own lab readings once they are in (`--lab results/lab_sd.json`).

### The variance inputs

| condition | SD a deal, planning (Route L) | other measurements |
| --- | --- | --- |
| fcpa6 excess (paired, candidate minus incumbent) | 478 | A0 4,096M 402, A0 2,048M 354, lab 447; this lane's lab 453 (M - S) and 435 (L2 - S) |
| wide-T excess (paired) | 669 | A0 510 and 450, lab 735 and 672; this lane's lab 723 and 693 |
| strength (per square root of hands a table) | 156 (x4, L4096 minus Mark 3's 4,096M) | 174 (d), 147 (d4), 157 (d4'), 125 (d2) |

Training-seed spread (tau), the part of a result that changes with the training seed and that no
number of evaluation deals removes:

- fcpa6 excess: three replicates each (M minus S 7.41, 7.61 and this lane's 5.77; L2 minus S
  4.16, 2.89 and 4.89; each about ± 1.4) agree within their evaluation noise, so the point
  estimate of tau is 0. The planning value is the largest 80% upper bound (1.63 for a pair of
  trainings) over the square root of 2, 1.16, because the gate compares a fresh candidate with a
  fixed incumbent file: only the candidate's training varies. (Before this lane's replicate the
  bound was 3.56.)
- wide-T: 5.04 bb/100, the crossover's within-arm SD over four rungs and three arms; strength:
  0.66. Both are upper bounds: the crossover's runs share decks, so part of that spread is
  evaluation noise.

tau matters for one question only: the chance that a fresh training of a configuration passes.
A gate judges a fixed file, and for that file tau is not noise. The tables give both (tau 0 / tau
planning).

### The external review's claims

| claim | this lane's figure | verdict |
| --- | --- | --- |
| C1: 43% pass chance at a true +4 with 20,000 fcpa6 deals | 0.427 with Route L's SD; 0.561 with A0's; 0.431 with tau | **correct** |
| C2: fcpa6 needs about 50,000 deals (80% at +4) | 49,817 with Route L's SD; 35,171 with A0's; about 55,000 with the planning tau | **correct** on its assumption (no training spread, which the replicates support) |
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
  exploiter condition with chance 0.49 at today's deals (fcpa6 0.17, wide-T 0.38, with tau). At
  50,000 / 36,000 deals, 0.025.
- The whole gate for one fresh training at +2 bb/100 of strength and no robustness loss: 0.37 to
  0.47 at today's 20,000 / 6,000 / 120,000 (the range is the correlation between conditions, -1
  to +1); 0.77 to 0.79 at 50,000 / 36,000 / 120,000.
- Several candidates: if each is exactly at Te, at least one of 3 passes fcpa6 with chance 0.09
  and wide-T 0.13. The best of 3 equal candidates picked by
  strength reads 0.85 SE high on its screen; the repeat on fresh decks is not biased by the pick,
  which is why the repeat matters.

### Sequential strength reads (rule 1)

Four equal looks, the largest N 1.02 times the fixed N, bars 5.35, 3.70, 2.96, 2.53, for the
strength condition only (exploiter and no-loss conditions are read once). At 120,000 hands a table
and +2: pass chance 0.797 against 0.794 fixed, expected hands 0.68 of the fixed design's largest
against 0.93; at +4.6, 0.40 against 1.00. The non-binding futility stop changes nothing at +2
and saves a further 0.13 of the hands at 0. It saves money on the cheapest part of the gate.

### Cost

Measured CPU seconds (this lane's readings, 4 threads; strength from the remedies' table
readings): fcpa6 0.0083 a deal, wide-T 0.41 a deal, strength 0.060 a hand a table. A0's whole
reading took 19.2 core-hours on 64 vCPUs (about $0.47); at these rates it would have taken 23.0,
so the full-scale rates are about the lab's. At $1.579 an hour for 64 vCPUs:

- today's design (20,000 / 6,000 / 120,000), both files read on each exploiter: about $0.72;
- one more point of whole-gate power at the cheapest design costs $0.11 through fcpa6, $0.06
  through wide-T, $0.03 through strength;
- for scale, Route L's training to 4,096M cost $10.57. Reading every condition at 100,000 /
  50,000 / 200,000 costs about 14% of that.

### Recommended evaluation design (no threshold changed)

The pre-registered rule: the cheapest design whose whole-gate pass chance is at least 0.80 for a
candidate with no robustness loss and +2 bb/100 of strength, with the planning tau. The optimum is
flat, so a few designs are within cents of each other:

| design (fcpa6 deals / wide-T deals / strength hands a table, each read) | whole-gate pass chance | at fcpa6 +4, wide-T +10 | reading cost |
| --- | --- | --- | --- |
| today: 20,000 / 6,000 / 120,000 | 0.41 | 0.08 | $0.72 |
| the grid's cheapest: 90,000 / 34,000 / 130,000 | 0.80 | 0.51 | $0.94 |
| **the design lane's: 100,000 / 22,000 / 150,000** | **0.81** | 0.46 | **$0.99** |
| 100,000 / 36,000 / 150,000 | 0.84 | 0.56 | $1.07 |

The design lane (`claude/limp-review-design`, DESIGN_DRAFT.md) adopted 100,000 fcpa6 and 22,000
wide-T deals for the 4,096M readings from this lane's first output, with 150,000 strength hands.
With the final inputs (this lane's third replicate and measured costs) that design still meets
the 0.80 rule, so the two lanes agree; the cheapest point moved to 90,000 / 34,000 / 130,000, five
cents cheaper, which is not worth a change. The incumbent's exploiter readings can be reused when
the deals are the same (Route L reused A0's readings of R+), which halves the exploiter part.
Reading cost is a few percent of a training's: where a condition is limited by the training
spread rather than by deals (wide-T at a true +10 tops out near 0.98), more deals buy little.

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

Lab files S_a, M_a, L2_a (k10, 64M, sha256s in `results/train.jsonl`). bb/100, all-in equity,
SE over deals, every difference paired by deal. Full output: `results/analysis.txt`.

**R0, self-play.** Flops with three or more players: S_a 8.2%, M_a 23.0%, L2_a 16.9% (the earlier
files 8.1 to 8.3, 24.0 to 25.2, 17.1 to 17.2). The files reproduce the earlier ones.

**R1, the exploiter's preflop (fcpa6, 100,000 deals).** W, what LBR6 wins:

| LBR6's preflop | against S_a | against M_a | against L2_a |
| --- | --- | --- | --- |
| S_a's (e1, the gate's convention) | +33.16 ± 1.23 | +38.94 ± 1.24 | +38.05 ± 1.24 |
| M_a's | +35.39 ± 1.28 | **+44.61 ± 1.29** (e2) | +42.58 ± 1.30 |
| L2_a's | +34.01 ± 1.25 | +42.57 ± 1.25 | **+40.59 ± 1.25** (e2) |

**The excess over S by exploiter** (Delta = W(Y) - W(S)):

| exploiter | M_a total | M_a, flops of 3+ | L2_a total | L2_a, flops of 3+ |
| --- | --- | --- | --- | --- |
| e1: fcpa6, S's preflop (the gate's) | +5.77 ± 1.43 | +5.87 ± 0.82 | +4.89 ± 1.38 | +4.20 ± 0.76 |
| e2: fcpa6, the target's own preflop | +11.45 ± 1.54 | +12.06 ± 0.92 | +7.42 ± 1.48 | +7.14 ± 0.81 |
| fcpa-all: a local fcpa preflop (R2) | +3.90 ± 3.07 | +13.41 ± 1.29 | +7.61 ± 2.96 | +7.57 ± 1.25 |
| wide-T, 12,000 deals (R3) | **-29.86 ± 6.60** | +6.11 ± 2.98 | -6.86 ± 6.33 | +4.58 ± 2.82 |
| wide-T pooled with the earlier lab reading | -27.82 ± 5.42 | +6.64 ± 2.45 | -7.20 ± 5.11 | +4.58 ± 2.29 |
| ABR6 (R4, T3, wide-t grid, 2^25, 100,000 deals) | -10.33 ± 4.20 | | +7.85 ± 3.81 | |
| ABR6, second seed (reported) | -6.60 ± 4.17 | | +4.32 ± 3.81 | |

The excess under e1 sits in limped flops of three or more: +6.34 ± 0.40 for M_a (110% of the
total), +3.47 ± 0.29 for L2_a (71%). Under the local preflops the no-flop part turns hard against
S: fcpa-all -36.07 ± 0.62 (M_a) and -6.90 ± 0.59 (L2_a), wide-T -40.62 ± 1.66 and -12.05 ± 1.57.
That is S's preflop being exploited, which e1 cannot do.

**Rules (PREREG 4.2).**

- M_a: A holds (e1 3+ z +7.2, e2 +13.2, pooled wide-T +2.71); B refuted (wide-T z -4.52; ABR6
  -2.46, e1 +4.03, e2 +7.43, fcpa-all +1.27). **Verdict: both.**
- L2_a: A holds (e1 3+ z +5.5, e2 +8.8, pooled wide-T +2.0013: just over the 2.0 bar); B unresolved
  (e1 +3.55, e2 +5.02, fcpa-all +2.57, ABR6 +2.06, wide-T -1.08). **Verdict: both.**
- Proportions. The preflop-convention part C = e1 - e2: -5.67 ± 1.11 (M_a), -2.53 ± 1.01 (L2_a),
  so the gate's convention shows about half the multiway weakness the target's own preflop shows
  (C / Delta_e1 -0.98 and -0.52). The strongest exploiter by the pre-registered rule is ABR6 (it
  wins +421 bb/100 on average against these files; wide-T +288, fcpa-all +97, fcpa6 +37 to +40):
  Delta_ABR6 / Delta_e1 = -1.79 for M_a (the sign reverses) and +1.60 for L2_a.
- Ordering. LBR6-fcpa6 (e1) ranks M_a > L2_a > S_a (+38.9, +38.1, +33.2); ABR6 ranks L2_a > S_a
  > M_a (+429.9, +422.1, +411.7; the second seed +429.0, +424.6, +418.0), wide-T S_a > L2_a > M_a.
  The orderings do not match: only L2_a's gap over S_a has the same sign under fcpa6 and ABR6.

**R5, calibration (realized minus LBR6's estimate of the action it took, chips a decision, SE
clustered by deal).** The pattern is the same against every file. On the flop LBR6 realizes more
than it estimates (+45 to +80 chips; +160 to +205 with two or more opponents), because the estimate
assumes a checkdown and ignores LBR6's own later bets. On the river it realizes less (-34 to -52;
checks and calls -67 to -72), because opponents bet into its checks. Multiway limped pots against
M_a (+129 ± 14) look like multiway raised pots against S_a (+175 ± 27). Summed over a hand the
difference M_a - S_a is +7.8 ± 4.3 bb/100 (z 1.83), L2_a - S_a +4.3 ± 4.1: no sign that LBR6's
model errs in M's limped pots in a way it does not against S.

**R6, the population (fcpa6, S's preflop, one Y among four S_a).** The sum over the five places
of what one copy adds: M_a +7.82 ± 1.85 (e1 with five copies: +5.77 ± 1.43), L2_a +2.78 ± 1.71
(+4.89 ± 1.38). One limping file among non-limpers adds as much as five copies, so the excess does
not need a table of copies.

**Full scale, re-read (no new run).** Route L's readings reused A0's readings of R+ on the same
deals, so L4096 minus Mark 3's 4,096M is De(L) - De(M): fcpa6 +8.02 (SE between 0.54 and 6.22,
4.41 if independent), wide-T +1.57 (SE between 2.05 and 15.23, 10.87 if independent). The same
shape as the lab: a fcpa6 excess for the limping file, and no clear wide-T one.

### The audit's verdict

- **What is real.** The limping files leak chips in limped flops of three or more players. LBR6's
  winnings there are real chips, LBR6's model errs the same way against S, an exploiter that copies
  the target's own preflop finds twice as much, two local-preflop exploiters find it too (fcpa-all
  +13.4 and +7.6 in those flops, pooled wide-T +6.6 and +4.6), and one limper among non-limpers is
  enough. The independence, card-removal and checkdown approximations do not explain it.
- **What is an artefact.** Read as overall exploitability, the fcpa6 excess is one-sided: fcpa6
  plays the incumbent's own preflop, so the incumbent's preflop exploitability is all slack and
  never shows. The exploiters with their own preflop find S's preflop far weaker and M overall no
  more exploitable than S (wide-T -29.9 ± 6.6, ABR6 -10.3 ± 4.2). For L2 the exploiters disagree.
- **In what proportion.** For M_a, all of e1's +5.8 is the multiway limped weakness (110%), and the
  strongest exploiter reverses the overall sign (-1.79 times e1's excess). For L2_a, 71% is the
  multiway limped weakness and ABR6 agrees in sign (+1.60 times, z 2.06) while wide-T does not.
- **For the gate (no change made).** fcpa6 against R+'s preflop penalizes a candidate's postflop
  leaks in pots that a different preflop creates, and cannot credit a candidate whose preflop is
  harder to exploit than R+'s. wide-T and ABR6 see the other side. Reading e2 (the candidate's own
  preflop) beside the gate's fcpa6 as a diagnostic would show the full multiway leak; that is a
  suggestion for Kevin, not a change. The lab files are weak (ABR6 wins about 420 bb/100 against
  each), so these differences are a few percent of their exploitability.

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
- The weekly usage limit stopped this session from about 06:30 UTC on 20 Dec to 18:00 UTC on
  22 Dec. Every reading had finished by 06:25 (R6 at 05:25, the second ABR6 seed at 06:25), in this
  container, so nothing was lost or run again. The analysis was then run once.
- `power.py` first took the largest fcpa6 tau bound over every replicate set, including the
  two-replicate ones; section 5.1 names the three-replicate figures (with this lane's), so the
  final output uses those (1.63 for a pair, 1.16 for a candidate, against 3.56 and 2.52 before).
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
