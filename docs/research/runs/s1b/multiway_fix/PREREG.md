# The multiway fix's check: pre-registration (16 Dec 2026, $0)

Written and committed before any run of the check. The fix: `DESIGN.md` (this folder). Nothing
below is looked at before every primary run is done; the figures are computed once, by
`analyze.py`, and read once. `run.sh` and `analyze.py` are committed after the smoke run
(section 4) and before the first run of the check; they implement this file and change none of
its bars.

## 1. The question

Diagnostic (c) (PR #261) found the searcher S losing about 25 bb/100 at one seat among five
copies of its base (D3, S minus Vlm -24.9 ± 7.4 on 3,000 paired deals), all of it in the pots
of three or more it searched. The cause (`DESIGN.md`, section 1): the row S plays at a multiway
decision is barely trained. On a base where S shows that loss, does S_fix lose clearly less
than S, and no clear amount against the base itself and against S_off (S without the multiway
search)?

## 2. The base

Not Route L's, and not the free check's 1,024M Vlm: that file is encrypted to another
container's key and can't be read here at $0. The base here, **V128**, is Vlm's spec (the
crossover's `Vlm_a`: merged limps, six-lean, k10; `free_check/cloud/vlm.json` on the Route L
branch) trained in this container on 4 threads with Vlm's own training seed 1,302,939
(`s1b-blueprint2-route-l`; a rerun of its spec, not a new use of the seed) to 128M iterations,
at the free check's local stages (16M, 32M, 64M, 128M). The diagnostic's base had 8 times the
iterations, so S's loss may differ on V128: the check measures it first (R0, section 6).

V128's leaf tables (the turn starts of its pots of two) are built with the free check's item
(v) command on a seed of their own: `search leaf --strategy V128 --tables K10 --deals 20000
--lanes 16 --threads 4 --seed 1303604`. K10 is the k10 tables of the Route L branch
(`claude/s1b-route-l-prep-k10`; flop 222620ba, turn 3e4caf69, river db7e6243, as the plan
records). The sha256s of V128, its leaf tables and the binary go to `results/files.json`
before the first run.

## 3. The agents

Each is agent 1 of `search table-match`, at one seat among five copies of V128, the lineup
rotated over the six seats on every deal. R is the readings' read rules,
`never-all-in+near-all-in`.

