# S1b's gate, amended for Kevin's conditions on P (3 Dec 2026)

Written by worker session S1b - 1 for Manager Fred, before any S1b data. It folds Kevin's
decision of 3 Dec 2026 on the S1a repair screen into S1b's gate design (ROADMAP sections 2.2,
2.9, 3 and 4.3). **Nothing is loosened.** Every gated condition keeps its rule; where a
condition of Kevin's adds work, the work is added here; the screen's results stand as read.
Points that need Kevin are collected in section 9, each raised once.

**Amended 4 Dec 2026: P is off S1b's default** (Kevin, after BR6 found Mark 3 purified credibly
more exploitable). C is the new blueprint + N, the anchor is R0-P (Mark 3 + N), and P's
leave-one-out and K5 to K7 aren't run. See `AMENDMENT_P_OFF.md`. The text below is kept as
approved.

**Amended 4 Dec 2026, 02:35 UTC: N with near-all-in** (the manager, on the salvage review's
misread fix). C and every agent built from now read with `never-all-in+near-all-in`, and C-N
leaves both rules out. R0 and R0-P keep N alone. See `AMENDMENT_NEAR_ALL_IN.md`.

**Status: Kevin approved, 3 Dec 2026** (put to him by the manager; his reply "yes"):

1. this amendment as written: P's keep, drop or refer rule, the per-table reporting, the
   investigation rule, the repeats on disjoint seeds, the 2.5 SE bar unchanged, leave-one-out
   before the gate;
2. question 32: anchor R0; Te 10 for LBR6 fcpa6; Te 20 for LBR6-wide-T and LBR6-wide-H; plus
   the equal-budget reading on S1b's stage file nearest 1,024M, reported only;
3. the added cost, put to him as about $9 to $25; corrected to about $11 to $26 (section 7)
   once BR6 on Mark 3's second seed and its boot were counted. Each paid run's cap still comes
   through the manager.

BR6 on Mark 3 (section 4, option 2; `br6_mark3/`, cap $4.80) was approved under Kevin's
small-run rule the same day. ROADMAP section 13, "Decided by Kevin, 3 Dec 2026", item 5.

## 0. Kevin's decision

Option A: N (`never_all_in`) plus P (purification) go into S1b's combination; L stays out.
"Prioritize strategic robustness over marginal gains against our existing practice opponents."
His conditions:

1. Evaluate P independently through ablation.
2. Measure performance against each opponent type separately, not just the aggregate.
3. Test against all available exploiters.
4. Repeat results on fresh seeds.
5. Preserve the existing 2.5 SE promotion requirement.
6. Investigate any opponent-specific regression exceeding 2 bb/100.
7. Do not permanently promote P unless its robustness improvements justify the performance
   trade-off.

"Proceed with S1b."

What the screen showed for P on Mark 3 (arm minus Mark 3, bb/100; `runs/phase8b/s1a/screen/`):
tables -0.41 ± 0.76 pooled, with per-table 95% lower bounds under -2 at `mixed`, `nits`,
`tags`, `lags` and `fish247`; LBR6-wide-T De -11.0 ± 2.4 (LBR6 wins less); in the context of N,
tables -0.64 ± 0.80 and LBR6-wide-T about -10 (NP's -23.8 against N's -13.4, on the same
deals). BR6 and LBR6 fcpa6 have never read P.

## 1. Names

| Name | What it is |
| --- | --- |
| B | S1b's trained blueprint, whichever candidate S1b.0 funds |
| C | The full combination: B with N and P (and any other component S1b carries) |
| C-P | C with P left out: B's own file, read with N |
| C-N, B+P | C with N left out: B purified, no read rule. The same agent is "P on its own" against B |
| B+P | B purified, no read rule (P on its own) |
| R0 | Mark 3 + N + P, frozen in `runs/roadmap/r0.json` before any S1b data (ROADMAP 4.1) |

## 2. Each condition, as a measurement

