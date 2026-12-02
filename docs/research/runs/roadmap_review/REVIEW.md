# Independent review of the roadmap of 2 Dec 2026 (quality safeguard 4)

Reviewer: a fresh session ("Roadmap - 2") for Manager Fred, given the plan and the code only. The
plan is `docs/research/ROADMAP.md` on PR #118's branch (commit 43bbf0e). Read against
`CLAUDE.md`, `docs/research/README.md`, `experiments.md`, the `runs/` folders, the crates and
`tools/`, as they stand on main on 2 Dec 2026. $0: nothing launched, nothing spent. Kevin's
decisions (the objective, the $100, the 30 s on 28 cores benchmark, the main path) are taken as
given; the question is whether the plan carries them out soundly.

One script was written for the review: `table_correlation.py` (beside this file, standard
library only). It reads G4's saved per-hand table runs and is the evidence for finding 1.

## Findings, most severe first

| # | Severity | Finding |
| ---: | --- | --- |
| 1 | High | The pooled held-out-table SE is about 31% too small: the tables share their decks |
| 2 | High | Leave-one-out on the held-out tables chooses S1b's components |
| 3 | High | LBR6-wide (and Mark 3) are used both to choose and to judge |
| 4 | High | The exploiter condition fails an equally robust candidate most of the time; its sizes rest on a misread |
| 5 | Medium-high | Cheap gates are capped at 5 bb/100; S1b's equilibrium condition will likely fail a good candidate |
| 6 | Medium-high | Nothing checks, before the money, that the winner can pass its absolute gate against B0 |
| 7 | Medium | The S1b.0 selection rule can't be applied as written |
| 8 | Medium | The search cost estimates contradict each other and Phase 8b's |
| 9 | Medium | Steps depend on code that isn't built, with no build step or days |
| 10 | Medium | S1b's training cost and memory: the plan's own checks point higher |
| 11 | Medium-low | The four held-out tables already shaped the fixes they will judge |
| 12 | Low-medium | Two trade-offs are measured on the wrong opponents (T13, the doubling curve) |
| 13 | Low-medium | The leak test and the sealed set each need one more sentence of design |
| 14 | Low | ABR6 is paid neural training; the money rule says none before N3 |
| 15 | Low | Factual slips |

### 1. The pooled held-out-table SE is about 31% too small: the tables share their decks (High)

**What.** Every table-based gate and screen in the plan pools several tables run on one seed and
reads the SE as if each table's decks were independent. They are not: the same seed deals the
same cards at every table.

