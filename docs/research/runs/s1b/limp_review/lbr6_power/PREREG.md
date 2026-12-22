# Limp review, items 4 and 6: the LBR6 audit and statistical power (pre-registration, 19 Dec 2026)

Lane `claude/limp-review-lbr6-power` of the S1b limp review Kevin asked for on 19 Dec 2026. Written,
committed and pushed before any training or reading below. $0: everything runs in this cloud
session's container (4 cores, 15 GB). No cloud spend, no paid run, no gate, rule, B0 or LBR6 gate
changed. Sensitivity readings are diagnostics only. Pilots are never read.

## 1. Questions

**Item 4 (the audit).** Is M's and L2's excess over S on LBR6-fcpa6 a real exploitability gap, an
artefact of how LBR6 measures limped multiway pots, or both, and in what proportion?

- M: every seat may limp, merged (Route L's rule). L2: CO, BTN and SB may limp, at most two
  limpers. S: the small blind only (R+'s and Mark 3's rule).
- A difference of two lower bounds is not a lower bound on the difference. The excess
  LBR6(Y) - LBR6(S) equals [BR(Y) - BR(S)] - [slack(Y) - slack(S)], with slack = BR - LBR6. So
  the excess overstates the true gap exactly when LBR6 is a looser bound against S than against Y.
  This audit looks for such differences in slack.

**Item 6 (power).** What is the chance that the S1b gate passes a candidate, condition by
condition and as a whole, over a range of true effects, with the repo's real variances? Which of
the external review's four numbers hold? What is the cheapest design that keeps every threshold?

## 2. Seeds (allocation `s1b-limp-review-lbr6-power`, 1,316,201 to 1,316,240)

| Seed | Use |
| --- | --- |
| 1,316,201 | training S_a (`six-lean`, small blind only) |
| 1,316,202 | training M_a (`limp: merged`) |
| 1,316,203 | training L2_a (`limp: limited:co+btn+sb:2`) |
| 1,316,204 | held (a second S training, only if section 7 allows) |
| 1,316,205 | LBR6 fcpa6-family deals: every fcpa6, fcpa-all and mixed-population reading, the same 100,000 deals for every file, so all of them pair by deal |
| 1,316,206 | LBR6-wide-T deals, 12,000 |
| 1,316,207 to 1,316,209 | ABR6 training against S_a, M_a, L2_a (first seed each) |
| 1,316,210 to 1,316,212 | ABR6 training, second seed each (only if section 7 allows) |
| 1,316,213 | ABR6 evaluation deals, 100,000, the same for every policy |
| 1,316,214 | held |
| 1,316,215 | self-play counts (`examples/preflop_lines.rs`), 50,000 deals |
| 1,316,216 | the power Monte Carlo (numpy) |
| 1,316,217 to 1,316,229 | held for reruns |
| 1,316,230 to 1,316,240 | pilots, dry runs and tests: timed, deleted, never read |

## 3. The lab files

`docs/research/runs/s1b/blueprint2/limp_remedies/train.py`'s recipe, copied here as `train.py`
with this lane's runs: `six-lean`, 6 players, 100bb, k10 (built here; it must give the diagnosis's
hashes, flop 222620ba..., turn 3e4caf69..., river db7e6243...), index layout, no pruning, linear
averaging [437,500, 17,500,000], regret floor -3,100,000, compact scale 100, 4 threads, to 32M then
64M. Only the 64M files are read. Each file's strategy_sha256 goes in `results/train.jsonl`. These
are new replicates of the diagnosis's and the remedies' S, M and L2 (training seeds of their own).

## 4. Item 4: the readings

All on S_a, M_a and L2_a at 64M, 4 threads, all-in equity as the main figure with A6 beside it,
`--by-line on` with line rows and deal rows. Y stands for M_a or L2_a.

**R0. Self-play.** `preflop_lines` on each file, 50,000 deals (1,316,215): limp rates by seat, the
share of flops with three or more players. Checks that the files reproduce the earlier ones.

**R1. The exploiter's preflop, a 3 x 3 matrix.** LBR6-fcpa6 with `--play P` for P in {S_a, M_a,
L2_a}, against each of the three files: 9 readings, 100,000 deals each (1,316,205).

- e1 = fcpa6 with P = S_a: the diagnosis's and the gate's convention. Reproduction.
- e2 = fcpa6 with P = the target's own file ("own preflop"): against S the same as e1.
- The off-diagonal cells: what a limping preflop (M_a's, L2_a's) wins against S, and so on.

