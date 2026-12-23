# N1, arm (a): results

The neural ladder's second rung (`docs/research/ROADMAP.md`, 5.0 and 5.2): arm (a), N0's MMD
self-play, on heads-up No-Limit Hold'em with short stacks. Everything was fixed in advance in
`PREREG.md` (committed before any N1 training or harness code; Addendum 1 fixed the lengths,
temperatures and exploiter hand counts from development runs before any read run; Addenda 2 and
3 fixed the gate's form and Te before the runs they govern). $0, run in a cloud session's
container (4 cores). Harness: `tools/n1/README.md`, `engine/crates/policynet/README.md`.
Per-run files: `results/` (metrics, manifests, logs, the mixtures' lists; not the saved
training states or the weights). Logged in `docs/research/experiments.md`, "N1".
Parked since 23 Dec 2026: `PARKED.md` says how to pick it up.

## Summary

**In plain words.** A small neural network that learned only by playing itself passes every test
fixed in advance for push-or-fold and for the full heads-up game at 20 big blinds. In push-or-fold,
where the right answer can be computed exactly, it ends within 3.2 (20bb) and 1.9 (10bb) thousandths
of a big blind a hand of unbeatable play. In the full 20bb game it loses 4.8 bb/100 on
average to the tabular reference strategy, inside the allowed 10, and an exploiter wins far less
against it than against that reference. It isn't stronger than the table, and nothing here says
it is: this rung checks that the method works on real cards before more is built on it.

| Gate | Bar | Result | Verdict |
| --- | --- | --- | --- |
| Push-or-fold, 20bb | median exact exploitability at most 5 mbb a hand | 3.23 mbb | **pass** |
| Push-or-fold, 10bb | the same | 1.91 mbb | **pass** |
| Full game, 20bb (HU20) | at least 2 of 3 seeds pass both conditions, no instability flag | 3 of 3 seeds, no flag | **pass** |
| Full game, 10bb (HU10) | as HU20 | not run: stopped in its development runs when the project was paused (23 Dec 2026) | none |

The architecture screen sent the feed-forward form to the gate (it is a screen, not a result to
quote; below).

## What the harness showed working

Tests in CI (`tools/n1/tests/test_n1.py`, `cargo test -p policynet`):

- **The environment**: whole hands of every game are zero-sum and end legally; a hand replays
  exactly from its generator's state; renaming suits gives one observation, and push-or-fold's
  169 starting hands come out in the chart's order.
- **The networks**: the Rust forward pass (the agent that plays matches and LBR) equals
  PyTorch's to 1e-5 on both forms with random weights; the transformer ignores absent tokens;
  the packed transformer training uses equals the plain masked one (outputs to 1.4e-6, gradients
  to a relative 2e-5).
- **Scoring**: push-or-fold's exact exploitability of a policy equals the app's solver
  (`app/solver/pushfold.py`); the logit equilibrium and section 4's α_end rule check out on the
  floor table; the full game's checkpoints play the blueprint in the arena, duplicate.
- **The run**: a push-or-fold run stopped and resumed ends bit for bit where an uninterrupted
  one does, and its cap stops it; full-game runs of both forms resume; MMD self-play learns
  push-or-fold; the queue stops its first job on purpose and resumes it; the LBR command scores
  a mixture and pairs its deals; the flags and 2.8's tests; the exploiter hand-count rule.
- **Deliberate stop and resume in the registered runs** (5.0, section 14): the screen's first
  run (FF, seed 1,305,201) was sent SIGTERM 60 s in, saved its state (exit 75) and resumed;
  each gate's first seed (1,305,007 on HU20, 1,305,001 and 1,305,004 on
  push-or-fold) likewise. Every one resumed and finished.

## The gates

### Push-or-fold (section 11.1)

3 fresh seeds a game, feed-forward, A = 2^25 decisions, α_end 0.025; exact exploitability of the
late linear mixture, in thousandths of a big blind (mbb) a hand (`results/gate/pf_read.json`).

| Game | The 3 seeds | Median | Bar | Flags | Result | Last iterates (reported) | N0's linear averages (reported) | Floor at the measured τ |
| --- | --- | ---: | ---: | --- | --- | --- | --- | ---: |
| 20bb | 2.98, 3.23, 3.24 | **3.23** | 5 | none | **pass** | 2.49, 2.49, 2.26 | 4.23, 4.34, 4.39 | 1.71 |
| 10bb | 1.91, 2.09, 1.78 | **1.91** | 5 | none | **pass** | 1.42, 2.03, 1.84 | 2.70, 2.72, 2.60 | 1.23 |

