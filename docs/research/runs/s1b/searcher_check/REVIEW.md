# Independent review of the searcher check (safeguard 4, 22 Dec 2026)

Read: `PLAN.md`, `LAUNCH.md`, `REVIEW_LIST.md`, the launch config, the settings example, `dry_run/`,
`tools/s1b_sc/` and what it calls. No held-out table was run and nothing was launched or paid.
bb/100, ± one standard error. "De" is what an exploiter wins from S_off minus what it wins from R+.
Backing scripts and outputs: `review/`.

**Version reviewed:** `5ae04f9`. I read `3a0d438` first and formed my view on it. The branch had moved by
the time I finished, making LBR6 a screen instead of a bar. I re-read the plan, code and tests and
redid the numbers.
That change answers two of my earlier points (both exploiters could hardly ever pass; the trade-off
table cited old sizes). Findings 1 to 4 are unaffected by it.

**Verdict: don't launch yet.** The job, reader, pins and costs hold up. Two things block: a rule that lets
winnings from bots outweigh a loss among copies (finding 1), and a free check that isn't there
(finding 2). A split at the same price answers more (finding 5).

| # | Finding | Mark |
| --- | --- | --- |
| 1 | Bot winnings can choose S_fix, or pass S_off, while it loses to copies | **blocks launch** |
| 2 | The free check has no results | **blocks launch** |
| 3 | The plan omits that search already read "falls short" against B0 | **fix before launch** |
| 4 | At Mark 3's 200 buckets, S_fix is not the searcher the lab validated | **fix before launch** |
| 5 | $5 goes to a reading that can only veto, while the exploiter screen is weak | **fix before launch** |
| 6 | The arena's expected effects come from another game; the closest lab run read 0 | **fix before launch** |
| 7 | "Forward" and "not read" need leaf tables that are deleted on 12 Jan | **fix before launch** |
| 8 | Smaller points | note |

## Findings

### 1. The rule lets bots outweigh copies (blocks launch)

**What is wrong.** Step 1 takes S_fix if Dt has z ≥ 2.5 and Da only stays above -2
(`tools/s1b_sc/read.py:245`). Step 2 passes a searcher the same way on X minus R+
(`read.py:247` to 253). At the planned sizes z > -2 allows a measured loss among copies of 2.8 (Da)
or 3.9 (S_off minus R+). So a gain at the bot tables buys a loss in general strength, which is the
"one score" the plan says it never makes (`PLAN.md`, "The three answers"), and the shape S's defect
had: +8.7 from bots, -24 among copies.

**Evidence.** `review/rule_odds.py` calls the real `read.rule` on draws with the plan's SDs and
pairing. In each row De is -50 (wide-T) and -10 (fcpa6):

| Truth | What the rule does |
| --- | --- |
| S_fix is +5 from bots and **-2 among copies**, against S_off | chooses S_fix **71%** of the time |
| the same with -4 among copies | chooses S_fix 18% |
| S_off is +3 from bots and **-3 among copies**, against R+ | sends a searcher forward **66%** |
| the same with -5 among copies | sends a searcher forward 28% |

A defect as large as the lab's (-24) is caught every time. The mild version isn't. The plan's own table
of chances (`outcomes.py`) has no row where a searcher loses among copies, so it doesn't show this.

**Cost.** 2 to 4 bb/100 among copies, over the 2 bb/100 line of safeguard 1 and not in the plan's
trade-off table. S1b's equilibrium condition (one seat among five Mark 3, `../launch/PLAN.md:132`)
would probably catch it, after about $41 for C1.

**Fix.** Choose S_fix only by the arena: Da z ≥ 2.5 and Dt z > -2 (under
finding 5's split, S_fix's tables are read afterwards). Count a table gain in step 2 only if the arena's
point estimate is at least 0. The -3 row then drops from 66% to 6%. The price: a searcher
that gains 3 from bots and nothing among copies goes forward 49% of the time instead of 95%. If that
is too strict, the size of loss the rule can miss goes in the trade-off table for Kevin.