| Arm | Agent 1 | Role |
| --- | --- | --- |
| B | `V128?read=R` (the base itself) | the control: the same cards with the base in S's place |
| S | `search6:V128?tables=K10&read=R&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&mcache=32&leaf=V128.leaf&map=1` (the diagnostic's S, letter for letter) | the searcher as it was |
| S_off | S with `multi=off` and without `miters`, `mmin` and `mcache` (D4's) | no multiway search |
| S_fix | S with `&mfocus=on&mkeys=bucket` | the fix (`DESIGN.md` 2.3) |
| S_focus | S with `&mfocus=on` | secondary: the focus alone |

## 4. The runs

- **Binary**: this branch's `search`, built with `cargo build --release --locked -p search
  --bins` at the commit that adds `run.sh` (its sha256 in `results/files.json`).
- **Every run**: `search table-match --strategies "V128?read=R,AGENT" --map on --deals 1000
  --seed SEED --tables K10 --threads 4 --rows ROWS --out REPORT` (`run.sh`), its line, its
  stderr and its wall time kept.
- **Seeds** (`seeds.json`, `multiway-fix-check`): the check 1,303,601, 1,303,602 and 1,303,603;
  the leaf tables 1,303,604; the smoke run 1,303,605; 1,303,606 to 1,303,610 held, used only if
  a later pre-registration asks. Every arm plays every seed of the check, so the arms see the
  same cards at a seed and are paired deal by deal.
- **Order**: for each seed in turn, B, S_fix, S, S_off; then S_focus on the three seeds.
- **A run that stops on an error** (not on a result) is run once more with the same command;
  nothing else is ever run again. Each run is deterministic (the same seed gives the same
  match on any number of threads), so a second run is the same run.
- **Smoke run**, before the check (a dry run of a new pipeline, not a figure): 20 deals of B
  and of each searcher arm on 1,303,605, to see that each runs, that its report has its counts
  and that its rows read; only its counts and wall time are looked at.
- **Expected wall time**: S about 40 to 47 minutes a seed (the diagnostic's), S_off about 31,
  S_fix and S_focus about 6 to 8% more than S (`DESIGN.md` 5), B under a minute: about 8 to 9
  hours in all, in this container at $0.

## 5. The figures (`analyze.py`)

- For an arm and a seed: agent 1's all-in-equity score (`main`, the arena's figure), each
  deal's mean over its 6 hands, in bb/100. `analyze.py` checks that their mean is the
  report's figure for agent 1.
- A paired difference A minus C: each deal's difference, the 3,000 deals of the three seeds
  pooled; its mean, its SE (the sample standard deviation over the square root of 3,000) and
  z. The deal is the unit (a deal's six hands share its cards).

## 6. The bars, fixed before the runs

| Condition | Figure | Bar |
| --- | --- | --- |
| R0, S's loss shows on this base | S minus B | z ≤ -2 |
| F1, S_fix doesn't lose to the base | S_fix minus B | mean ≥ -10 bb/100 and z > -2 |
| F2, S_fix loses clearly less than S | S_fix minus S | z ≥ +2, judged only when R0 holds |
| F3, S_fix doesn't lose to S_off | S_fix minus S_off | z > -2 |
| M1, the rows S_fix plays are trained | S_fix's multiway decisions asked (`multiway_rows_*`, the three seeds summed) | more than half in the classes 10 to 49 and 50 or more |
| Legality | every run of every arm | no illegal action, and every run completes |

**Verdict.** The fix **passes** on this base when R0 holds and F1, F2, F3, M1 and legality
pass. It **fails** when R0 holds and any of them fails; the report names each. When R0 fails,
F2 is not judged and the check is **uninformative about the fix's gain**: F1, F3, M1 and
legality are still read and reported, and the report says that S's loss didn't show on V128
and what that leaves for the 1,024M base.

**Why these bars.** D3's paired SE was 7.4 on the same design, so each difference here should
have an SE of about 5 to 8. F1's -10 is under half of D3's loss: if S_fix plays as well as the
base the chance that F1 fails is about 8% at an SE of 7 (about 2% at 5); if S_fix loses as S
did (-25), F1 fails with a chance of about 98%. F2: if S loses 25 here and S_fix nothing, z is
about 3 and F2 passes with a chance of about 87% at an SE of 8. F3: D4 had S_off at -0.1 ±
9.6 against Vlm on one seed; with S_fix and S_off both near the base, F3 fails by chance about
2% of the time. If the fix works fully, the verdict fails by chance about 20% of the time,
mostly through F2's power; the report gives every figure with its SE either way.

**What the check can't say.** It detects effects of 15 to 20 bb/100, the size of the diagnosed
loss, not the 2 bb/100 of the project's no-worse bar. A pass is no promotion and no claim of
strength: any later promotion meets the 2.5 SE rule (`CLAUDE.md`). **Coverage** (safeguard 3):
S_fix meets only copies of its base, which share its menu. Bets off the menu, the seven tuning
tables and LBR6 are not in this check. Before S_fix is the searcher of a paid run it passes
what S1b's free check asks of the searcher (item (v): the seven tables and its counts) on that
run's base, and LBR6's cost against it (`DESIGN.md` 4) goes to the manager and Kevin.

## 7. Reported without a bar

- S_focus minus B, S_focus minus S, and S_fix minus S_focus (what the bucket keys add).
- Each arm alone among five V128 (its mean and SE).
- Each arm's counts: decisions, searched, multiway, unmet, pruned, past_leaf, fallback,
  unsolved, solves, and `multiway_rows_*` (S's against D6's median of 3 regret updates).
- The wall time of each run, and the extra time S_fix and S_focus take over S.
- V128's training line (iterations a second, peak memory) and its sha256s.

## 8. Trade-offs (safeguard 1)

| Trade-off | Possible cost | How it is measured |
| --- | --- | --- |
| The base is V128 (128M), not the 1,024M Vlm | unknown: S's loss could be larger or smaller on a weaker base | R0; the 1,024M base needs its own run where the file is readable |
| 3,000 deals an arm | effects under about 15 bb/100 go undetected | stated (section 6); not a strength figure |
| `mkeys=bucket`: the solve's model of the others in the root round at Mark 3's resolution | unknown | F1, F3, and S_fix minus S_focus |
| One more traversal an iteration | about 25 to 33% more time a multiway solve | the wall times (section 7); decision speed is reported, never a gate |

This check adopts nothing. Adopting S_fix as a searcher (S1b's) goes to Kevin with these
trade-offs and this check's result.

## Notes made before the first run of the check

- **16 Dec, 21:31 UTC, the leaf build.** The first build of V128's leaf tables stopped at its
  plan ("a leaf plan keys two tables alike"): main lacks the leaf walk's fix for merged limps
  (b8e0e03, on the Route L branch, which the free check's reading build had; V128 has merged
  limps). It is cherry-picked onto this branch with its tests (`search/tests/merged_graph.rs`),
  the binary built after it, and the build started again from nothing on the same seed. The
  fix's tests and this branch's golden hashes (`multi_focus.rs`) pass with it. Nothing else
  changes.
