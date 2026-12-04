# Candidate (b) with the preflop search on: a draft registration

4 Dec 2026, S1b - 1 for Manager Fred. **A draft: nothing in it has run, and nothing runs until
the manager fixes it** (and Kevin decides anything below marked for him). It follows 3(a)'s
reading (`../preflop/results/README.md`, "3(a), read once"): on the lab file B, the preflop
search of pots of two cut LBR6-wide-T's win by 93.6 ± 6.1 bb/100 and the seven training tables
gave +0.4 ± 0.3, so by reading 4 of `../preflop/PREREG.md`, (b) with preflop search on is a
variant worth registering. This file registers it as a variant of (b)'s screen
(`PREREG_N.md`), on (b)'s file, seeds and sizes, so it pairs with (b)'s searcher deal by deal
and deck by deck. It is a screen, never a promotion (ROADMAP 2.3).

## The variant

| | |
| --- | --- |
| **S** | (b)'s searcher on lab_n, as `PREREG_N.md` names it: `search6:LAB_N?read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_n.bps.leaf&map=1`. Before the flop it plays the blueprint, with action translation |
| **S_pf** | S with the preflop search of pots of two on: S's name with one more option (the build below). Before the flop, after another seat's action off the menu by more than 1 big blind, in a pot of two, it solves the rest of the preflop round to flop leaves (`search::table_preflop`, `TablePreflopSettings::default()`, as 3(a)); elsewhere before the flop it plays the blueprint, as S. From the flop it is S |
| **R** | the lab R0 without P, `blueprint:LAB_N?read=never-all-in+near-all-in&map=1`, as (b) |

## The build it needs ($0, its own PR with tests, before any run)

Today `search6:` and `pfsearch:` are separate agents; nothing plays both. The build:
1. **One option on the searcher's name** (proposed `preflop=two`): preflop decisions go to a
   `TablePreflop` on the same blueprint, its default settings, its leaf tables `LAB_N.pfleaf`;
   every other decision is S's, unchanged. The option is read wherever `search6:` names are
   (`search lbr6`, `table-match`, `table-latency`, the bindings for `compare.py`).
2. **The searcher's own range at the flop is the one it played.** S reads its own actions in a
   searched pot of two by its solves (`six.rs`, `compute_ranges`, `own_by_solve`); before the
   flop it reads them by the blueprint. With the option on, a preflop decision the preflop
   search played is read by that solve's strategy, so the flop search starts from the range S_pf
   actually has. Without this, the flop search would assume blueprint preflop play on exactly the
   hands where S_pf left it (a mismatch of unknown cost).
3. **Counts**: the preflop search's (`table_preflop::report`) beside the searcher's in every
   report.

Tests: with the option off, play and reports equal S's bit for bit; with it on, every preflop
decision equals `pfsearch:`'s on the same blueprint and every postflop decision in a hand the
preflop search didn't touch equals S's; the own-range rule on a constructed hand (the flop
ranges follow the preflop solve's strategy, not the blueprint's); the option refused without
`LAB_N.pfleaf`; an ignored integration test playing LBR6-wide-T and the arena by name.

## Files

lab_n.bps (`f9d4ea25...`) and lab_n.bps.leaf (`3948899e...`), as `PREREG_N.md`. New:
**lab_n.bps.pfleaf**, built before the pilot by `search leaf --strategy lab_n.bps --tables k10
--start flop --deals 20000 --threads 4` on the new block's first seed (3(a)'s command: about 5
minutes and 1.4 GB on 4 threads), its sha256 written here before the pilot. The binary, bindings
and tools: one commit of main with the build, their sha256s written here before any judged hand.

## Conditions and seeds

The judged conditions use (b)'s seeds (`s1b0-b-lab-n-search`), so S_pf meets the same deals
and decks as S and R did. Reusing them measures nothing again: S_pf is a new arm, and R's and
S's runs are read from (b)'s files, never replayed.

| Condition | Measure | Size | Seed |
| --- | --- | --- | --- |
| T | `compare.py S_pf --base R` at the seven training tables, "replayed 6 times", pooled with each deck of each table one unit | N_T = 10,800 hands a table, as (b) (option B below: 60,000) | (b)'s: 1,301,526 + the table's place |
| E | LBR6-wide-T against S_pf, deal rows | N_E = 12,000 deals, as (b) | (b)'s: 1,301,536 |
| A, reported | the arena, S_pf at one seat among five R | N_A = 8,100 deals, as (b) | (b)'s: 1,301,537 |
| Speed, reported | `search table-latency` on S_pf, as (b)'s speed run, with the preflop solves' times apart | 300 deals | (b)'s: 1,301,538 |
| Equivalence, first | the build with the option off reproduces (b)'s registered pilot pieces (tags 120 hands on 1,301,544, LBR6-wide-T 20 deals on 1,301,539) and E against R's first judged shard to every digit, as `PREREG_N.md`'s Amendment 3 did | as written | as written |
| Pilot, never pooled | S_pf and R at each table (120 hands), the arena (50 deals), LBR6-wide-T against S_pf (20 deals) | as written | a new block (below) |