**R2. A local preflop.** LBR6 `fcpa-all` (fold, call, pot, all in on every street, preflop
included) against the three files on the same 100,000 deals. A pilot of 200 deals on 1,316,230
times it first. If the pilot projects more than 1.5 hours a file, the reading uses the largest
multiple of 10,000 deals that fits 1.5 hours a file (at least 20,000, the first deals of
1,316,205's run, so it still pairs); below 20,000 it is not run and the report says so.

**R3. LBR6-wide-T** against the three files, 12,000 deals (1,316,206). The diagnosis's seed-1
wide-T rows (M - S) and the remedies' (L2 - S) are pooled with these by inverse variance as a
secondary figure, since they are independent trainings and deals.

**R4. ABR6** (`tools/abr6`, the fixed learner T3 of PR #295, grid `wide-t`, its registered length
2^25 learner decisions), one training against each file (1,316,207 to 1,316,209), then each
policy evaluated against its own target on the same 100,000 deals (1,316,213, `--pick sample`).
Time cap: 4 hours of wall time for all of R4 from the first ABR6 training's start. A run not done
by then is reported as not done. A second seed per file (1,316,210 to 1,316,212) only if section
7 allows. If the Python bindings or PyTorch can't be installed in this container, R4 is not run
and the report says so.

**R5. Calibration rows.** A new `lbr6 --decision-rows FILE` (off by default; with it off, the
report and deal rows are unchanged bit for bit, tested): one row per local decision with the
street, opponents in, the preflop line, LBR6's estimated value of the action it took, of check or
call, and the realized chips from that decision to the end of the hand (the final net plus what
LBR6 had committed at the decision). Turned on for R1's three e1 readings and three e2 readings
(it must not change their figures). The mean of realized minus estimated by arm, street,
opponents in and line, with the SE over deals, says where LBR6's one-step model (checkdown,
independent ranges, a raise counted as a call) is off, and whether it is off differently against
S and against Y. Reported only.

**R6. The population (only if section 7 allows).** fcpa6 with P = S_a against a table of four
S_a and one Y at place p (p = 1 to 5 clockwise from LBR6), 100,000 deals (1,316,205) each, for M_a
and L2_a: 10 readings. D_mix(Y) = the sum over p of [W(Y at p) - W(all S)] is the excess the five
single seats of Y add one at a time. Compared with e1's excess (all five seats Y): if D_mix is
much smaller, the excess comes from several copies of Y together (multiway limped pots need
several limpers), a property of the copies population. Reported only.