| # | Kevin's condition | Measurement | Decides or reports | Work added |
| --- | --- | --- | --- | --- |
| 1 | P independently, by ablation | **Leave-one-out of P** (ROADMAP 2.9): C against C-P, paired by deal, on the seven training tables (each on its own decks), LBR6-wide-T (paired by deal, all-in equity deciding, A6 beside) and the arena (C at one seat among five C-P, plain figure). **P on its own**: B+P against B on the same conditions and seeds. Development side at the gate (section 3): LBR6 fcpa6 and LBR6-wide-H on C-P beside C, the four held-out tables and the fresh development tables, C against C-P. BR6 on P (section 4) | Leave-one-out decides by section 6's rule (training side); P on its own and the development side report | P on its own (new); the development-side readings of C-P (new); the repeat (condition 4) |
| 2 | Each opponent type separately | Every figure over tables is reported table by table with its SE and 95% interval beside the pooled figure: the seven training tables, the four held-out tables (`heldout`, `regulars`, `switchers`, `wildcards`), each fresh development table. Every arena field (five B0, five Mark 3, five C-P) and every exploiter is its own line; consistency rows by players in the pot and position. **C against R0** at every table (new, section 5), so a regression has a baseline | The gated pooled rules stay as written; per-table figures feed section 5's investigations and section 6's rule | C against R0 per table, run and repeat (new) |
| 3 | All available exploiters | The exploiter condition's set D becomes **{LBR6 fcpa6, LBR6-wide-H, LBR6-wide-T}**, plus ABR6 if it has passed its check (S0.2) before S1b's gate is pre-registered; BR6 reported (section 4). The same exploiters read P's leave-one-out (row 1) | D's conditions decide (ROADMAP 2.2); BR6 reports | LBR6-wide-T added to the gated set (it was a training-side reading only), so six conditions share the family-wise rate instead of four |
| 4 | Fresh seeds | Already: every gated condition and its repeat. Added: **every leave-one-out (P and N), P on its own, C against R0 per table and the development-side readings run twice**, on disjoint seed sets (section 7); section 6's rule reads both runs | | the second run of each |
| 5 | The 2.5 SE bar | Unchanged: every gated condition at z ≥ 2.5 read once, or at the sequential bars of a pre-registered look table (A2, case A, ROADMAP 2.1); the no-worse bar x - 2.5 SE > -2.0; the exploiter condition Δe + 1.96 SE(Δe) < Te with Te from the pilot (Kevin). P's permanent place needs its robustness gain at z ≥ 2.5 in both runs (section 6) | | none |
| 6 | Opponent-specific regressions over 2 bb/100 | **Section 5**: any table whose 95% lower bound is under -2 bb/100, in a leave-one-out or in C against R0, triggers a written investigation with a fixed protocol | Investigation; a regression it confirms goes to Kevin before any promotion | the investigations |
| 7 | P not permanent unless robustness justifies its cost | **Section 6**: a rule fixed now, before any data, with KEEP, DROP and REFER, weighing P's robustness gain against its per-table cost, robustness first | Decides P's place; REFER goes to Kevin | the rule |

## 3. The order of S1b's steps (amended)

ROADMAP 4.3's (c) plan runs the gate, then leave-one-out. Amended order, so that the gate judges
one combination once and the development exploiters never take part in choosing it:

1. Free check, calibration, full training run (unchanged).
2. **Leave-one-out on the training side**, run and repeat: P (C against C-P), N (C against C-N,
   that is B+P), P on its own (B+P against B); the seven training tables, LBR6-wide-T, the arena. BR6 on P
   if Kevin chooses that option (section 4).
3. **Section 6's first stage** gives P's place (KEEP for now, DROP or REFER); N's place by
   ROADMAP 2.9's rule, read on both runs. A REFER waits for Kevin before step 4. The
   combination left is the gate's candidate.
4. **The gate and its repeat** on that candidate (the gates table's S1b rows, with D amended):
   five B0, the held-out tables pooled, five Mark 3, the exploiter condition. In the same job,
   reported: C against R0 at every table; the development side of P's leave-one-out (fcpa6 and
   wide-H on C-P, the held-out and fresh development tables, C against C-P); the fresh
   development tables; rake K1.