### 2. The free check has no results (blocks launch)

**What is wrong.** Safeguard 2 needs it before the money. `PLAN.md:222` says "In progress" and links
`free_check/README.md`, which isn't on the branch. The dry run can't stand in: no arm reached a searched
decision in its arena or speed run (`dry_run/README.md`, part 1). The SDs of Dt and of S_off minus
the judged S are also "an estimate; the free check measures it" (`PLAN.md:94`, 95).

**Cost.** Up to $28 on a pipeline whose arena and speed run haven't yet been shown to search.

**Fix.** Finish it and commit the figures: every arm against every opponent kind, the share of decisions
off the tree, searched and multiway counts above 0 in every condition, and the two SDs. Say in it that
a k10 lab file can't show finding 4.

### 3. The plan omits the reading against B0 (fix before launch)

**What is wrong.** "In short" quotes S minus R+ at +8.72 and not the same run's S minus B0, **-5.91 ±
1.55**, recorded as "falls short" of the +1.5 bar (`docs/research/MANAGER.md:192` to 194). I
recomputed both from the raw shards. `PLAN.md:170` then says S_off forward means it becomes S1b's C.

**Evidence.**
- S_off is expected near +3 over R+ at these tables (`PLAN.md`, "What each size can see"), and R+ reads
  -14.63 ± 1.13 against B0 there. So S_off projects to about **-11.6** against B0, below S.
- `ROADMAP.md:1000` to 1004: a projection under about +1.5 "goes back to Kevin before any money is
  spent".
- `../launch/PLAN.md:392` to 396: at $168 the launch needs an expected gain of about 4.2 against B0,
  read from this same full-scale figure.
- In fairness, these are B0's own tuning tables, so the projection leans pessimistic (ROADMAP says so
  too), and the gate itself is read elsewhere.

**Cost.** "Goes forward" would read as "launch S1b" when the plan's own inputs say the launch bar isn't
met: about $41 for a C1 likely to fail, $168 or more for a full gate.

**Fix.** Put -5.91 and the projection in "In short", so the cap is set with them in view. Word outcome 1
as "the searcher to carry", not a reason to launch, and add the S_off minus B0 figure to the step that
decides about S1b.

### 4. S_fix at 200 buckets is not the lab's S_fix (fix before launch)

**What is wrong.** `mkeys=bucket` trains the opponents' rows by pooling the hands of a bucket. That is
about 100 hands at the lab's k10 and about 5 at k200 (`../multiway_fix/DESIGN.md:71`). Mark 3 is k200.
The plan calls the arm "the lab's fix" and never mentions the difference.

**Evidence.**
- `review/multi_rows_probe.rs` solves a flop of three at S_fix's 6,976 iterations and counts the regret
  updates of the opponents' rows at their first decision. Four deals gave the same picture
  (`review/multi_rows_probe.txt`):

| Opponents' rows pooled into | Median updates | Rows under 10 updates |
| --- | --- | --- |
| no pooling (the exact hand) | 0 | 100% |
| **200 classes** | **2** | **93%** |
| 10 classes | 32 to 38 | 15% to 22% |

- The original defect was a median of 3 on S's own row. With 200 classes the opponents' largest raise
  came out at 0.25 to 0.27, against 0.13 to 0.17 with 10. DESIGN.md:34 says why it matters: S then
  learns to call shoves too wide.
- In the lab the pooling was a large part of the fix: S_fix minus S_focus (no pooling) +9.3 ± 4.7, and
  S_focus minus S_off -8.8 ± 4.8 (the second recomputed from the rows).
- Nothing in the run would show it: the update counts cover only S's own row
  (`engine/crates/search/src/seat6.rs:563`).
- How far the opponents' play is from a longer solve is less clear. Against 16 times the iterations the
  three settings are equally far (0.38 to 0.43), since that solve hasn't settled either. Against 64
  times, on one deal, the distances are 0.49 (exact), 0.44 (200) and 0.31 (10).

