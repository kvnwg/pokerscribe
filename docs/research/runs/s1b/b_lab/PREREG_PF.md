# Candidate (b) with the preflop search on: the registration

4 Dec 2026, S1b - 1 for Manager Fred. **Fixed as option A, at $0 in the container (the
manager, 4 Dec 2026), with Amendment 1 (at the end), made before anything ran.** Option B and
the unknown-cost trade-offs (p1, p3, p4, p5) go to Kevin only after option A is read, and only
if it passes. It follows 3(a)'s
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

**Recorded before the pilot** (5 Dec 2026, in the container, `pf/run_pf.py`):

| File | sha256 |
| --- | --- |
| lab_n.bps, 320,796,945 bytes | `f9d4ea259856353bc10b254fc781417da528253e4f5650e8f47ed2ff5f3dc97b` (checked) |
| lab_n.bps.leaf, 294,751,206 bytes | `3948899e78977ebb292829fbaea3ba2761a79a966a20ab7a6142f659a584675d` (checked) |
| **lab_n.bps.pfleaf**, 1,360,316,591 bytes: `search leaf --strategy lab_n.bps --tables k10 --start flop --deals 20000 --threads 4 --seed 1301558`, 02:51 to 02:53 UTC, 128 s, peak 1.43 GB | `c2a48c2279ffd49c19e0750e26125465098147898850b4969dcdd6bc02911bb6` |
| `search`, built from main at #210's merge, `41eec61b33ddd98e4f86b6d72620748430b98b62` (`cargo build --release --locked -p search --bin search`) | `f3c483a4f657886bc31a23f84216379de233141b840a0f754af1e650c59eec66` |
| Bindings (`pokerscribe_engine.abi3.so`, for `compare.py`), the same commit (`PYO3_BUILD_EXTENSION_MODULE=1 cargo build --release --locked -p py --features python`), on `PYTHONPATH` only, import path checked under Python 3.13 and 3.11 | `cce5eba2c64f3c3419ccb763c2ea3ae0fee59039ed838da9141fc3b37ae59509` |
| The tools (`tools/compare.py`, `tools/s1b_b/job.py`) | the same commit, 41eec61 |

The runs use `pf/run_pf.py`: every command is `tools/s1b_b/job.py`'s own (its builders and its
pool, from 41eec61), with S_pf's name (S's with `&preflop=two`) in S's place, and the agents
name the files in the folder they run in, as (b)'s did. `pf/chain_pf.sh` runs the steps in this
file's order. `pf/pilot_pf.py` is the pilot's stop rule.

## Conditions and seeds

The judged conditions use (b)'s seeds (`s1b0-b-lab-n-search`), so S_pf meets the same deals
and decks as S and R did. Reusing them measures nothing again: S_pf is a new arm, and R's and
S's runs are read from (b)'s files, never replayed.

| Condition | Measure | Size | Seed |
| --- | --- | --- | --- |
| T | `compare.py S_pf --base R` at the seven training tables, "replayed 6 times", pooled with each deck of each table one unit | N_T = 10,800 hands a table, as (b) (option B below: 60,000) | (b)'s: 1,301,526 + the table's place |
| E | LBR6-wide-T against S_pf, deal rows | N_E = 12,000 deals, as (b) | (b)'s: 1,301,536 |
| A, reported | the arena, S_pf at one seat among five R. **Amendment 1**: the preflop search never fires there, so (b)'s A is taken as S_pf's, and an equivalence check on (b)'s first three A shards takes its place | N_A = 8,100 deals, as (b); the check 1,215 | (b)'s: 1,301,537 |
| Speed, reported | `search table-latency` on S_pf, as (b)'s speed run (its postflop path). **Amendment 1**: the preflop solves' times from E's records | 300 deals | (b)'s: 1,301,538 |
| Equivalence, first | the build with the option off reproduces (b)'s registered pilot pieces (tags 120 hands on 1,301,544, LBR6-wide-T 20 deals on 1,301,539) and E against R's first judged shard to every digit, as `PREREG_N.md`'s Amendment 3 did | as written | as written |
| Pilot, never pooled | S_pf and R at each table (120 hands), the arena (50 deals), LBR6-wide-T against S_pf (20 deals) | as written | a new block (below) |

**New seeds**, from `roadmap-s1b0-comparisons`'s rest (1,301,558 to 1,301,600), split to
`s1b0-b-lab-n-pfsearch` with Amendment 1: 1,301,558 builds lab_n.bps.pfleaf; 1,301,559 the
pilot's tables, 1,301,560 its arena, 1,301,561 its LBR6; 1,301,562 to 1,301,565 held for reruns.

**Paired with S**, from (b)'s files once (b)'s runs are merged:
- **Δ_E** = (LBR6-wide-T against S_pf) - (against S), paired by deal, all-in equity (actual and
  A6 beside), and De_pf = (against S_pf) - (against R) for (b)'s own form.
- **Δ_T** = x_T(S_pf) - x_T(S), paired by deck: both against R on the same decks, and where
  S_pf plays as S the two replays are the same hands with the same keyed randomness, so a
  deck where nothing differs adds exactly 0. Per table and pooled.

## Reading (fixed)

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