5. **Section 6's second stage** and section 5's investigations. Promotion only if every gated
   condition and its repeat pass, and nothing is open with Kevin.

This puts leave-one-out before the gate. The rule of 2.9 ("it never replaces the gate") holds:
the gate still judges the candidate. If P (or N) is dropped at step 3, 2.9's re-gate of the
smaller combination is simply the gate at step 4, not a second one.

## 4. The exploiters

**What exists and works today:**

| Exploiter | State | On Mark 3 | Notes |
| --- | --- | --- | --- |
| LBR6 fcpa6 | built, tested (`engine/crates/lbr6`) | +42.0 ± 2.9 bb/100, 20,000 deals, on Kevin's Mac | cheap: 774 hands a second a thread on the Mac. Reads any agent with a `Strategy` (blueprints, read rules, the heads-up searcher; `search6` once built) |
| LBR6-wide-T | built, tested | +344.1 ± 3.5, 50,000 deals, in the screen | the training grid (2.6); the cost of an exploiter reading |
| LBR6-wide-H | built; **never run** by design (2.6), only its grid test | none | its first run is the gate. Proposed below: a correctness run against always-fold and always-call bots only |
| BR6 | built (`blueprint respond`) | 6.1 bb/100 (Phase 8, cloud, 25 GB) | a best response inside the agent's own game: never compared across menus (2.2). C and C-P share B's game (purification is a post-process; N is a read rule BR6 never meets), so BR6 can compare them |
| ABR6 | **not built** (S0-later) | | trade-off T22 stands: S1b's gate is without it unless it passes its check first |

**The family-wise rate with three exploiters** (ROADMAP 2.2; one false-fail rate of 20% over
every exploiter condition and its repeat): with k conditions each may fail an equally robust
candidate with chance 1 - 0.8^(1/k). Four conditions (LBR6, wide-H, each repeated) gave Te ≥
3.57 SE(Δe); **six (wide-T added) give Te ≥ 3.75 SE(Δe)**; eight (ABR6 added) 3.88. Kevin fixes
Te in bb/100 from the pilot; the sizes then follow (SE(Δe) at most Te / 3.75). The rule
Δe + 1.96 SE(Δe) < Te is unchanged for each exploiter. **Kevin, 3 Dec 2026: Te 10 for fcpa6,
20 for wide-T and wide-H**, so SE(Δe) at most 2.67 and 5.33.