**New seeds**, from `roadmap-s1b0-comparisons`'s rest (1,301,558 to 1,301,600), split to
`s1b0-b-lab-n-pfsearch` when this is fixed: 1,301,558 builds lab_n.bps.pfleaf; 1,301,559 the
pilot's tables, 1,301,560 its arena, 1,301,561 its LBR6; 1,301,562 to 1,301,565 held for reruns.

**Paired with S**, from (b)'s files once (b)'s runs are merged:
- **Δ_E** = (LBR6-wide-T against S_pf) - (against S), paired by deal, all-in equity (actual and
  A6 beside), and De_pf = (against S_pf) - (against R) for (b)'s own form.
- **Δ_T** = x_T(S_pf) - x_T(S), paired by deck: both against R on the same decks, and where
  S_pf plays as S the two replays are the same hands with the same keyed randomness, so a
  deck where nothing differs adds exactly 0. Per table and pooled.

## Reading (draft; the manager fixes it)

Read once, when every run and (b)'s matching runs are in:
1. **The preflop leak falls** if Δ_E + 2.5 SE < 0 and S_pf's preflop total over fcpa (by
   size) is below S's.
2. **The tables don't lose**, pooled and at each table:
   - pooled: Δ_T + 1.96 SE ≥ 0;
   - **each table**: Δ_t + 2.45 SE_t ≥ 0 (one-sided 5% across the seven, Bonferroni). This is
     the watch on 3(a)'s nits (-2.3 ± 0.7) and tags (-1.7 ± 0.8), where the preflop search lost
     at 2 SE or more while the pool didn't.
3. **The flop watch**: 3(a)'s flop over fcpa rose from 36.0 to 43.8 while the preflop fell by
   56.5. S searches the flop, so the rise may not carry over. The per-street totals (no SE) of
   S_pf against S are reported, and any postflop street rising by more than 5 bb/100 is flagged
   to the manager whatever 1 and 2 say. Δ_E, the all-streets total, is the test.