**Limits.** The probe uses a small blueprint (four players, 20 bb) with equal classes by hand strength,
not Mark 3's buckets, and only flop roots. The turn gets about five times the iterations. That the
same happens on Mark 3 is suspected, not measured.

**Cost.** If S_fix lands near S_focus, about 9 bb/100 among copies on the lab's game. The likelier cost
is a wrong conclusion: a flat S_fix would be read as "further multiway search work needs a new lab reason"
(`PLAN.md:170`) when the setting was undertrained. That is about $8 of the run spent on an arm that
can't answer.

**Fix.** Either run the probe at $0 on real k200 buckets and publish the counts with a bar (as the
fix's own M1: more than half the rows at 10 or more), or change S_fix so its pooling matches the lab's
and check that in the lab first. Otherwise drop S_fix here. Whichever it is, say that a flat S_fix says
nothing about multiway search in general.

### 5. $5 goes to the wrong reading (fix before launch)

**What is wrong.** S_fix's games at the bot tables cost about $5. Once finding 1 is fixed they can't
choose S_fix, only veto it. The exploiter screen, the only look at robustness, gets $2.5 and is weak: it
catches a true De 4 times in 5 only from +40 (wide-T) and +17 (fcpa6), well over the limits of 20 and 10.
The plan says so itself.

**Evidence.** With the lab's gain, a searcher that wide-T wins 30 more from goes forward 42% of the
time. One that fcpa6 wins 15 more from goes forward 30%.

**Cost.** S1b's gate reads the exploiters last, after about $41 of strength conditions, in a gate of
$168 or more. A weakness missed here is found there.

**Fix.** Keep S_fix where its defect showed, in the arena, and move the table money:

| Split | S_fix | wide-T, fcpa6 deals | De caught 4 times in 5 | Central, high |
| --- | --- | --- | --- | --- |
| As planned | tables and arena | 3,000, 6,000 | +40, +17 | $19.07, $25.84 |
| **A, recommended** | arena only | 9,000, 14,000 | +23, +11 | $18.11, $25.92 |
| B, if finding 4 drops S_fix | none | 12,000, 17,300 | +20, +10 | $17.21, $24.57 |

Under A those two exploitable searchers go forward under 5% of the time. A searcher level with R+ (De 0)
passes each exploiter 68% and 71% of the time, against 29% and 38%.

One side effect needs a change to the screen. At larger sizes, "fails" (De - 1.96 SE > 0) also stops
more searchers that are inside the limits: at De +10 and +5, 40% under A against 22% now. Asking a fail to
have its estimate at or over Te as well brings that to 20%, and A still catches +27 and +13. If S_fix wins
the arena under A, its tables and exploiters are owed in a plan of its own.

### 6. The arena's effects come from another game (fix before launch)

**What is wrong.** The arena SDs and the -24.0 ± 7.4 come from V128: merged limps, 10 buckets
(`../multiway_fix/RESULTS.md`). The lab run closest to Mark 3's menu read the same S among copies at
**+0.07 ± 3.67** on 8,100 deals (`../b_lab/results_n/README.md:91`), and the plan doesn't cite it. S
made far fewer multiway decisions there: 1,256 in 48,600 hands, against 1,949 in 18,000.

**Cost.** On Mark 3, S_fix minus S_off in the arena may be a small fraction of the lab's, so Da would
rarely separate them. "S_off, simpler" is then the expected answer, not a finding. "The same setting
lost 24" (`PLAN.md`, last row of the outcomes) may also not hold for Mark 3.

**Fix.** Cite both readings, say S's loss among copies of Mark 3 is unknown, and print the searched
multiway decisions per 1,000 hands beside Da.

### 7. The next step needs tables that are about to go (fix before launch)

**What is wrong.** The kept leaf tables go on 12 Jan 2027 (`docs/research/MANAGER.md:184`). "Forward" needs
them for S1b's launch, which reuses them in every step (`../launch/PLAN.md:49`), and "not read" needs
them for more deals. `PLAN.md` gives the date only as this run's deadline.

**Cost.** About $10 to build them again, against about $2.40 a month to keep them.

**Fix.** Add to the outcome table: on "forward" or "not read", ask Kevin before 12 Jan to keep them for a
stated time. The new "If the base changes" note covers the other case: if the 4,096M file replaces R+,
these are the wrong tables and can go.

### 8. Smaller points (notes)

- **The formal sizes** of 22 Dec are now cited, but CLAUDE.md asks a searching agent's plan to price them
  from its own pilot. At this plan's rates S_off's side is about **$22.7** (fcpa6, 100,000 deals) and
  **$8.4** (wide-T, 22,000) a reading. Say that this run's measured rates will price them.
- **"Not read"** starts at SE over Te, so a cap stop before about 51% of wide-T's deals (37% of fcpa6's)
  gives no screen at all. The high case is inside the cap, so this is unlikely.