**The anchor** (question 32, Kevin's): recommended R0; **Kevin chose R0 (3 Dec 2026)**. It shares the candidate's play-time
fixes, so Δe measures what the new blueprint changes; Mark 3 is the weak anchor 2.2 warns of
(LBR6-wide-T +344 against it, P and N cutting that by 11 and 13).

**BR6 on P**, three options (Kevin's condition 3 asks for all available exploiters; BR6 is the
one whose cost scales with the file):

1. Lab scale, $0: running now in this session (`p_lab/`).
2. Mark 3 and its purified copy (to BR6 these are Mark 3 + N and R0, since N is a read rule):
   about 25 GB, so the 64-core machine, not Kevin's Mac (8 GB). Planned in `br6_mark3/` under
   Kevin's small-run rule: half of part 1's training a seat, a run and a repeat on fresh seeds,
   about 2.45 hours with the boot and build, about $3.71, capped at $4.80 (the first estimate
   here, $2 to $3, counted one seed and no boot).
3. B and B+P at S1b: B is 59 to 88 GB (ROADMAP 4.3), so BR6 needs the 512 GB machine for
   hours: about $20 to $45 for the two (estimate, BR6's 618 s a seat on Mark 3 scaled by the
   information sets).

Proposed: 1 now and 2 in S1b's job (or with the next paid run on Mark 3); 3 only if Kevin asks.
Option 2 was approved on 3 Dec 2026 under the small-run rule, as its own run.

**LBR6-wide-H's correctness run** (proposed, Fred's or Kevin's call): wide-H has only its grid
test, so its first real reading would be the gate's. A run against the always-fold and
always-call bots (exact values known, S0.2's correctness rule) tells nothing about our agents,
so no menu or setting could be placed on it. Not run until approved.

## 5. Per-opponent regressions (condition 6)

**What counts.** A table figure x_t of a version against the version it replaces, in bb/100,
positive when the new one does better: in every leave-one-out, the combination against it
without the component (C against C-P, C against C-N, B+P against B); and C against R0. The four
held-out and the fresh development tables count too: reported, never deciding, but a regression
there is investigated like any other.

**The trigger.** The table's 95% lower bound, x_t - 1.96 SE_t, is under -2 bb/100, in either
run.

**How often it fires with no regression at all**, and how often it catches a real one:

| SE_t a run | Fires when the true effect is 0 | Fires when the true effect is -2 |
| ---: | ---: | ---: |
| 2.0 (the screen: 40,000 hands a table) | 83% | 97.5% |
| 1.0 | 48% | 97.5% |
| 0.77 (leave-one-out, 300,000 hands a table, section 7) | 25% | 97.5% |
| 0.5 | 2% | 97.5% |

So the trigger misses almost no real regression of 2, and at affordable sizes it also fires
often on noise. That is why each trigger opens a written investigation with a fixed protocol,
not a verdict:

1. **Pool the run and its repeat** (independent seeds): x̄_t with SE_t / √2 roughly.
   - **Ruled out** when the pooled lower bound is at least -2: closed with a note.
   - **Confirmed** when the pooled upper bound is under -2.
   - **Unresolved** otherwise.
2. For confirmed or unresolved: where it comes from (street, position, players in the pot, pot
   type, decisions off the tree, the hands that differ in `compare.py`'s replays), and whether
   the same table moves the same way in the other comparisons (the screen, the lab check).
3. A confirmed regression, or an unresolved one with x̄_t under -2, **goes to Kevin before any
   promotion**, with the investigation. More hands for an unresolved table are a new
   pre-registration (no second tries, ROADMAP 2.1).

Written into `runs/s1b/investigations/<comparison>-<table>.md`, one file a trigger, listed in the
S1b write-up.

## 6. P's rule (condition 7), fixed before any data

Read on the leave-one-out of P (C against C-P), run 1 and run 2 on disjoint seeds:

- **R**: P's robustness gain on LBR6-wide-T = what LBR6-wide-T wins against C-P minus what it
  wins against C, paired by deal, all-in equity (A6 beside). Positive when P makes C harder to
  exploit.
- **T**: P's pooled figure on the seven training tables (C minus C-P, replayed 6 times, each
  deck of each table one unit); **t_k** each table's.
- **A**: the arena, C at one seat among five C-P, plain figure.
- **R_e** for every other exploiter read: LBR6 fcpa6 and LBR6-wide-H (at the gate, section 3),
  BR6 where run, ABR6 if it exists.

**First stage, before the gate (training side only).**

| | Rule | If it fails |
| --- | --- | --- |
| K1, robustness shown | R ≥ 2.5 SE(R) in run 1 and in run 2 | **DROP**: P's purpose isn't shown, and its cost is |
| K2, equilibrium strength kept | A - 2.5 SE > -2.0 in both runs (the no-worse bar) | **DROP**: strategic strength comes first (Kevin's priorities, 3 Dec) |
| K3, the practice-opponent cost is marginal | T - 2.5 SE > -2.0 in both runs (the no-worse bar), and no training table credibly loses more than 2: on the two runs pooled, t̄_k + 1.96 SE < -2 at no table | **REFER** |
| K4, robustness outweighs the cost | R̄ ≥ max(0, -T̄), the means of the two runs: a bb/100 that LBR6-wide-T no longer wins counts at least as much as a bb/100 against the practice tables | **REFER** |

All four hold: **KEEP for now**, and C (with P) goes to the gate. K1 or K2 fails: **DROP**,
and C-P is the gate's candidate. Otherwise **REFER**: Kevin chooses C or C-P, with R, T, every
t_k, A and the investigations in front of him, before the gate runs.

**Second stage, at and after the gate.**

| | Rule | If it fails |
| --- | --- | --- |
| K5, no exploiter credibly worse with P | For each R_e, on the two runs pooled: not R_e + 1.96 SE < 0 | **REFER** |
| K6, no development table credibly worse with P | C against C-P at each held-out and fresh development table, pooled: not z ≤ -2.5 | **REFER** |
| K7, investigations closed | Every investigation of P's tables (section 5) closed without a confirmed regression | **REFER** |

**KEEP (permanent)**: the first stage kept P, K5 to K7 hold, and C passes its gate. P is then on
by default in every later agent, until a later leave-one-out (ROADMAP 2.9) removes it.
**REFER**: P is not permanent; C's promotion waits for Kevin's decision on P. A DROP or a
failed gate leaves P off, its readings recorded for the next candidate.

**Why this weighing.** Robustness first, as Kevin asked: any credible robustness gain beats a
practice-table cost that is marginal (K3, K4). Marginal is the existing no-worse line of 2 bb/100,
the same line safeguard 1 and condition 6 use. A larger cost is not decided automatically: it
goes to Kevin. Equilibrium strength is never traded (K2), since it comes before resistance to
exploitation in Kevin's priorities. The development exploiters and tables only ever refer
(K5, K6): they never choose a component (ROADMAP 2.6, 2.9).

**Power, from the screen** (P in the context of N on Mark 3; S1b's file may differ). R about
+10 bb/100; at 60,000 deals a reading SE(R) about 2.2 to 3 (the screen's paired SE at 50,000
deals was 2.4 for P alone), so K1 passes each run with chance about 84% to 99%. T about -0.64;
at 300,000 hands a table SE(T) about 0.29, so K3's no-worse bar passes each run with chance
about 98%. K3's per-table part (SE about 0.54 on the two runs pooled) fails about half the time
only if P costs about 3 at one table; K4 fails only if P costs more on the tables than it gains
on LBR6-wide-T.

**N's rule.** ROADMAP 2.9 as written (the combination's figure above C-N's, point estimate above
0, on the tables and LBR6-wide-T, where N acts), read on both runs (condition 4).

**An ambiguity this settles, flagged.** ROADMAP 2.9 doesn't say how its "point estimate above
0" reads when a component helps on one training-side condition and costs on another. Read
condition by condition, it would remove P on its table point estimate alone (-0.64 in the
screen). Kevin's condition 7 replaces it for P with the rule above, which asks more on the
side P is for (z ≥ 2.5 on LBR6-wide-T, twice) and bounds the cost on the other (the no-worse
bar). It is his decision applied, not a loosening; Kevin confirms it with the amendment
(section 9).

## 7. Sizes, seeds and cost

| Measurement (a run; the repeat is the same on its own seeds) | Size | Basis |
| --- | --- | --- |
| Leave-one-out tables: C against C-P, C against C-N, B+P against B | 300,000 hands a table (2.1M a comparison) | per-hand sd about 420 (the screen, P given N): SE_t about 0.77, pooled 0.29 |
| Leave-one-out LBR6-wide-T: C, C-P, B+P (C-N), B on one seed | 60,000 deals a reading | SE(R) 2.2 to 3 (the screen's pairing) |
| Leave-one-out arena: C among five C-P; C among five C-N; B+P among five B | 1,000,000 deals | minutes |
| C against R0, every table (7 training, 4 held-out, the fresh development tables) | 100,000 hands a table | SE_t about 2 (the agents differ on most hands, sd about 665): an investigation flag, section 5 |
| Development side of P (at the gate): fcpa6 and wide-H on C-P; C against C-P at the held-out and fresh development tables | fcpa6 as the gate's; wide-H 60,000 deals; 300,000 hands a table | |

**Seeds** (registered in `seeds.json` with this amendment, S1b's part of the block):
`s1b-leave-one-out` 1,302,401 to 1,302,500 (run 1 from 1,302,401, run 2 from 1,302,451);
`s1b-regression` 1,302,701 to 1,302,800 (C against R0 and the development side of P; run 1
from 1,302,701, run 2 from 1,302,751). Each pre-registration lists its own seeds inside these.
The gate keeps its blocks (1,302,001 on).

**Cost** (estimates, central rates of the screen's projection, `runs/phase8b/s1a/screen/
free_check/README.md`: 1.3 to 3 ms a base hand and 0.46 s a hand that differs, 13% of hands
differing for P; LBR6-wide-T 7.9 hands a second a thread; $0.024 a core-hour). The screen ran
about 3.6 times faster than its central projection (LBR6-wide-T about 30 hands a second a thread
on the cloud machine, its write-up), and S1b's file is 10 to 15 times Mark 3's, so these are
wide:

| Part, run and repeat | Core-hours | Dollars |
| --- | ---: | ---: |
| Leave-one-out (P, N, P on its own): tables, wide-T, arena | about 350 | $3 to $9 |
| C against R0, 18 tables at 100,000 hands | about 460 | $3 to $11 |
| Development side of P, at the gate | about 90 | $1 to $2 |
| BR6 on P, option 2 (Mark 3; `br6_mark3/`, cap $4.80) | | about $3.71 |
| **Added by the amendment** | | **about $11 to $26** |

ROADMAP 4.3 counted $5 to $15 (central $8) for the doubling curve, leave-one-out, fresh
development tables and the K1 report. This amendment's work, mostly the repeats and C against
R0, roughly doubles that line. It goes to Kevin with S1b's cap.

## 8. Safeguard 1: the trade-offs this amendment makes

| Choice | Saves | Possible cost to play | How measured | Status |
| --- | --- | --- | --- | --- |
| C against R0 at 100,000 hands a table, not about 1.8M (SE_t 0.5) | about $50 to $190 for the run and repeat | none to play; a real regression of 2 is still flagged 97.5% of the time, but noise flags about 80% of tables, and many investigations stay unresolved | each table's SE and the investigations' outcomes | in the amendment as written, approved 3 Dec (see section 9) |
| BR6 on P at lab scale and on Mark 3, not on S1b's file | $20 to $45 | unknown: P may change BR6 on S1b's file differently | options 1 and 2 against each other | options 1 and 2 approved 3 Dec; 3 not asked |
| Leave-one-out before the gate | a possible second gate (about $13 to $27) | none: the gate judges the final candidate on its own seeds | | listed |
| The development side of P read only at the gate | none | P's development readings can't change S1b's candidate, only refer | | listed (ROADMAP 2.6) |

## 9. For Kevin (each once)

Answered 3 Dec 2026 (the status at the top): 1, 2 and 6 by name; 3 with option 2's approval
under the small-run rule (option 1 is the lab check at $0; option 3 was not asked). 4 and 5 are
part of the amendment as written, which Kevin approved; the manager's note of his reply doesn't
name them separately.

1. **This amendment**, including the step order (section 3), D = {fcpa6, wide-H, wide-T} with
   six conditions under the 20% rate, and P's rule (section 6) in place of 2.9's reading for P.
2. **Te and the anchor**: the pilot (`runs/s1b/pilot/README.md`) proposes fcpa6 Te = 10,
   wide-T and wide-H Te = 20, anchor R0, and names a risk: LBR6-wide-T rises as a file trains
   (E2), so if S1b trains past Mark 3's 1,024M the condition can fail it for training depth
   alone. Proposed: the condition also read on S1b's stage file nearest 1,024M, reported only
   (about $0.25 to $1 an exploiter).
3. **BR6 on P**: options 1 and 2 (proposed) or also 3 ($20 to $45).
4. **C against R0's size** (section 8's first row).
5. **LBR6-wide-H's correctness run** against always-fold and always-call (section 4).
6. **The added cost**, about $11 to $26, with S1b's cap.

## Where this changes the roadmap

ROADMAP section 3's S1b rows and 4.3 point here; their own text is unchanged. `experiments.md`,
"S1b: Kevin's conditions on P folded into the gate (3 Dec 2026)".