Reported beside, never judged: the arena ((b)'s, Amendment 1), AIVAT, A6, speed, both
searchers' counts, the off-tree shares.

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
| A, 8,100 deals | about 1.8 (registered as about 12) | Amendment 1: (b)'s A taken, an equivalence check of 1,215 deals in its place |
| Speed, 300 deals on one thread | about 2 | record then run; a guess, as (b)'s speed run's time isn't in its file |
| E against R, and S's runs | 0 | (b)'s, read from its files |
| **All, option A** | **about 166 (138 to 197)** | about 41 container-hours on 4 cores (Amendment 1; registered as about 176, 148 to 207) |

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
   arena (S_pf among R, on the menu). T and E meet play off the menu and trigger the preflop
   search; the arena meets only the menu and never triggers it, so it is an equivalence check
   now (Amendment 1, which corrects this line: it read "Every condition meets play off the
   menu").
4. **Independent review**: needed only for option B (over $10). Option A is $0.

## Order

1. The manager fixes this file (seeds split in `seeds.json`): done, option A, with
   Amendment 1. Kevin decides option B and the unknown-cost trade-offs for adoption, after
   option A is read and only if it passes.
2. The build PR (#210), merged with its tests green.
3. (b)'s own runs merged (for the pairing with S). Amendment 1: needed by A's check and by the
   reading only; step 4's other runs may go before.
4. The pfleaf, then the equivalence, then the pilot (stops for the manager on its rule), then
   the judged runs: speed alone, then E and T; A's equivalence check (Amendment 1) once (b)'s
   A shards are in.
5. The reading, once, and a report to the manager.

## Amendment 1 (4 Dec 2026, before anything ran): A becomes an equivalence check; the speed figures

The manager's (21:56 and 21:58 UTC), after #210's tests showed that the preflop search never
fires in the arena. Made before the pfleaf, the pilot or any judged hand: nothing under this
file has run.

**Why.** The preflop search fires only after another seat's action off the menu by more than 1
big blind. In the arena S_pf sits among five R, which play only the menu's sizes, so it never
fires: S_pf plays every preflop decision by the blueprint, as S does, and from the flop it is
S. #210's tests show it:
- by name, `search table-match` with S_pf beside its own file reports `preflop_off_menu`,
  `preflop_two`, `preflop_searched` and `preflop_solves` all 0 (`tests/seat6.rs`, the ignored
  by-name test);
- where nothing triggers it, the agent plays as S bit for bit (`tests/six_preflop.rs`). With no
  plan, the preflop search plays the same blueprint object as S, so even the blueprint's counts
  match.

A's 8,100 deals would replay (b)'s A at about 12 core-hours.

**A, now.** (b)'s A is taken as S_pf's A (reported beside, never judged, as before). In its
place, an equivalence check:
- **What runs**: (b)'s first three A shards as `tools/s1b_b/job.py` builds them, a-00, a-01 and
  a-02: `search table-match --strategies RT,S_pf --map on --deals 405 --first-deal 0` (then
  405, then 810) `--seed 1301537 --tables K10 --threads 1 --rows ... --out ...`. That is 1,215
  deals, with S_pf's name in S's place and nothing else changed. The shard boundaries are
  (b)'s, so each compares with one of (b)'s files whole.
- **It passes** if, for each of the three, against (b)'s `s1b-b-a-0k` files:
  1. every hand's row equals (b)'s byte for byte (the binary rows after the header line), and
     the header line equals (b)'s once S_pf's name is written as S's;
  2. the result's `piece_digest` (`job.py`) equals (b)'s once S_pf's name is written as S's and
     the six `preflop_*` keys are taken out;
  3. those keys show `preflop_off_menu`, `preflop_two`, `preflop_searched`, `preflop_fallback`
     and `preflop_solves` all 0. `preflop_decisions` counts its preflop decisions and is
     reported.
- **Any difference stops it.** The first hand or value that differs goes to the manager, and
  nothing after it runs.
- **When**: it needs (b)'s A files, so it runs once (b)'s results are merged, after the pfleaf
  (S_pf's name doesn't open without it).

**Speed.** The registered set stays as written: `search table-latency` on S_pf, 300 deals on
1,301,538, as (b)'s speed run. Its deals are recorded by R seats, so it times S_pf's postflop
path; the preflop search doesn't fire there either. The preflop solves' times come from E's
LBR6 records:
- with the preflop search on, `search lbr6` writes each solve's time in its result
  (`preflop_solve_ms`, #210), and `tools/shards.py` joins them across E's shards;
- reported: their count, p50, p95, p99 and worst, beside the table-latency set's figures;
- E runs one process a core in the container, so the times are from a machine with no more
  processes than cores.

Speed is reported, never a gate (CLAUDE.md, 3 Dec 2026), so no run is added for it.

**The order** (Order, step 3, narrowed). (b)'s merged results are needed only by A's check and
by the reading. These don't need them and may run before (b)'s results are merged:
- the pfleaf;
- the equivalence with the option off (against `cloud/job.json`'s registered digests, in the
  repository now);
- the pilot;
- the judged E, T and speed runs.

**Compute.** A falls from about 12 to about 1.8 core-hours. Option A in all is about 166 (138 to
197), about 41 container-hours on 4 cores.

**Coverage** (safeguard 3, corrected above). The arena meets only the menu's sizes, so it was
never a condition off the menu. T (the tables' own sizes) and E (LBR6-wide-T's sizes off the
menu) are, and both trigger the preflop search.

**The build** is #210 (`preflop=two` on a `search6:` name). The binary and bindings come from
its merge commit on main. Their sha256s and the pfleaf's are written here before any judged
hand, as registered.

**The seeds** are split in `seeds.json` with this amendment: `s1b0-b-lab-n-pfsearch`, 1,301,558
to 1,301,565, as listed under "New seeds". The judged runs keep (b)'s seeds, as registered.
