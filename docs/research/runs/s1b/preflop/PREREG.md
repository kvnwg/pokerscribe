# S1b step 3: two lab checks of preflop translation (pre-registration)

4 Dec 2026, worker session S1b - 1, for Manager Fred, who approved the work at $0 (13:30 UTC).
Step 3 of "What to test next" in `../menu_mark3/results/README.md`: Mark 3's leak to
LBR6-wide-T is mostly before the flop (88.9 of 126.3 bb/100 over fcpa), and its fixed reading
named the preflop sizes the bots use off the menu that wide-T profits from. Two checks, each on
a lab file, each at $0 in this container (4 cores, 15 GB):

- **3(b), the candidates on the tree**: the lab configuration trained again with the
  candidate sizes on its menu.
- **3(a), preflop search on**: the lab file as it is, searching the rest of the preflop after an
  opponent's raise off its menu.

Written and committed before any judged deal or hand. 3(b)'s training started first, at 13:49
UTC (training reads nothing; as the P check, `../p_lab/README.md`).

## What changed from the step as first written

- **3(b) is two menus, not one.** The full candidate set on one menu (the opens, and the
  re-raises at the 3-bet and the 4-bet) needs 19.7 GB at the lab's 10 buckets, more than this
  container's 15 GB: a technical limit, not a choice. Each half fits, so each is trained and
  read on its own against the same baseline:
  - `six-lean-reraises`: the min re-raise and re-raises of 1.1 and 2 pots at the 3-bet, beside
    six-lean's 3 times. These carry 75.6 of the 88.9 bb/100.
  - `six-lean-opens`: opens to 2 and 5 big blinds at every seat, beside six-lean's 2.5 (the
    small blind's 3). These carry 12.5.
  - Both are six-lean everywhere else (`engine/crates/abstract_game/src/table.rs`, tested).
  - The joint menu needs a larger machine, which is paid. It is proposed only if a half passes.
- **The baseline is the P check's lab file, B**, not the worker's lab R0. Both were trained from
  the same spec (`../p_lab/spec.json`) and differ only in training noise. B is the one in this
  container, so every file of both checks is here, and nothing is moved. Step 2's table (wide-T
  against the worker's lab R0, (b)'s condition E) is unchanged and is a separate reading.
- **3(a)'s agent is `pfsearch:`**, the table blueprint with the preflop search of pots of two
  (`search::table_preflop`, ROADMAP 4.1 item 2c), not `search6`. `search6` has no preflop search.
  `pfsearch:` plays the blueprint everywhere except the searched preflop, so 3(a) isolates the
  preflop.

## Files

| | |
| --- | --- |
| Spec, baseline | `../p_lab/spec.json`, sha256 `3c1c7ddbae81f549a9707dc1be5caba3fecf91fcda8b36f5d5298b3ce7dfb5b7`: six-lean, six players, 100bb, k10 tables, training seed 1, 4 threads, the dense layout with the full average, no pruning |
| **B**, the baseline | the P check's 64M file (`../p_lab/README.md`), sha256 `0eb60d91109910686077af9f04a46960add4e2c775818d59bf78597f562f63d8` |
| Specs, 3(b) | `spec_reraises.json` (`4e4569ffd9286555d2c7f4030ec637749fb8159cfd9fb3e363f851a722f2a089`) and `spec_opens.json` (`be8ef3116e51e7b032fa7c527fa7daa89275cf867c8bd7c7392dd4dbe9159bf0`): `../p_lab/spec.json` with only the menu changed |
| Training | `train.sh`: `blueprint train` to 16M, 32M and 64M iterations, as B. The binary from commit 7d3f2df (`results/binaries_sha256.txt`) |
| **Q_re**, **Q_op** | the two 64M files. Their sha256 are recorded in `results/` when written, before any reading |
| k10 tables | as B's (checksums dcea9e9f1c2c1500, b472b71710cced64, 2e5a07f7749f10bd) |
| B's preflop leaf tables (3(a)) | `search leaf --strategy B --tables k10 --start flop --deals 20000 --threads 4 --seed 1302804`, sha256 recorded before the pilot |
| Binaries for the readings | `lbr6`, `search` and the bindings built from the commit that runs them, sha256 recorded before the first judged deal |

**Sizes.** At 10 buckets: six-lean 75.5M information sets, six-lean-reraises 243.3M (dense
arrays 6.8 GB), six-lean-opens 196.6M (5.5 GB). Preflop decision points 38,836, 153,340 and
116,380; flop starts 1,713, 9,262 and 5,131.

## Arms

Every arm is read with S1b's read rules (Amendment 3), memory-mapped:

- **R**, the baseline: `blueprint:B?tables=k10&read=never-all-in+near-all-in&map=1`.
- **Q_re**: `blueprint:Q_re?tables=k10&read=never-all-in+near-all-in&map=1`.
- **Q_op**: `blueprint:Q_op?tables=k10&read=never-all-in+near-all-in&map=1`.
- **A**: `pfsearch:B?tables=k10&read=never-all-in+near-all-in&map=1`, with
  `TablePreflopSettings::default()`: the trigger more than 1 big blind from every menu size,
  the heads-up search's target and iteration cap, the opponent picking at the leaves, the
  average played, no range floor.

## Conditions and seeds

Seeds come from `s1b-preflop-lab-checks`, 1,302,801 to 1,302,840 (`../../../seeds.json`).