The floor is what a perfect solve at the training's final temperature would still score. Each run
took 0.85 to 0.90 CPU hours. Section 2.8's test calls all six undertrained at A: exploitability was
still falling, so longer runs would score lower. The last iterate alone is about as good as the
mixture or better here, unlike on N0.

### The full game, 20bb (section 11.2)

3 fresh seeds, feed-forward, A = 743,440,384 decisions, α_end 0.006. Every seed reached A inside
its 16 CPU-hour budget, and no instability flag (collapse, divergence, cycling, NaN) was raised.

**Condition 1, head to head** against the tabular blueprint: 100,000 deals, each in both seats
(200,000 hands), read once; passes when the lower bound x - 1.96 SE is above -10 bb/100
(`results/gate/hu20/h2h_read.json`).

| Seed | Late mixture (bb/100) | Lower bound | Condition 1 | Last iterate (reported) | CPU hours |
| --- | ---: | ---: | --- | ---: | ---: |
| 1,305,007 | -5.48 ± 0.80 | -7.05 | pass | -4.44 ± 0.81 | 16.0 |
| 1,305,008 | -3.86 ± 0.79 | -5.42 | pass | -4.47 ± 0.80 | 15.8 |
| 1,305,009 | -5.11 ± 0.82 | -6.72 | pass | -5.49 ± 0.82 | 15.7 |

**Condition 2, the exploiter** (LBR), paired deal by deal with the same exploiter against the
blueprint: 50,000 hands (fcpa14) and 9,900 (b56_14), read once; passes when
Δ + 1.96 SE < Te (`results/gate/hu20/lbr_read.json`). Positive figures are the exploiter's
winnings in bb/100.

| Exploiter | Seed | Wins against the network | Wins against the blueprint | Δ | Δ + 1.96 SE | Te | Condition 2 | Network's decisions off its menu |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| fcpa14 | 1,305,007 | +1.6 ± 2.9 | +12.9 ± 2.8 | -11.3 ± 3.1 | -5.2 | 11.88 | pass | 66% |
| fcpa14 | 1,305,008 | +2.3 ± 2.9 | +12.9 ± 2.8 | -10.6 ± 3.1 | -4.5 | 11.88 | pass | 70% |
| fcpa14 | 1,305,009 | -7.0 ± 3.0 | +12.9 ± 2.8 | -19.9 ± 3.2 | -13.7 | 11.88 | pass | 68% |
| b56_14 | 1,305,007 | +5.5 ± 7.2 | +136.9 ± 5.9 | -131.5 ± 7.9 | -116.0 | 24.54 | pass | 74% |
| b56_14 | 1,305,008 | +19.2 ± 6.4 | +136.9 ± 5.9 | -117.7 ± 7.7 | -102.6 | 24.54 | pass | 73% |
| b56_14 | 1,305,009 | +10.8 ± 6.5 | +136.9 ± 5.9 | -126.2 ± 7.9 | -110.7 | 24.54 | pass | 72% |

**3 of 3 seeds pass both conditions, so HU20's gate passes** (`results/gate/hu20/gate_read.json`).
The extension to 2A does not arise.

How to read condition 2:

- The absolute figures matter more than the pass. LBR wins -7.0 to +2.3 bb/100 against the
  networks with pot-sized bets and all-ins (fcpa14) and +5.5 to +19.2 with 56 bet sizes, against
  +12.9 and +136.9 against the blueprint. The b56_14 pass on its own would have been weak
  evidence (Addendum 3: a candidate losing about 160 could pass), but these networks are nowhere
  near that line.
- A likely reason: the network sees an off-menu bet at its real size (T12), while the blueprint
  has to translate it into its own menu and often can't follow. Not tested here.
- LBR is one exploiter, and its winnings are only a lower limit on how exploitable a strategy is.
  "LBR finds little" isn't "hard to exploit". The learned exploiter (`abr6`) is built for six-max and
  wasn't used.