**Static audit.** The code (`engine/crates/lbr6`, its README, `docs/research/runs/s0/lbr6.md`,
`engine/crates/blueprint/src/table_play.rs`'s off-tree rules) is read for each point of the brief:
independent ranges and what they miss multiway, card removal, the one-step lookahead and the
checkdown, fcpa6's preflop, the copies population, other preflop policies, and whether realized
winnings, estimated values and the candidate's losses agree. Each finding cites the code.

**Existing full-scale figures, re-read (no new run).** Route L's readings reused A0's readings of
R+ (`route-l.json`: `fr` and `wr` reuse A0's on seeds 1,302,968 and 1,302,969, the same deals), so
L4096 minus Mark 3's 4,096M on an exploiter is De(L4096) - De(M4096) exactly. Its SE is not
recoverable without the deal rows; it is reported between the bounds |SE_L - SE_M| and SE_L +
SE_M, with the independent value sqrt(SE_L^2 + SE_M^2) as the central one.

### 4.1 Figures

W_e(Y) is exploiter e's winnings against Y (bb/100, all-in equity). Delta_e(Y) = W_e(Y) - W_e(S),
paired by deal, total and by line and players at the flop. Delta3_e(Y) is its part in flops of
three or more players. For e2, Delta_e2(Y) = W_{fcpa6, P=Y}(Y) - W_{fcpa6, P=S}(S).

- The preflop-convention part: C(Y) = Delta_e1(Y) - Delta_e2(Y) = W_{P=S}(Y) - W_{P=Y}(Y), paired
  by deal; its share C/Delta_e1.
- The strongest exploiter e*: of e1, e2, fcpa-all, wide-T and ABR6, the one with the highest mean
  W over the three files (fixed by this rule, whatever it picks).

### 4.2 Rules (for M_a and L2_a separately)

- **A, a local weakness in limped multiway pots, holds** if Delta3_e(Y) > 0 at z >= 2.5 for e1
  and e2, and Delta3 for wide-T is > 0 at z >= 2.0 in the pooled figure (R3's secondary).
- **B, more exploitable overall, holds** if Delta_e(Y) > 0 at z >= 2.5 for every exploiter run
  among e1, e2, fcpa-all, wide-T and ABR6. **B is refuted** if any of them has Delta_e(Y) < 0 at z
  <= -2.5. Otherwise B is **unresolved**.
- **Verdict:**
  - "real gap": A holds and B holds;
  - "artefact": A fails under e2 or wide-T and B is refuted;
  - "both": A holds and B is refuted or unresolved (a real local weakness, but not a larger
    overall exploitability by every exploiter);
  - anything else: "unresolved", with the figures.
- **Proportions:** the share of e1's excess that is the preflop convention, C/Delta_e1; the share
  in `limped` flops of three or more (as the diagnosis); and Delta_e*/Delta_e1.

## 5. Item 6: power

### 5.1 Inputs (from the repository; none estimated from this lane's own gate figures)

- **Evaluation SE per deal, paired:** fcpa6 De at 20,000 deals: Route L 3.38, A0 2.84 (4,096M)
  and 2.50 (2,048M). wide-T at 6,000: Route L 8.64, A0 6.59 and 5.81. Lab: the diagnosis's and
  remedies' fcpa6 (100,000 deals) and wide-T (6,000), this lane's R1 and R3. Each is turned into
  an SD per deal, SD = SE x sqrt(N).
- **Strength SE:** x4 0.45 at 120,000 hands a table; d 0.71, d4 0.60, d4' 0.64, d2 0.51 at
  60,000; the crossover's per-run figures.
- **Training-seed SD (tau):** the crossover's three runs an arm (strength and wide-T); the fcpa6
  excess over S in the diagnosis's two replicates, the remedies' two for L2, and this lane's one
  (three replicates of M - S and of L2 - S, each on its own deals). tau^2 = the between-replicate
  variance minus the mean evaluation variance, floored at 0, with its 80% upper bound beside it.

### 5.2 Methods

- **One exploiter condition**, Delta_hat + 1.96 SE < Te, with a fresh training: Delta_hat ~
  N(mu, SE^2 + tau^2), so P(pass) = Phi((Te - 1.96 SE - mu) / sqrt(SE^2 + tau^2)). Te 10 (fcpa6),
  20 (wide-T).
- **Strength**, z >= 2.5 on the primary and again on the repeat with fresh decks, the same file:
  both share the file's true effect. Fixed N, and rule 1's group-sequential design for strength
  only (four equal looks, Nmax 1.02 x N, bars from `tools/sequential.py`, with and without the
  futility stop), with power and expected N. Exploiter and no-loss conditions are read once.
- **The whole gate:** Monte Carlo (numpy, seed 1,316,216, 200,000 draws a scenario) of one file's
  training draw shared by its conditions and independent evaluation noise per condition. The
  correlation of the file's true effects across conditions is unknown: computed at 0 and at 1 as
  bounds, and at any value the crossover's three runs support.
- **Family-wise:** the chance an equally robust candidate (mu = 0) fails at least one exploiter
  condition; the chance at least one of m candidates with Delta = Te passes (m = 1 to 5); the
  winner's curse when the best of m is picked by strength.
- **Cost:** core-seconds a deal and a hand from the compute logs (A0: 2,460 shards in 18 minutes
  on 64 vCPUs; each lab reading's own wall time), at $1.579 an hour for a 64-vCPU Spot machine.
  Cost per point of power is the cost to raise one condition's pass chance by one percentage
  point at the planning scenario.

### 5.3 External claims checked

C1: 43% pass chance at a true +4 with 20,000 fcpa6 deals. C2: fcpa6 needs about 50,000 deals.
C3: wide-T needs about 36,000 deals at +10 and 55,000 at +12. C4: strength needs about 110,000
hands a table, twice, at +2. Each is marked **correct** (reproduced within 15% on its own
assumptions, and its conclusion holds with the repo's other measured variances), **incorrect**
(not reproduced, or its conclusion changes with the repo's variances) or **unsupported** (the
arithmetic holds but rests on an assumption the data don't support, such as no training-seed
variance), with the reason.

### 5.4 The recommendation rule

The planning scenario: a candidate exactly as robust as the incumbent on both exploiters (mu 0)
and +2 bb/100 stronger, with the measured tau. On a grid of deals per condition, the recommended
design is the cheapest whose whole-gate pass chance is at least 0.80 there, every threshold as it
is. If no N reaches 0.80 because of tau, the report says so and gives the limit as N grows.
Other scenarios (fcpa6 mu 0, 2, 4, 6; wide-T 0, 5, 10, 12; strength 1, 2, 3, 4.6) are tabulated.

## 6. What is reported

The README (plain English first, then the numbers): the external claims marked; the audit's
verdict with the sensitivity figures; the power tables; the recommended design with deals per
condition and expected cost. An entry in `docs/research/experiments.md`.

## 7. Order and the time budget

Training S_a, M_a, L2_a (about 5.5 hours), then R0, R1 with R5, R2, R3, R4, then R6. The optional
parts (R6, a second ABR6 seed, the second S training) run only if R0 to R4 are done within 20
hours of wall time from the first training's start; the report says which ran. A reading stopped
by a container restart resumes or restarts on its own seed and is recorded; nothing is read twice
to pick a result.