| Condition | Measure | Size | Seed |
| --- | --- | --- | --- |
| E | LBR6-wide-T (`lbr6 --settings wide-t`, 4 threads, `--deal-rows`) against R, Q_re, Q_op and A, all on one seed. For each arm X, De_X = (against X) - (against R), paired by deal, all-in equity (A6 reported) | 12,000 deals (A: by the pilot's rule below) | 1,302,801 |
| By size, reported | `../../s0/menu_error/lbr6_sizes.py` on each E report: the table by street and bet, and its preflop total over fcpa | E's runs | as E |
| T | `tools/compare.py X 60000 --base R --tables t --jobs 4` at each of the seven training tables, "replayed 6 times", pooled with each deck of each table one unit (`tools/shards.py`'s merge), and table by table | 60,000 hands a table (A: by the pilot's rule) | 1,302,811 + the table's place in `TUNING_TABLES`, from 0 (mixed 811, stations 812, nits 813, tags 814, lags 815, maniacs 816, fish247 817), the same for every arm, so the arms pair by deck too |
| Pilot, 3(a) only, never pooled | wide-T against A (200 deals) and A against R at each table (120 hands) | as written | 1,302,802 wide-T, 1,302,803 the tables |

1,302,804 builds B's preflop leaf tables. 1,302,805 to 810 and 1,302,818 to 840 are held for
reruns of a failed or killed run only. The held-out tables are in no condition and no pilot.

**3(a)'s sizes by the pilot's rule.** A searches, so it is slower than the blueprint. From the
pilot's times: N_E is 12,000 deals if E against A projects at most 12 container-hours, else
the largest multiple of 1,000 within 12; N_T is 60,000 hands a table if the seven tables
project at most 12 container-hours, else the largest multiple of 600 within 12. Each with its
projected MDE (3.34 SE) from the pilot's sd. The pilot stops for the manager before any judged
deal on an illegal action, a crash or a table where A loses by more than 3 SE at the pilot's
size.

**A build before 3(a)'s E.** `search lbr6` takes `search6:` names but not `pfsearch:` ones
today. Adding them (the bindings' `pfsearch:` options, with tests, $0) comes before 3(a)'s
pilot. 3(b) needs no build.

## Reading (fixed)

For each arm X on its own, read once when all its runs are done:

1. **The preflop leak falls** if De_X + 2.5 SE_X < 0 and X's preflop total over fcpa (by size) is
   below R's. De_X is the test; the by-size table says where the change is. The by-size figures
   are LBR6's local values without an SE, reported beside.
2. **The tables don't lose** if x_T + 1.96 SE_T ≥ 0 (the guard of (b)'s registration), x_T the
   pooled "replayed 6 times" figure of X against R.
3. **3(b)**: if 1 and 2 both hold for a menu, its sizes are worth (c)'s budget: a plan for the
   paid step goes to the manager, the joint menu with them. Otherwise not, with the figures.
4. **3(a)**: if 1 and 2 both hold, (b) with preflop search on is a variant worth registering.
5. Three arms, each read at 2.5 SE one-sided: about a 2% chance in all that some arm passes 1 by
   chance. Nothing is promoted, tuned or certified on these checks, and nothing is measured
   again.

Reported beside, never judged: E's actual and A6 figures, each table's figure, the per-street
over-fcpa totals, the off-tree shares, A's search counts, and each file's training time.

## Safeguards (CLAUDE.md, 1 Dec 2026)

**1. Trade-offs**, each against the candidates, so a fail can be a false null:

| | Trade-off | Cost, how measured |
| --- | --- | --- |
| t1 | Equal iterations (64M) on trees 3.2 and 2.6 times B's: the new lines' subtrees see fewer visits | unknown; the 16M and 32M stages and each file's time are reported. A fail of 1 with a positive by-size change is read as possibly this |
| t2 | The two halves apart: lines with both a new open and a new re-raise are untested | unknown; the joint menu is proposed only if a half passes |
| t3 | Re-raise candidates at the 3-bet only; the 4-bet keeps six-lean's 2.25 times | unknown share of the 75.6; the by-size rows of 4-bets in E show what is left |
| t4 | Smaller candidates left out: opens of 2 pots (0.6) and 1.1 pots (0.1), a re-raise of half a pot (0.1) | 0.8 of 88.9 bb/100 on Mark 3 |
| t5 | B, not the worker's lab R0; Q_re and Q_op trained apart from B, so T and E include run-to-run training noise | the SEs count hands, not training runs, so part of a difference can be training noise; B and the lab R0, two runs of one spec, show its size when both are read on wide-T |
| t6 | 3(a) searches pots of two only; three- and four-way preflop search is deferred | the share of wide-T's preflop raises that leave three or more in, reported from A's counts |
| t7 | Lab scale: 10 buckets, 64M iterations | the lab's standing caveat; nothing here is Mark 3's figure |

None of these saves money: every run is $0. They go to the manager with this file.

**2. Free check before paying.** Nothing here is paid. A pass leads to a paid plan, which gets
its own free check.

**3. Coverage.** E: wide-T's bets (opens to 2, 3.5 and 5 big blinds, the min raise, 0.2 to 2 pots,
all in) at every street, against the arm in five seats. T: the bots of the seven training
tables, whose sizes are mostly off every arm's menu (74.8% of their actions before the turn on
Mark 3's). The held-out tables never.

**4. Independent review.** Not needed at $0.

## Order

1. 3(b)'s training (running), then each file's sha256 into `results/`.
2. E against R, Q_re and Q_op; T for Q_re and Q_op.
3. The `pfsearch:` build for `search lbr6`, B's preflop leaf tables, 3(a)'s pilot, then its E and
   T at the pilot's sizes.
4. One report to the manager per check, with this file's reading.