**Decision speed** (reported, never a gate): seed 1,305,007's mixture on one thread of this
container, every decision of its head-to-head match (533,166 decisions), no time limit set:
p50 0.12 ms, p95 0.16 ms, p99 0.17 ms, worst 1.62 ms. Fallbacks 0; deadline violations don't
apply without a limit.

**What training bought.** Each checkpoint's mixture played the blueprint on 20,000 fixed deals
(development figures, about ± 1.8 bb/100 each). Averaged over the 3 seeds the loss went from 59
untrained to 10.5 at A / 16, 9.9 at A / 4, 8.5 at A / 2 and 6.4 at A: most of the learning comes in the first
sixteenth, and the rest is slow. Section 2.8's test calls seeds 1,305,007 and 1,305,008
undertrained at A, but on differences of 1 to 3 bb/100 between noisy checkpoints. The screen's
feed-forward runs, 2.7 times shorter, lost 7.7 on average against 4.8 here (different deals).
Both point the same way: more compute would still help, slowly.

## The exploiter pilot (section 12)

LBR against the blueprint twice, on two separate deal seeds: 14.1 ± 2.8 and 12.5 ± 2.8 (fcpa14),
137.4 ± 5.9 and 137.7 ± 5.8 (b56_14), giving Te = 11.88 and 24.54 bb/100 (Addendum 3, before any
gate hand). They repeat Phase 5's figures for the same game (11.5 ± 2.0 and 128.9 ± 1.9).

## The architecture screen (section 10)

Two seeds a form at an equal 6 CPU hours, 100,000 deals against the blueprint:

| Form | Decisions in 6 CPU hours | The two seeds (bb/100) | Mean |
| --- | ---: | --- | ---: |
| Feed-forward (167,000 parameters) | 275.8 million | -7.06 ± 0.84, -8.35 ± 0.85 | -7.71 |
| Small transformer (73,000 parameters) | 29.4 million | -11.00 ± 0.88, -7.81 ± 0.85 | -9.41 |

The feed-forward form went to the gate by the registered rule. With two seeds a form this is a
choice, not a finding that one is better: the transformer got close on a ninth of the decisions,
and stays an option for N1b and N2.

## Deviations and events

- **Text corrections** before any read run: Addendum 1, A1.1 (counts in the pre-registration's text).
- **Rule added before the screen**: an exploiter hand count when even 20,000 hands is over
  budget (A1.5). It set b56_14's 9,900 hands.
- **Run order**: the screen ran before the push-or-fold gates (A1.6). Independent runs; nothing read changed.
- **The push-or-fold read** was made as soon as its six runs had finished, while HU20 was still
  training, not after it. It is an exact calculation on finished files.
- **A missed trade-off**: how weak the b56_14 condition is against this blueprint (Addendum 3).
- **Container restarts**: 19 Dec (all four screen runs) and 22 Dec about 20:00 UTC (the three HU20
  gate runs and one push-or-fold run). Each resumed from its saved state. Resuming is
  deterministic (tested bit for bit on push-or-fold), so only wall time changed.

## Requirements (governance rule 6)

| Requirement | Status |
| --- | --- |
| Pre-registration, seeds, harness, tests in CI | completed |
| Tabular reference, development runs, the pilot and Te | completed for HU20 |
| Push-or-fold gates, 20bb and 10bb | completed: both pass |
| Architecture comparison on HU20 | completed: feed-forward chosen |
| HU20 gate, both conditions, 3 seeds; decision speed | completed: passes |
| HU10 (T9, "only if time allows") | unimplemented: parked with the project on 23 Dec 2026; its development runs are part done, nothing read (`PARKED.md`) |
| 300 core-hours an arm, form and seed (5.2, proposed) | not done: 16 a gate run (T1) |
| Independent replication (5.0, before a strong claim) | not done; no strong claim is made (T14) |
| Arms (b) and (c), the league | out of scope |

If the parallel N0 work later changes arm (a) in a way that applies to two-player games, N1 is
rerun with the changed arm before anything relies on it (PREREG section 1). So far #293 (3-player
Leduc sampling) does not.

## Cost

$0. About 98 core-hours in this container (and about 1.5 on HU10's development, not counted here): development 7.9, the screen 23.7, the push-or-fold
gates 5.3, HU20's gate runs 47.4, the pilot 0.8, head-to-head matches 0.1, LBR 12.7, the
blueprint 0.4.