- **S_fix's cost.** 0.90 of S's time comes from a k10 lab where pooled rows make smaller tables. At
  k200 it may be 1.1 to 1.2 of S (suspected), up to about $1.4 more at the tables. Inside the cap.
- **fcpa6's SD of 470** comes from pairs of blueprints. A searcher against a blueprint may be wider.
- **"Two months of code changes"** (`PLAN.md:77`): the judged run was 12 to 13 Dec, ten days ago.
- **The 14 replays** are 1,680 hands. A change in S's play that touches under about 0.2% of hands would
  usually slip through. Its effect on the judged differences would be small.
- **A false gain** is about 1.4%, not 1.2%, once the choice of X is included. That is acceptable.
- **A Spot stop** keeps the disk, about $0.09 an hour outside the machine's time limit (the judged build
  went $1.45 over that way, `../r0_search/judged_results/report.md`). `recover` has to stay running.

## What a pass would wrongly suggest

- **Tables**: strength. They are the seven tuning tables' rule bots.
- **Arena**: strength against other strategies. The opponents are copies sharing S_off's menu.
- **Exploiters**: that S_off is hard to exploit. LBR6 is a lower bound, at one seat, and the screen
  misses moderate weaknesses (finding 5).

## Checked and found sound

Verified by running or recomputing:
- The config is what `make_config` writes, and all 34 tests of `tools/s1b_sc` pass here.
- The judged archive's sha256 matches. From its raw shards: S minus R+ +8.72 ± 1.23, S minus B0 -5.91 ±
  1.55, S_pf minus S -0.75 ± 0.56, as reported.
- `read.judged_units` on the real archive, with the judged run's own 14 shards standing in for the
  replays: 14 of 14 match, and it returns the same two figures.
- The lab's arena figures and SDs recomputed from the rows, and the plan's SEs from them.
- A stopped run: cut at 50%, 70% or 90% of the cost, the interleaved conditions stop at equal shares.
- The cost table, line by line, from its stated rates. The plan's new table of chances agrees with my own
  simulation where the two overlap.

Verified by reading:
- The arms are what the plan says: S's string equals the judged run's, S_off is the blueprint in pots of
  three or more, and every arm has the same read, leaf tables and translation.
- Leaf tables are linked and checked by sha256, and the job refuses to build them. Seeds are registered.
- The exploiter plays the same game against S_off and R+, and the reader refuses it if not.
- Memory: 64 shards at 5 GB plus 172 GB is 492 GB, inside the machine's 512.
- Pairing on the judged decks is sound as a comparison, and the plan doesn't call it a repeat.
- A defect of the 17 Dec kind can't be in S_off, which doesn't search those pots. In S_fix it could
  (finding 4).
- At a final state the machine deletes itself and its disk. `leftovers` covers the case where it can't.

Not checked: the code difference since the judged build (the clone here is shallow, so the replays are
the evidence), today's Spot price, and any run on the cloud.

**Verdict: not ready. Fix the rule, finish the free check, move S_fix's table money to the exploiters,
and it is worth its price.**