**Where.** Section 3, S1b row ("held-out tables pooled z ≥ 2.5 against B0"); section 3.1 ("Tables,
hands (665 a hand)" and every table size derived from it); S1a's screens ("Training tables
pooled"); S0-min item 2's standard battery. The pooling itself is `tools/compare.py`'s ALL line,
reused by `tools/phase8_gate/g4.py`, so this is inherited from G4, not new in the plan.

**Evidence.** `tools/compare.py` line 153: `hand_seed = seed * 100003 + d`; the table is not in
it, so deck d has the same cards at every table run on that seed. G4's saved runs
(`runs/phase8/results/gate2/g4-tables.tar.xz`), read by `table_correlation.py`:

| Seed | Correlation of per-deck results between held-out tables | Pooled SE as compare pools it | SE with the deck as the unit | Ratio | Pooled z, as reported / corrected |
| ---: | --- | ---: | ---: | ---: | --- |
| 8501 | +0.15 to +0.43 (six pairs) | 2.348 | 3.079 | 1.31 | -16.15 / -12.31 |
| 8551 | +0.15 to +0.42 | 2.317 | 3.049 | 1.32 | -17.44 / -13.25 |

The tuning tables on seed 8501 correlate with the held-out ones the same way (+0.13 to +0.35).
G4's verdict doesn't change. But a "pooled z ≥ 2.5" is really about z ≥ 1.91: a false pass about
2.8% of the time per run instead of 0.62%. The per-hand sd for sizing is about 870, not 665, so a
table condition needs about 1.7 times the hands the plan states for its MDE: S1b's 160,000 hands
give an MDE of about 7.3 bb/100, not 5.5. S1a's screens pool seven training tables on one seed,
so their p values are too small too, and Benjamini-Hochberg lets more false survivors through.

**Fix.** Give each table its own decks: put the table in the hand seed, or give each table its own
seed from the block. Then compare's pooling is right and the hands are worth more. Where decks are
shared, pool with the deck across tables as the unit. Recompute 3.1's table row and S1b's table
size. Add a test that the pooled SE equals the deck-clustered SE when decks are shared.
`runs/phase8/CHECKS.md` pools the held-out tables the same way, if those checks are ever run.

### 2. Leave-one-out on the held-out tables chooses S1b's components (High)

**What.** The held-out tables decide which play-time fixes stay in S1b. Then the smaller
combination is gated on the same four tables.

**Where.** 2.9 (leave-one-out on "the gated conditions where that component acts", "the tables"
among them; "Otherwise it is removed, and the smaller combination becomes the candidate, judged
by the full gate on fresh seeds"); 4.3, sub-step 5 and the cost row "up to three play-time fixes
left out on the held-out tables and LBR6-wide"; section 9, "S1b leave-one-out: the held-out
tables, LBR6-wide".

**Evidence.** `CLAUDE.md`: "Held-out opponents: never tune on them; judge promotions on them." The
plan's own 2.6 says development opponents are for "promotion gates and reports only; never
tuning, never choosing settings". 4.1 says the screens are built "so the development tables never
choose them", and then 2.9 lets them remove a fix. Fresh seeds remove the seed's luck from the
re-gate, not the choice made on those opponents.

**Fix.** Run leave-one-out on the training tables and a training-side exploiter grid (finding 3).
On the held-out tables, report it only. If Kevin wants the held-out tables to be able to remove a
component, a removal goes to him, and the re-gate runs on fresh development tables that took no
part in the choice.

### 3. LBR6-wide (and Mark 3) are used both to choose and to judge (High)

**What.** Section 2.6 assigns the tables and bots to training, development and sealed sets, but
places no exploiter, and puts Mark 3 in two sets.

**Where and evidence.**
- LBR6-wide chooses: S0-min item 5 places S1b's sizes by "LBR6-wide's gain at each size"; S1a's
  screens read "Training tables pooled and LBR6-wide". It judges: S1b's robustness gate uses
  D = {LBR6, LBR6-wide}; leave-one-out uses it (finding 2). A menu that adds sizes where
  LBR6-wide gains most (its grid: 0.2, 0.5, 1.1 and 2 pots, min-raises, opens of 2x, 3.5x and 5x)
  removes exactly the gate exploiter's off-menu bets. The gate then says little about off-menu
  bets in general, the gap G4 found.
- The out-of-distribution set (2.6) lists 0.2 pot and opens of 5x, which LBR6-wide uses in S1a's
  screens. After S1a those sizes are no longer out of distribution.
- Mark 3 is in the training set ("our own agents and their checkpoints") and the development set
  ("older Marks"). S1a's screens read "arena among five Mark 3" to keep or drop fixes, and S1b's
  equilibrium board gates "among five Mark 3". This one matters less (the field is a strong
  balanced opponent, not a style to tune against), but the rule should say which it is.

**Fix.** Assign every exploiter configuration and every Mark to exactly one set in 2.6. Use two
disjoint LBR6-wide grids: a training grid for screens and size placement, and a held-out grid for
the gate (for example 0.35, 0.8, 1.4 and 3 pots and opens of 2.2x, 4x and 6x), fixed now and not
run before the gate. Keep the out-of-distribution sizes disjoint from both.

### 4. The exploiter condition fails an equally robust candidate most of the time; its sizes rest on a misread (High)

**Where.** 2.2; section 3's S1b and search robustness rows; T15.

**Evidence.**
- **False fails compound.** 2.2 sets Te > 2.8 SE(Δe), a 20% chance that a candidate exactly as
  robust as the incumbent fails one condition. S1b needs LBR6 and LBR6-wide, each with a repeat:
  four conditions, so such a candidate fails 1 - 0.8^4 = 59% of the time; 74% once ABR6 joins. The
  search row reads the condition "by players in the pot"; if each stratum is judged, a robust
  searcher almost never passes. 2.1 counts this compounding for the gain conditions (17%), but not
  here.
- **The hand counts.** 2.2's illustration says an SE(Δe) of 7.1 needs "about 230,000 hands a side
  unpaired", from heads-up LBR's "SE about 34 bb/100 per 10,000 hands". That 34 is the SE of the
  paired difference between two agents (`runs/phase9/README.md`, lines 354, 377 and 665: "a V
  that LBR beats by 34 bb/100 more than S (1 SE)"). So 230,000 is a paired count. Unpaired needs
  more, by a factor nobody has measured.
- **The cost lines have no basis.** S1b's gate budgets "exploiters 4 to 8 h", S1a "LBR6 and
  LBR6-wide 2 to 4 h"; LBR6 doesn't exist yet and its speed is unmeasured (Phase 8b guessed 20 to
  100 thread-seconds a hand against searchers, `runs/phase8b/README.md` 2.4).
- **A weak anchor.** At S1b the condition is read against Mark 3, which reads raises as all in and
  called 2,353 of 2,353 bets off the tree (`experiments.md`, G4: the diagnosis). LBR6-wide will
  likely win a lot against Mark 3, with a large sd, so Te ends up large and the condition passes
  almost anything.

**Fix.** Fix one family-wise false-fail rate (say 20%) across all exploiter conditions and
repeats, and derive each Te from it (with four conditions, Te ≥ 3.6 SE). Report strata by players
in the pot; don't judge them one by one. The pilot measures the sd paired and unpaired and LBR6's
hands a second, and the cost lines come from that. For S1b, let Kevin choose the anchor knowingly:
R0 (the plan's own baseline, Mark 3 with its fixes) or a pre-set absolute ceiling for LBR6-wide.

### 5. Cheap gates are capped at 5 bb/100; S1b's equilibrium condition will likely fail a good candidate (Medium-high)

**Where.** Section 3's header ("Hands and deals are the maximum unless the pilot sizes them
lower"), its S1b rows, 3.1, T16; 2.1 ("No second tries").

**Evidence.** Blueprint arenas run 245,535 hands a second (the Phase 8 calibration), so 1,000,000
deals take under a minute; Phase 8's checks were registered at 3,000,000 deals. Near convergence,
blueprint gains are small: G2's last doubling was +3.45 ± 0.99 and +3.02 ± 0.96. S1b's equilibrium
board ("S1b at one seat among five Mark 3", about 43,000 deals) has an SE of 1.5 to 1.7 at sd 310
to 359. A candidate with a real +3 there passes about 22% to 31% of the time, and with no second
tries a paid run is lost. At 1,000,000 deals it passes nearly always. The B0 arena at 268,000
deals (2 bb/100 at 80%) is about 1 to 2.5 machine-hours, $2 to $4 (G4: 138 to 343 s per 10,000
deals on 16 processes). The held-out tables at 2 bb/100 (with finding 1 fixed) are about 1 to 1.6
machine-hours. T16 says the 5 bb/100 sizing "saves money"; for these conditions it saves a few
dollars at most.

**Fix.** Size every condition whose full run costs a few dollars or less for 2 bb/100 (the
blueprint arena for 1 bb/100). Keep 5 bb/100 only for search conditions. Let the pilot raise N,
not only lower it. Leave room in the seed sub-blocks for chunked runs: 8b's arena uses one seed
per 2,000-deal chunk, so 1,000,000 deals need 500 seeds, more than the 100 between S1b's
sub-blocks (1,302,001, 1,302,101, ...).

### 6. Nothing checks, before the money, that the winner can pass its absolute gate against B0 (Medium-high)

**Where.** 4.2's selection rule; section 8, the S1b free check; 4.3, "Risks" and "Alternatives".

**Evidence.** S1b's gate is absolute: "held-out tables pooled z ≥ 2.5 against B0". Mark 3 is at
-37.91 ± 2.35 and -40.40 ± 2.32 there. G4's diagnosis put about a quarter of the 6M file's loss on
reading raises; the counterfactual recovered +19.0 of -75.4. The rest is the strategy against bots
B0 exploits: B0 wins +26 to +83 bb/100 against them, the file -7 to +30. 4.2 ranks candidates by
gain over R0. The free check compares the lab candidate with "a lab six-lean with S1a's fixes" on
the tuning tables. No step measures R0, or the candidate, against B0 at the tables before paying.
The plan says such a failure is possible (as opinion) and lists L3 as an alternative "if S0 shows
the loss is mostly exploitation", but no rule triggers it. Safeguard 2 asks the free check to
report "against the current best", and for six-max that is B0 (G4's result: "B0 stays the floor
and the six-max agent"). The free check also has no lab version of the equilibrium board (an arena
among the lab baseline).

**Fix.** S1a reports R0 against B0 on the seven training tables ($0). S1b.0 writes down a projected
reading (R0's figure plus the winner's discounted expected gain). If the projection is below the
gate's bar, it goes back to Kevin before any paid S1b step. Make S0-min item 7 (the 1,024M file's
own loss split) the decision point for the plan's L3 alternative. The free check reports against
B0 on the tuning tables and adds a lab-baseline arena.

### 7. The S1b.0 selection rule can't be applied as written (Medium)

**Where.** 4.2, "The selection rule"; section 3's S1b.0 row; T27.

**Evidence.** The four cheap results are different kinds of number. 4.2's own table calls (c)(i)
"an upper bound, not what training delivers", says (b)'s match shows "only effects over about 20
bb/100", and calls (d)(ii) "weak". "Discounted for transfer as in the table" gives no numbers.
Benjamini-Hochberg needs a p value per candidate against R0, and an EV loss on the bank or an upper
bound has none. (b)'s cost is likely overstated (finding 8). So the first paid run would be chosen
by an unregistered judgment, leaning toward the candidate measured by an upper bound.

**Fix.** Pre-register, for each candidate: the statistic, its null and p value, the transfer factor
as a number, and the cost. Or put all four on one yardstick: frequency-weighted EV loss on the same
bank strata, plus a lab-scale match against a lab R0 at matched core-hours, on the training tables
and LBR6-wide.

### 8. The search cost estimates contradict each other and Phase 8b's (Medium)

**Where.** 3.1 ("Searcher, arena, 5 s budget"); 4.5 (the budget paragraph and the gate's cost
row); 4.3 ((b)'s row); 2.10; section 11, question 29.

**Evidence.** 4.5 says the gate's deals cost "120 to 300 core-seconds a deal at that budget (at
most about 205 if every multiway decision used its whole cap)": the top of the range is above the
stated maximum. 3.1 says 60 to 300. The gate row's 1,000 to 4,800 core-hours for 58,000 deals
implies 62 to 298. Phase 8b, under a similar per-decision cap (100 to 130 thread-seconds),
estimated 31 thread-seconds a deal (13 to 107) from how many hands reach the flop, how many are
multiway and what each kind costs (`runs/phase8b/README.md`, 2.4). 2.10 prices search at about
$200; 4.5 says $240. The gap hangs on a choice the plan doesn't state: whether the 5 s budget is a
fixed iteration count that every multiway decision spends in full (about 190 to 205 core-seconds a
deal) or a cap that typical decisions stay under (8b's model). If it's a cap, (b)'s "$100 to $480"
and question 29 overstate the cost by 2 to 6 times, which tilts 4.2's gain-per-dollar ranking
against (b) and gives Kevin a wrong price.

**Fix.** State the choice. Use one cost model throughout. Measure the shares of hands that reach
the flop and that are multiway on Mark 3 against itself at $0 (8b's census is a blueprint match)
before S1b.0 ranks (b).

### 9. Steps depend on code that isn't built, with no build step or days (Medium)

**Where.** Section 0 ("Six-max multiway search (Phase 8b) is mostly built"); 4.2 (b) ("The solver
exists"); 4.3 ("If (b) wins, the searcher takes the seat in each condition"); the S1b row reporting
PIR-1; 2.7 and the S1b row on rake K1 ("the arena supports it"); section 10.

**Evidence.**
- PRs on 2 Dec: #88, #95 and #98 are merged; #91 (two-player leaf tables), #100 (the depth rule,
  continuations and rollouts), #105 (the ladder, frozen decisions, re-solving) and #112 (scaling)
  are open, and S3f is a branch only. Of Phase 8b's steps (`runs/phase8b/README.md`, the build
  table), S4 (the `search6` agent), S5 (its seat in `blueprint table-match`, the bindings and
  `compare.py`) and S6 to S11 are not built. (b)'s cheap comparison, and the searcher at the
  tables, need S4 and S5.
- PIR-1 needs preflop search (S11), rollouts at two-player leaves (question 14) and the re-solve
  rules, and its S1b comparison has no cost line in 4.3 (4.5 prices PIR's 8,000 deals at about
  $11 at the gate budget).
- Rake: the Rust arena plays raked hands (`play_hand_raked`, `arena/tests/rake.rs`), but
  `pokerscribe_engine.run_match` takes no rake (`engine/crates/py/src/arena.rs`: an ante only), and
  `tools/b0_arena.py` has no rake option. So "one match among five B0 under rake K1" needs a small
  build.

**Fix.** Add a build list with days: S3c to S3e merged, S4, S5, rake in `run_match` and
`b0_arena.py`, PIR-1's parts. Schedule it before S1b.0 for (b), and before S1b's report for PIR-1.
Add PIR-1's S1b match to S1b's budget and the running total, or move PIR-1 to the search step.

### 10. S1b's training cost and memory: the plan's own checks point higher (Medium)

**Where.** 4.3 (the cost table, "Memory", (a)'s line); 4.1 item 4; section 12.

**Evidence.**
- **Work.** "The repaired tree has 10 to 15 times the information sets ... 6 to 38 times the
  work": the low end is below the size ratio. The plan's stated outside check, "Pluribus's 12,400
  core-hours for about 45 times `six-lean`'s actions", is about 194 times `six-lean`'s 64
  core-hours for 45 times the size, about 4.3 times the work per unit of size. Applied to 10 to 15
  times the size: 43 to 65 times, 2,750 to 4,150 core-hours, $96 to $145 on the 512 GB machine,
  above the plan's high end (2,400 core-hours, $84). For (a), at 7 to 8 times the size: about
  1,900 to 2,200 core-hours, $46 to $53 on the 128 GB machine, against a central of $15.
- **Calibration.** "About 1 to 2.5 h on the 512 GB machine" is 64 to 160 core-hours, not the "300
  to 570" in the same row.
- **File size.** "The strategy file about 3 to 5 times Mark 3's 5.9 GB": file size goes with slots
  (5.9 GB for `six-lean`'s 2.94B slots, 36 GB for `six-rich`'s 17.98B: 2 bytes a slot,
  `runs/phase8/README.md`'s sizing table). So 10 to 15 times the information sets means about 59
  to 88 GB, and 41 to 47 GB for (a).
- **Memory.** (a)'s "83 to 95 GB ... fits the 128 GB machine" leaves no room for exporting a 41 to
  47 GB file. G4's B0 arena gave each of its 16 processes its own copy of the file (6.2 GB each,
  `runs/phase8/gate2.json`); with these files the processes must map the file (`?map=1`, A4), or
  the arena's speed and the gate's cost change. 4.1's "70 GB to about 12 GB (measured model)": 70
  is the model; the calibration measured a 32.6 GB peak in training.

**Fix.** Reconcile the ranges. The $90 central holds only if training lands near the low end. Keep
the calibration stop, and recompute the running total from the calibration before the full run's
cap goes to Kevin. Plan (a) on the 512 GB machine unless the calibration shows the export fits.
Map the file in every S1b gate process.

### 11. The four held-out tables already shaped the fixes they will judge (Medium-low)

**Where.** 4.1 item 2 (the reason for 2a: "+19.0 ± 4.3 bb/100 pooled on the held-out tables ...
but -11.8 ± 5.4 at stations"); 2.6 ("stay for S1b, for continuity with G4").

**Evidence.** G4's diagnosis worked through the held-out tables, table by table (switchers' first
differences, the counterfactual), and chose what to fix from it. The plan's own rotation argument
in 2.6 ("every decision about what to try next is shaped by them") applies to these four tables
now.

**Fix.** Keep the four tables, as Kevin's addendum says. Add fresh development tables (Phase 10
F1's bots with new parameters, never looked at) at S1b, judged by the same rule or at least
reported beside them, so that a pass doesn't rest only on tables that guided the fix.

### 12. Two trade-offs are measured on the wrong opponents (Low-medium)

- **T13** says the memory layout costs "under 2 by construction". Its no-worse run reads the arena
  among Mark 3 and LBR6 (pot and all in only), never the bot tables or off-menu bets, and
  leave-one-out never removes the layout at full scale. Safeguard 1 asks about every opponent
  group. Fix: add the seven training tables, paired, to the no-worse run (a few core-hours).
- **The doubling curve** (2.10; 4.3, step 4) plays each doubling against the one before in an
  arena of blueprints. That arena can't see the table and off-menu gains S1b exists for, and the
  curve decides when training stops. Fix: add the training tables and LBR6-wide at each doubling.

### 13. The leak test and the sealed set each need one more sentence of design (Low-medium)

- **The leak test** (S0.5: every path "plays the same, bit for bit, when the opponents' hidden
  cards are replaced") has to replay the same public history with only the hidden cards swapped
  and the agent's random seed held. Otherwise the opponents' play changes with their cards, and the
  arena derives every seed from the match seed and the deal (`arena/src/lib.rs`, `mix`). The test
  would then fail for no leak, and would likely get loosened.
- **The sealed set** is "kept off the repository until final validation", with no named place or
  keeper. Its bots need code: in the repository they are no longer sealed, and outside it they
  can't be tested. Fix: Kevin's private storage (as with his reads repository), spec and code
  together, the sha256 of both committed, and a smoke test that Kevin runs, reporting pass or fail
  only.

### 14. ABR6 is paid neural training; the money rule says none before N3 (Low)

5.0 says "No neural spending until an arm clears N3 and Kevin approves". S0-later pays $2 to $10 to
train ABR6, a network trained by reinforcement learning. As a measuring tool it is probably
outside that rule's intent, but the plan should say so and get Kevin's yes (section 13).

### 15. Factual slips (Low)

- 3.1, "Tables, blueprint seat: 20,004 hands in 61 to 94 s on one core": G4 ran them on 64
  workers (`runs/phase8/gate2.json`, `"jobs": 64`), about 1.1 to 1.7 core-hours per 20,000 hands.
  The table's core-minutes are about 64 times too low (still cheap).
- 2.2, "230,000 hands a side unpaired": a paired count (finding 4).
- Section 10 lists #88 and #95 as open builds; they and #98 are merged.
- The variance run: central about $1.30, cap $3 (`experiments.md`, "Variance"). The running total
  uses the cap, which is fine if that is meant.
- "$0" items on the 1,024M file (S0-min item 7, the exploiter pilot, S1a's measurement on the
  Mac): the file is in the bucket only, so getting it out means egress (A4's brief: "a few dollars
  of egress, asked first").
- 2.10 prices search at "about $200"; 4.5 at $240 central.

## Checked and found right

- G4's figures: sd 310.1 a deal, SE 3.20 on 10,000 deals, the tables' 2.35 pooled (as compare
  computes it); Phase 8 part 1's sds 307 to 359.
- The variance work's ratios (duplicate 0.67, all-in equity 0.66, AIVAT 0.48 (0.43 to 0.55)), the
  agreement figures, commit 3fe7626's rules.
- Speeds and memory: 245,535 hands a second; BR6 618 s and 24.6 GB a seat; `six-lean` at 4,096M in
  3.20 h, the stop rule first met at 1,024M; Phase 7's 18.6 thread-seconds a hand; every
  `turn_rate.md` figure the plan quotes (R1, T1, T3, the 4-thread efficiencies, 36% at 16.8M).
- The trees: limps 7 to 8 times, a second open 1.9 times, 14.7M action sequences; Phase 5's 14 to
  18 bb/100 for more sizes; G4's off-tree and all-in-read shares; 2,353 of 2,353 calls.
- Prices: c4a-highcpu-64 Spot $1.4459 and c4a-highmem-64 $2.2508 an hour (`BENCHMARKS.md`); the
  72 vCPU global quota.
- Seeds: the 1,300,001 to 1,399,999 block appears only as data values in the repository; the
  arena hashes every seed from the match seed, and compare's hand seeds are `seed * 100003 + d`,
  so blocks can't collide.
- The 30 river answer-key spots; the cfr README's N0 figures (Kuhn 5.4e-4 at 2M, 3-player Kuhn
  8.6e-3 and 5.3e-4, Leduc's uniform 2.37).
- The two 2026 preprints exist with the stated titles and authors: Li and Huang, arXiv
  2611.25981 (19 Nov 2026; experiments on 3-player Leduc and Kuhn with up to six players), and Kim
  and Sandholm, arXiv 2605.14261 (14 May 2026; its abstract's 43% fewer hands is the plan's 24.5%
  lower SE). The abstract of 2611.25981 doesn't mention depth-limited resolving; the body wasn't
  read here. The older identifiers (AIVAT, LBR, Modicum, DeepStack, ReBeL, Deep CFR, Supremus, PPO,
  MMD, ESCHER, NFSP, PSRO, R-NaD, Student of Games, Timbers et al.) match their titles.
- Nothing in the plan conflicts with B0, rules 2 to 4 or the AGPL rule, apart from finding 2's
  held-out rule.