4. **Both 1 and 2 hold**: S_pf is the (b) searcher worth carrying forward, the manager's call
   (and the family's once Kevin fixes the rule). Otherwise not, with the figures.
5. **(b)'s own form**, beside: x_T(S_pf) and De_pf against R, and (b)'s guards (x_T + 1.96
   SE_T ≥ 0, De + 1.96 SE_E < Te), reported for the family; they rank nothing until Kevin fixes
   the rule (`PREREG_N.md`, "Reading").

Reported beside, never judged: the arena, AIVAT, A6, speed, both searchers' counts, the
off-tree shares.

**What the per-table watch can see at (b)'s size.** At 10,800 hands a table, scaling 3(a)'s
per-table SEs (0.3 to 1.2 at 60,000) by √(60,000 / 10,800) = 2.36 gives about 0.7 to 2.8, so item
2's per-table bar catches a loss of about 2 bb/100 at the quietest tables (fish247, stations)
and only 4 to 7 at nits, tags and the rest. 3(a)'s nits and tags losses would pass it. Option B
(below) makes the watch see them, at a cost that goes to Kevin.

## What the pots of three or more leave uncovered (t6)

In 3(a)'s E, 79,152 of 401,335 preflop decisions came after an off-menu action; 32,404 of those
were in pots of two and searched, and **46,748 (59.1%; 11.6% of all preflop decisions) were in
pots of three or more**, played by the blueprint with action translation. S_pf leaves them the
same way:
- **What stays**: an off-menu open or raise met by two or more players still in the hand (a cold
  call, a squeeze spot, the blinds behind a raise and a caller) is mapped to the nearest menu
  size. 3(a)'s preflop over fcpa fell to 28.5, not 0; most of what is left is likely there
  (the by-size table can't say exactly which pots).
- **What doesn't cover it**: S's multiway search starts at the flop (`multi=average`), so a
  translated multiway preflop line reaches the flop with the blueprint's ranges for it.
- **What would**: a multiway preflop search (Pluribus searched every round, multiway included).
  Nothing like it is built; it is a separate candidate, not part of this one.
- **How it shows**: E's by-size table, preflop rows, reported per pot size where LBR6's report
  gives it.

## Compute and cost

From `PREREG_N.md`'s pilot rates and `cloud/CLOUD.md`'s table, in container core-hours (one of
the container's 4 cores):

| | Core-hours | Note |
| --- | --- | --- |
| The build and its tests | about 1 | $0, my container |
| lab_n.bps.pfleaf | 0.3 | 5 minutes on 4 threads |
| Equivalence and pilot | about 3 | as (b)'s |
| E against S_pf, 12,000 deals | about 110 (82 to 141) | as E against S; the preflop solves add little (3(a): LBR6 against A took 1,975 s, against R 2,350 s) |
| T, S_pf against R, 75,600 hands | about 48 | as (b)'s T; at the tables the preflop search played under 2% of hands differently in 3(a) |
| A, 8,100 deals | about 12 | as (b)'s |
| Speed, 300 deals on one thread | about 2 | record then run; a guess, as (b)'s speed run's time isn't in its file |
| E against R, and S's runs | 0 | (b)'s, read from its files |
| **All, option A** | **about 176 (148 to 207)** | about 44 container-hours on 4 cores |

**Where it runs.** Option A fits at $0: about two days of a 4-core container. lab_n and its
leaf tables are in the S4/S5 worker's container. S_pf adds the pfleaf, 1.4 GB, memory-mapped
(`map=1`) and shared by every process. The same work on (b)'s rented machine would take
about 2.9 hours, about $4.4 central, $6.2 slow and $3.0 fast (`CLOUD.md`'s rates: one
c4a-highcpu-64, Spot, $1.51 an hour). Under the small-run rule that is a cap of min($5, 3 h at
the launch's price), with the shards the cap doesn't reach finishing in a container at $0, as
(b) did. The job (`tools/s1b_b/job.py`) needs S_pf's agents and the pfleaf added, a changed
pipeline, so its dry run comes first. **Recommendation: option A at $0**. No deadline needs the
machine, and the container's two days cost nothing.

**Option B, for Kevin (over $5).** For the per-table watch to see a 2 bb/100 loss at nits or
tags, T would compare S_pf with S directly (`compare.py S_pf --base S`) at 60,000 hands a table,
3(a)'s size. Both arms search postflop on every hand, about 4.4 core-seconds a hand: about 510
core-hours for T, about 640 with E, A and the rest. That is about 10 hours of the rented
machine, about $16 central and about $20 slow. Over $10 it needs an independent review, and over $5 Kevin's
approval, before anything is launched. It replaces option A's T; E, A and the speed run stay.

## Safeguards (CLAUDE.md, 1 Dec 2026)

1. **Trade-offs**, each with its estimated cost and how it is measured. An unknown cost counts
   as over the line; it is listed here for the manager and Kevin, and S_pf isn't adopted with
   one unanswered.

| | Trade-off | Cost (bb/100) | Measured by |
| --- | --- | --- | --- |
| p1 | The preflop search's default settings (trigger 1 big blind, the heads-up target and iterations, the opponent's leaf choice, the average played), set for heads-up, not tuned six-max | unknown; 3(a) shows them already cutting LBR6's win by 94 on B | the screen measures them as set; nothing is tuned on it |
| p2 | Pots of two only (t6): 59% of the off-menu preflop decisions stay translated | 3(a)'s residual preflop over fcpa, 28.5 (LBR6's local figure, no SE) | E's by-size table |
| p3 | The pfleaf from 20,000 flop deals (3(a)'s size) | unknown, small | the same build gave 3(a)'s result; not varied here |
| p4 | (b)'s sizes (option A): the per-table watch sees only losses of about 4 to 7 at most tables | a per-table loss under about 4 to 7 can go unseen; 3(a)'s nits and tags losses would | item 2's per-table bars; option B removes it at about $16 |
| p5 | The opponents' preflop ranges in the preflop solve are the blueprint's, as S's are postflop | unknown | E and the tables, as for S |
| p6 | The lab's scale (k10, 64M, six-lean) | the lab's standing caveat | nothing here is Mark 3's figure |

   p1, p3 and p5 are unknown and p4 is over 2 against some tables, so all four go to Kevin
   before S_pf is adopted. This registration measures them; it doesn't adopt S_pf.
2. **Free check before paying.** The pilot is the free check: S_pf at every training table
   (never the held-out ones), LBR6-wide-T's bets off the menu, and the arena, at $0, reported
   against S's pilot with the off-tree shares and the preflop counts. It stops for the manager
   before any judged hand on an illegal action, a fallback share over 1%, a table where S_pf
   loses to R by more than 3 SE at the pilot's size, or LBR6's solves a deal outside 10 to 40
   (`PREREG_N.md`'s rule), and also if the preflop search's fallback share is over 1%.
3. **Coverage.** The seven training tables (their own sizes, off S_pf's menu), LBR6-wide-T
   (sizes off the menu by design, the conditions that trigger the preflop search) and the
   arena (S_pf among R, on the menu). Every condition meets play off the menu.
4. **Independent review**: needed only for option B (over $10). Option A is $0.

## Order

1. The manager fixes this file (seeds split in `seeds.json`), and Kevin decides option B and
   the unknown-cost trade-offs for adoption.
2. The build PR, merged with its tests green.
3. (b)'s own runs merged (for the pairing with S).
4. The pfleaf, then the equivalence, then the pilot (stops for the manager on its rule), then
   the judged runs: speed alone, then E, A and T.
5. The reading, once, and a report to the manager.
